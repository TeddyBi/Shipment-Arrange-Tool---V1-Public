# Data Normalization Rule — ORR Scheduler

> Mirror từ IMPLEMENTATION_PLAN.md §7

## Normalize Functions

File `io/normalize.py` chứa 3 functions chính:

### 1. normalize_key()

```python
def normalize_key(value: Any) -> str
```

**Mục đích:** Normalize string key cho case-insensitive, whitespace-tolerant comparison.

**Sử dụng cho:** UPN, Project name, Material Group, sheet names, Remark labels.

**Logic:**
- `None` → `""`
- `NaN` (pandas) → `""`
- Thay `\xa0` (non-breaking space) → space thường
- `.strip()` → loại whitespace đầu/cuối
- `.upper()` → uppercase

**Ví dụ:**
```python
normalize_key("  abc  ")      # → "ABC"
normalize_key("820-03738-m2") # → "820-03738-M2"
normalize_key("  WK.18")      # → "WK.18"
```

### 2. parse_date()

```python
def parse_date(value: Any) -> date | None
```

**Mục đích:** Parse cell value thành date. Returns None cho empty/invalid.

**Handles:**
- `datetime` object → `.date()`
- `date` object → return as-is
- Excel float (xlrd epoch) → convert qua `xldate_as_datetime()`
- String formats → parse qua `dateutil.parser`

**Ví dụ:**
```python
parse_date(datetime(2026, 4, 27, 10, 30))  # → date(2026, 4, 27)
parse_date(46139.0)                        # → date(2026, 4, 27) (Excel)
parse_date("2026-04-27")                   # → date(2026, 4, 27)
parse_date("4/27/2026")                    # → date(2026, 4, 27)
parse_date("not a date")                   # → None
```

### 3. parse_int()

```python
def parse_int(value: Any, default: int = 0) -> int
```

**Mục đích:** Parse cell thành int. Empty/NaN/invalid → default. Float → truncate.

**Logic:**
- `None` hoặc `""` → return `default`
- `NaN` (pandas) → return `default`
- Float → `int(float(value))` (truncate)
- Invalid → return `default`

**Ví dụ:**
```python
parse_int(5)        # → 5
parse_int(5.7)      # → 5
parse_int("5")      # → 5
parse_int("5.7")    # → 5
parse_int(None)     # → 0
parse_int("abc")    # → 0
parse_int(None, -1) # → -1
```

## Rule Quan Trọng

**Bất kỳ string comparison nào trong `services/` hoặc `io/readers/` PHẢI đi qua `normalize_key()`.**

Code review PHẢI flag direct `==` trên raw cell values.

**Ví dụ SAI:**
```python
if cell_value == "Demand":  # ❌ SAI
```

**Ví dụ ĐÚNG:**
```python
if normalize_key(cell_value) == "DEMAND":  # ✓ ĐÚNG
```
