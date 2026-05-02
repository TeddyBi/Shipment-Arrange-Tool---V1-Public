# Hướng dẫn chạy ORR Scheduler - Function 1.1 (End User)

## 📋 Yêu cầu hệ thống
- Windows 10/11
- Python 3.12+ (đã cài đặt)
- Excel để xem output files

## 🚀 Cách 1: Chạy bằng Python Script (Đơn giản nhất)

### Bước 1: Chuẩn bị files
1. Đặt file **Config Master** (`.xlsx`) vào thư mục `samples/`
2. Đặt file **Demand** (`.xls`) vào thư mục `samples/`

### Bước 2: Chạy script
```powershell
# Mở PowerShell tại thư mục orr_scheduler
cd orr_scheduler

# Activate virtual environment
.venv\Scripts\activate.ps1

# Chạy script
python run_demo.py
```

### Bước 3: Xem kết quả
- Output file sẽ được tạo trong thư mục `output/`
- Tên file: `Weekly_Demand_Modified_YYYYMMDD_HHMMSS.xlsx`
- Mở file Excel để xem 3 sheets:
  - **Demand Detail**: Chi tiết demand với Cum.Delta updated
  - **Group Demand**: Tổng hợp theo group
  - **No Data Material**: Materials thiếu data (nếu có)

---

## 🎨 Cách 2: Chạy bằng UI (CustomTkinter)

### Bước 1: Khởi động UI
```powershell
cd orr_scheduler
.venv\Scripts\activate.ps1
python -m orr_scheduler.ui.main_window
```

### Bước 2: Sử dụng UI
1. **Chọn Config Master**: Click "Chọn..." → chọn file `.xlsx`
2. **Chọn Weekly Demand**: Click "Chọn..." → chọn file `.xls`
3. **Chọn thư mục xuất**: Click "Chọn..." → chọn thư mục output
4. **Kiểm tra dữ liệu**: Click button để verify (optional)
5. **Chạy**: Click button "Chạy" để process

**Note:** UI hiện tại là stub version, chưa có full functionality. Recommend dùng Cách 1.

---

## 🔧 Cách 3: Chạy từng bước thủ công (Advanced)

### Bước 1: Activate environment
```powershell
cd orr_scheduler
.venv\Scripts\activate.ps1
python
```

### Bước 2: Import modules
```python
from pathlib import Path
from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.services.verifier import Verifier
from orr_scheduler.services.demand_processor import DemandProcessor
from orr_scheduler.services.group_aggregator import GroupAggregator
from orr_scheduler.io.writers.demand_modified_writer import DemandModifiedWriter
```

### Bước 3: Setup paths
```python
config_path = Path("samples/Config Master Demo.xlsx")
demand_path = Path("samples/Demand Demo.xls")
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)
```

### Bước 4: Load data
```python
# Load Config Master
config = ConfigMasterReader(config_path).load()
print(f"Loaded {len(config.materials)} materials")

# Load Demand
demand = DemandReader(demand_path).load()
print(f"Loaded {len(demand.blocks)} blocks, {len(demand.week_columns)} weeks")
```

### Bước 5: Verify data
```python
verifier = Verifier(config_path=config_path, demand_path=demand_path, output_dir=output_dir)

# Pre-load checks
pre_report = verifier.run_pre_load()
if pre_report.has_error:
    print("Pre-load errors:")
    for err in pre_report.errors:
        print(f"  [{err.code}] {err.title_vi}")
else:
    print("✓ Pre-load checks passed")

# Full verification
full_report = verifier.run_all(config, demand)
if full_report.has_error:
    print("Verification errors:")
    for err in full_report.errors:
        print(f"  [{err.code}] {err.title_vi}")
else:
    print(f"✓ Verification passed ({len(full_report.warnings)} warnings)")
```

### Bước 6: Process demand
```python
processor = DemandProcessor(config)
valid_blocks, no_data = processor.process(demand)
print(f"Processed {len(valid_blocks)} valid blocks")
if no_data:
    print(f"Warning: {len(no_data)} materials with missing data")
```

### Bước 7: Aggregate by group
```python
aggregator = GroupAggregator()
groups = aggregator.aggregate(valid_blocks)
print(f"Created {len(groups)} group summaries")
```

### Bước 8: Write output
```python
writer = DemandModifiedWriter()
output_file = writer.write(output_dir, demand, valid_blocks, groups, no_data)
print(f"✓ Output written: {output_file}")
```

### Bước 9: Exit Python
```python
exit()
```

---

## 📊 Hiểu kết quả

### Output File Structure

#### Sheet 1: Demand Detail
- Copy toàn bộ demand file gốc
- **Updated columns:**
  - Col C (Group Index): Điền group index cho mỗi material
  - Col D (UPN): Điền UPN cho CFM PO và Cum.Delta rows
  - Cols M onwards (Cum.Delta row): Cập nhật giá trị Cum.Delta đã tính

#### Sheet 2: Group Demand
- **Material rows:** Mỗi material có 1 row với CUM Demand values
- **Group total rows:** Mỗi group có 1 row tổng với CUM Delta (màu xanh nhạt)
- Sorted theo Group Index ascending

#### Sheet 3: No Data Material
- List các materials thiếu data (Group Index, MPQ, hoặc Project)
- Nếu không có materials thiếu data → sheet chỉ có headers

---

## ❓ Troubleshooting

### Lỗi: "Config Master not found"
→ Đảm bảo file Config Master có trong `samples/` directory

### Lỗi: "Demand file not found"
→ Đảm bảo file Demand có trong `samples/` directory

### Lỗi: Verification failed
→ Xem chi tiết lỗi trong log, fix data theo V-code requirements

### Lỗi: "Cannot write output file"
→ Đóng file Excel nếu đang mở, hoặc chọn thư mục output khác

---

## 💡 Tips

1. **Backup files:** Luôn backup files gốc trước khi process
2. **Check logs:** Xem console output để hiểu quá trình xử lý
3. **Verify output:** Mở Excel file và spot-check một vài values
4. **Multiple runs:** Mỗi lần chạy tạo file mới với timestamp khác nhau

---

## 📞 Support

Nếu gặp vấn đề, check:
1. Console logs để xem error messages
2. Verification report để xem V-code nào failed
3. Input files có đúng format không
