# ORR Scheduler

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-64%20passing-brightgreen)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Python-based supply chain scheduling tool for processing weekly demand data, calculating cumulative deltas, and generating comprehensive reports for shipment planning.

## 🎯 Features

- **Weekly Demand Processing**: Automates the processing of weekly demand files with cumulative delta calculations
- **Config Master Integration**: Reads material configurations, MPQ settings, and project mappings
- **Data Verification**: 21-point verification system ensuring data integrity before processing
- **Group Aggregation**: Automatically aggregates demand data by material groups
- **Multi-format Support**: Handles both `.xlsx` and legacy `.xls` Excel formats
- **Type-Safe Architecture**: Built with Pydantic v2 models and strict mypy type checking
- **Comprehensive Testing**: 62 unit tests + 2 integration tests with full coverage
- **Clean Architecture**: Three-layer design (Domain/Service/IO) with strict dependency rules

## 📦 Quick Start

### Prerequisites

- Python 3.11 or higher
- Windows 10/11 (primary target)
- Excel for viewing output files

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/orr-scheduler.git
cd orr-scheduler

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate.ps1
# On Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

**Option 1: Quick Run (Recommended)**
```bash
# Place your input files in samples/ directory:
# - Config Master.xlsx
# - Demand.xls

# Double-click RUN.bat or run:
python run_demo.py
```

**Option 2: UI Mode (CustomTkinter)**
```bash
python -m orr_scheduler.ui.main_window
```

**Option 3: Python Interactive**
```python
from pathlib import Path
from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.services.demand_processor import DemandProcessor
from orr_scheduler.services.group_aggregator import GroupAggregator
from orr_scheduler.io.writers.demand_modified_writer import DemandModifiedWriter

# Setup paths
config_path = Path("samples/Config Master Demo.xlsx")
demand_path = Path("samples/Demand Demo.xls")
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

# Load and process
config = ConfigMasterReader(config_path).load()
demand = DemandReader(demand_path).load()

processor = DemandProcessor(config)
valid_blocks, no_data = processor.process(demand)

aggregator = GroupAggregator()
groups = aggregator.aggregate(valid_blocks)

writer = DemandModifiedWriter()
output_file = writer.write(output_dir, demand, valid_blocks, groups, no_data)
print(f"Output: {output_file}")
```

## 📊 Output

The tool generates `output/Weekly_Demand_Modified_YYYYMMDD_HHMMSS.xlsx` with three sheets:

1. **Demand Detail**: Detailed demand with updated Cum.Delta values
2. **Group Demand**: Aggregated demand summaries by group
3. **No Data Material**: Materials with missing configuration data

## 📂 Project Structure

```
orr_scheduler/
├── src/orr_scheduler/          # Source code
│   ├── config/                 # Constants and settings
│   ├── domain/                 # Pydantic domain models
│   ├── io/                     # Readers & writers
│   ├── services/               # Business logic
│   └── ui/                     # CustomTkinter UI
├── tests/                       # Test suites
│   ├── unit/                   # Unit tests (62 tests)
│   └── integration/            # Integration tests (2 tests)
├── samples/                     # Sample input files
├── output/                      # Generated reports (gitignored)
├── docs/                        # Documentation
├── run_demo.py                  # Main demo script
├── RUN.bat                      # Quick run script (Windows)
└── README.md                    # This file
```

## 🧪 Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/unit/test_verifier.py -v

# Run integration tests
pytest tests/integration/ -v -m integration

# With coverage
pytest tests/ --cov=src/orr_scheduler --cov-report=html
```

### Code Quality

```bash
# Type checking
mypy src/

# Linting
ruff check src/

# Format code
ruff format src/
```

### Building Executable

```bash
# Build standalone .exe (Windows)
build_exe.bat
# Output: dist/ORR_Scheduler.exe
```

## 📖 Documentation

- **[USER_GUIDE.md](USER_GUIDE.md)** - Detailed guide for end users (Vietnamese)
- **[docs/architecture.md](docs/architecture.md)** - System architecture and design
- **[docs/coding_rules.md](docs/coding_rules.md)** - Coding standards
- **[docs/data_normalize_rule.md](docs/data_normalize_rule.md)** - Data normalization rules

## 🏗️ Architecture

The project follows a strict three-layer architecture:

```
┌────────────────────────────────────────────────┐
│  UI Layer (CustomTkinter)     — bindings only  │
├────────────────────────────────────────────────┤
│  Service Layer  — pure functions, NO I/O       │
│    verifier, demand_processor, aggregator       │
├────────────────────────────────────────────────┤
│  Domain Layer (Pydantic v2) — pure models     │
│  IO Layer — readers/writers, file handling     │
└────────────────────────────────────────────────┘
```

Dependencies flow downward only. Enforced by `mypy` and `import-linter`.

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Coding Standards

- All code must pass `mypy --strict` for domain, services, and io modules
- Follow PEP 8 with `ruff` enforcement
- Write tests for new functionality
- Update documentation as needed

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Notes

- **Python Version**: Requires Python 3.11+
- **OS Support**: Primary target is Windows 10/11; Linux/Mac may work but are not extensively tested
- **Excel Required**: Output files are Excel format (`.xlsx`)
- **Data Validation**: 21 verification checks ensure data integrity before processing

## 🎉 Status

**Phase 2 - Function 1.1: COMPLETED** ✅

- ✅ T1-T11 completed
- ✅ 64 tests passing
- ✅ Type-safe with Pydantic v2
- ⏳ Executable build (T12) - pending

## 📧 Support

For issues, questions, or contributions, please:
- Open an issue on GitHub
- Check the [USER_GUIDE.md](USER_GUIDE.md) for common troubleshooting
- Review [docs/](docs/) for technical documentation

---

**Built with** Python, CustomTkinter, openpyxl, pandas, and Pydantic.
