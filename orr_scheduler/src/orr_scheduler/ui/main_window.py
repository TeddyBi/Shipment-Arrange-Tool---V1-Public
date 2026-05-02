"""Main UI window stub for ORR Scheduler.

This is a minimal stub implementation. Full UI will be developed in later phase.
"""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
except ImportError:
    ctk = None  # type: ignore

from loguru import logger


class MainWindow:
    """Main application window."""

    def __init__(self) -> None:
        """Initialize main window."""
        if ctk is None:
            msg = "customtkinter not installed. UI not available."
            raise ImportError(msg)

        self.root = ctk.CTk()
        self.root.title("ORR Scheduler")
        self.root.geometry("800x600")

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        # Title
        title = ctk.CTkLabel(
            self.root,
            text="ORR Scheduler - Function 1.1",
            font=("Arial", 20, "bold"),
        )
        title.pack(pady=20)

        # Config Master section
        config_frame = ctk.CTkFrame(self.root)
        config_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(config_frame, text="Config Master:").pack(side="left", padx=5)
        self.config_entry = ctk.CTkEntry(config_frame, width=400)
        self.config_entry.pack(side="left", padx=5)
        ctk.CTkButton(config_frame, text="Chọn...", command=self._select_config).pack(
            side="left", padx=5
        )

        # Demand section
        demand_frame = ctk.CTkFrame(self.root)
        demand_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(demand_frame, text="Weekly Demand:").pack(side="left", padx=5)
        self.demand_entry = ctk.CTkEntry(demand_frame, width=400)
        self.demand_entry.pack(side="left", padx=5)
        ctk.CTkButton(demand_frame, text="Chọn...", command=self._select_demand).pack(
            side="left", padx=5
        )

        # Output section
        output_frame = ctk.CTkFrame(self.root)
        output_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(output_frame, text="Thư mục xuất:").pack(side="left", padx=5)
        self.output_entry = ctk.CTkEntry(output_frame, width=400)
        self.output_entry.pack(side="left", padx=5)
        ctk.CTkButton(output_frame, text="Chọn...", command=self._select_output).pack(
            side="left", padx=5
        )

        # Buttons
        button_frame = ctk.CTkFrame(self.root)
        button_frame.pack(pady=20)

        ctk.CTkButton(button_frame, text="Kiểm tra dữ liệu", command=self._verify).pack(
            side="left", padx=10
        )
        ctk.CTkButton(button_frame, text="Chạy", command=self._run).pack(
            side="left", padx=10
        )

        # Status
        self.status_label = ctk.CTkLabel(self.root, text="Sẵn sàng")
        self.status_label.pack(pady=10)

    def _select_config(self) -> None:
        """Select config master file."""
        path = filedialog.askopenfilename(
            title="Chọn Config Master",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        )
        if path:
            self.config_entry.delete(0, "end")
            self.config_entry.insert(0, path)

    def _select_demand(self) -> None:
        """Select demand file."""
        path = filedialog.askopenfilename(
            title="Chọn Weekly Demand",
            filetypes=[("Excel files", "*.xls"), ("All files", "*.*")],
        )
        if path:
            self.demand_entry.delete(0, "end")
            self.demand_entry.insert(0, path)

    def _select_output(self) -> None:
        """Select output directory."""
        path = filedialog.askdirectory(title="Chọn thư mục xuất")
        if path:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, path)

    def _verify(self) -> None:
        """Verify data."""
        messagebox.showinfo("Thông báo", "Chức năng kiểm tra đang được phát triển")

    def _run(self) -> None:
        """Run processing."""
        config_path = self.config_entry.get()
        demand_path = self.demand_entry.get()
        output_dir = self.output_entry.get()

        if not config_path or not demand_path or not output_dir:
            messagebox.showerror("Lỗi", "Vui lòng chọn đầy đủ các file và thư mục")
            return

        messagebox.showinfo("Thông báo", "Chức năng xử lý đang được phát triển")

    def run(self) -> None:
        """Run the application."""
        logger.info("Starting UI")
        self.root.mainloop()


def main() -> None:
    """Main entry point."""
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
