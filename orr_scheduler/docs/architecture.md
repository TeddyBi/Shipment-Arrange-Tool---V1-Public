# Architecture — ORR Scheduler

## Three-Layer Design

```
┌────────────────────────────────────────────────────────┐
│  UI layer  (CustomTkinter)         — bindings only     │
├────────────────────────────────────────────────────────┤
│  Service layer  — pure functions, NO I/O               │
│   verifier, demand_processor, scheduler, strategy_*    │
├────────────────────────────────────────────────────────┤
│  Domain layer (pydantic v2) — pure models              │
│  IO layer — readers/writers, file handling, normalize  │
└────────────────────────────────────────────────────────┘
```

## Strict Rules

- `domain/` KHÔNG ĐƯỢC import từ `io/` hoặc `services/`
- `services/` KHÔNG ĐƯỢC import từ `ui/` hoặc `io/writers/`
- Enforced bởi `mypy` và `import-linter` (configured trong `pyproject.toml`)

## Plug-in Strategy Engine

Mỗi strategy = một file trong `services/strategy_engine/` extending `base.py`.

Strategies mới được thêm mà không modify existing code (Open/Closed Principle).

Registry pattern trong `registry.py`.

## Threading Model

UI ↔ Service communication qua `WorkerThread` và `Queue`:

```python
# UI thread
worker = WorkerThread(target=process_demand, args=(config, demand))
worker.start()

# Poll queue
def check_result():
    try:
        status, result = worker.result_queue.get_nowait()
        if status == "ok":
            # Update UI with result
        else:
            # Show error
    except queue.Empty:
        root.after(100, check_result)
```

**Rule:** UI widgets KHÔNG ĐƯỢC touched từ worker thread. Tất cả updates đi qua `result_queue` polled bởi `root.after(...)`.

## Data Flow (Function 1.1)

```
User selects files
    ↓
Verifier.run_pre_load() → V01, V02, V19
    ↓
ConfigMasterReader.load() → ConfigMaster
    ↓
DemandReader.load() → DemandFile
    ↓
Verifier.run_all() → V03-V21
    ↓
[If has_error: stop]
[If has_warn: ask user]
    ↓
DemandProcessor.process() → ProcessedBlocks + NoDataMaterials
    ↓
GroupAggregator.aggregate() → GroupSummaries
    ↓
DemandModifiedWriter.write() → Output .xlsx
    ↓
Show success dialog
```
