# Coding Rules — ORR Scheduler

> Mirror từ IMPLEMENTATION_PLAN.md §6

## 1. Naming

- Classes: `PascalCase` (e.g., `DemandBlock`)
- Functions/methods/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Files/modules: `snake_case.py`
- Private members: leading underscore `_internal`
- Tất cả names **English only**

## 2. Strings

- Comments, docstrings, log messages, exception messages: **English**
- UI labels, dialog text hiển thị cho end-user: **Vietnamese (UTF-8)**
- Dùng f-strings, không dùng `%` hoặc `.format()`

## 3. Type hints

- **Bắt buộc** cho tất cả public functions/methods
- Dùng `from __future__ import annotations` ở đầu mọi Python file
- Dùng modern syntax: `list[int]`, `dict[str, int]`, `int | None` (không `Optional`, không `List`)
- `mypy --strict` PHẢI pass cho `domain/`, `services/`, `io/`

## 4. Imports

- Thứ tự: stdlib → third-party → local. Enforced bởi `ruff` (`I` rule)
- Chỉ absolute imports: `from orr_scheduler.domain.material import Material`
- Không wildcard imports

## 5. Constants

- Tất cả sheet names, header positions, cell addresses vào `config/constants.py`
- **Không bao giờ hard-coded** trong service/IO code

## 6. Exceptions

- Custom hierarchy trong `utils/exceptions.py`
- **Không bao giờ** catch bare `Exception` trừ:
  - Top-level UI handler (để show error dialog)
  - Test fixtures
- Luôn re-raise như custom exception với context

## 7. Logging

- Dùng `loguru.logger`. Configured một lần trong `utils/logging_setup.py`
- Log levels:
  - `DEBUG`: variable values trong processing
  - `INFO`: lifecycle events ("Loading X", "Processed N blocks")
  - `WARNING`: non-blocking issues tìm thấy bởi verifier
  - `ERROR`: blocking issues, exceptions
- Mọi log line: English
- Format: `{time} | {level} | {module} | {message}`
- Log files rotate ở 10MB, giữ 7 ngày

## 8. Paths

- Dùng `pathlib.Path`, không `os.path`
- Validate user-input paths exist trước khi mở

## 9. Forbidden patterns

- `print()` ngoài `__main__.py` debug
- Mutable default args
- `time.sleep()` trong service layer
- Direct widget manipulation từ non-UI thread
- Hard-coded English strings hiển thị cho user (phải ở `ui/` only)
