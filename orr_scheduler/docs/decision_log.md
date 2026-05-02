# Decision Log — ORR Scheduler

> Mirror từ IMPLEMENTATION_PLAN.md §1

| ID | Chủ đề | Quyết định |
|---|---|---|
| D-01 | Stock Adjust schema | 3 cột: `UPN \| Adjust Qty \| Adjust Time`. Đọc với `data_only=True` để evaluate `=+C2+7` formulas. |
| D-02 | Material Group col C trong Demand file | **Ghi đè** bởi Group Index từ Config Master. Giá trị gốc bị loại bỏ. |
| D-03 | Strategy details | Hoãn đến Phase 2. F1.1 chỉ tạo scaffolds modules. |
| D-04 | Project (FG) field | Mỗi UPN xuất hiện một lần trong Config Master; nhiều FGs phân tách bởi `/`. |
| D-05 | Missing data warnings | Missing Group Index → **loại khỏi main outputs + list trong "No Data Material" sheet**. Missing MPQ/Project → bao gồm trong main outputs nhưng **cũng list trong "No Data Material" sheet** với lý do. |
| D-06 | Strategy conflict | Verifier WARN. Block run nếu có. (Phase 2 scope.) |
| D-07 | Column M (B/L) | Demand ngoài time frame. Dùng làm seed cho cả Cum.Delta và Cum.Demand. |
| D-08 | Số tuần | **Phát hiện động** từ Row 1 của Demand file. Mặc định 52 nếu user không chỉ định. |
| D-09 | String normalization | `str(x).replace("\\xa0", " ").strip().upper()`. Áp dụng cho TẤT CẢ keys: UPN, Project, Material Group, sheet names. KHÔNG BAO GIỜ dùng `==` trực tiếp. |
| D-10 | Stack | Python 3.11 + CustomTkinter + openpyxl + xlrd 2.0+ + pandas + pydantic v2 + loguru + PyInstaller. |
| D-11 | OS Target | Windows 10/11 64-bit. |
| D-12 | Pre-run verification | Bắt buộc trước mỗi function execution. ERROR blocks run; WARN yêu cầu user confirmation. |
| **D-13** | **Adjust Time mismatch** | **ERROR**. Nếu `Adjust Time` không exact-match bất kỳ week date nào trong Row 1, fail verification. |
| **D-14** | **Group Index ≤ 0** | **ERROR**. Group Index phải là positive integer. |
| **D-15** | **Date row 1 không cách nhau 7 ngày** | **ERROR**. Dates phải sequential, ascending, chính xác cách nhau 7 ngày. |
| **D-16** | **No Data Material sheet** | Luôn emit làm sheet thứ 3. List mọi UPN missing bất kỳ: Group Index, MPQ, Project. Có columns: `UPN \| Missing Group Index \| Missing MPQ \| Missing Project \| Note`. |
| **D-17** | **Group Demand sheet structure** | Thêm `Tag` column ở col D. Mỗi material row: `Tag = "CUM Demand"`. Group total row: `Tag = "CUM Delta"`. Week columns shift để bắt đầu ở col E. |
| **D-18** | **Output filter** | Demand Detail và Group Demand chỉ bao gồm UPNs có **valid Group Index**. UPNs không có Group Index chỉ đi vào "No Data Material" sheet. |
| **D-19** | **Group ordering** | Ascending theo Group Index. UPNs trong group: thứ tự xuất hiện trong Demand file. |
| **D-20** | **Format preservation** | Chỉ preserve data formatting: column widths, freeze pane, basic font/fill/border. KHÔNG preserved: macros, embedded objects, complex conditional formatting. Output là `.xlsx`. |
| **D-21** | **Output filename** | `Weekly_Demand_Modified_<YYYYMMDD_HHMMSS>.xlsx`. Timestamp ngăn accidental overwrite. |
