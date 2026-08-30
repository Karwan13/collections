import os
import subprocess
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
)

from app.services.excel_service import ExcelService
from app.services.report_service import ReportService


class ReportsPage(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("pageCard")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("گزارش‌ها")
        title.setObjectName("pageTitle")

        description = QLabel(
            "در این صفحه می‌توانید گزارش اکسل تحلیل آخرین snapshot را تولید کنید، فایل خام استاندارد بسازید و پوشه خروجی را باز کنید."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)

        button_row = QHBoxLayout()
        button_row.setSpacing(12)

        self.export_report_button = QPushButton("تولید گزارش اکسل")
        self.export_report_button.clicked.connect(self.export_report)

        self.create_template_button = QPushButton("ساخت فایل خام")
        self.create_template_button.clicked.connect(self.create_template)

        self.open_reports_button = QPushButton("باز کردن پوشه گزارش‌ها")
        self.open_reports_button.clicked.connect(self.open_reports_folder)

        button_row.addWidget(self.export_report_button)
        button_row.addWidget(self.create_template_button)
        button_row.addWidget(self.open_reports_button)
        button_row.addStretch()

        self.status_title = QLabel("وضعیت عملیات")
        self.status_title.setObjectName("sectionTitle")

        self.status_label = QLabel("هنوز گزارشی ساخته نشده است.")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setWordWrap(True)
        self.status_label.setAlignment(Qt.AlignTop)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addLayout(button_row)
        layout.addSpacing(8)
        layout.addWidget(self.status_title)
        layout.addWidget(self.status_label)
        layout.addStretch()

    def export_report(self):
        try:
            self.export_report_button.setEnabled(False)
            self.status_label.setText("در حال تولید گزارش اکسل...")

            file_path = ReportService.export_latest_analysis_report()

            message = f"گزارش اکسل با موفقیت ساخته شد:\n{file_path}"
            self.status_label.setText(message)
            QMessageBox.information(self, "گزارش ساخته شد", message)

        except Exception as e:
            error_message = f"خطا در تولید گزارش:\n{str(e)}"
            self.status_label.setText(error_message)
            QMessageBox.warning(self, "خطا", error_message)

        finally:
            self.export_report_button.setEnabled(True)

    def create_template(self):
        try:
            template_path = ExcelService.create_raw_import_template()
            message = f"فایل خام با موفقیت ساخته شد:\n{template_path}"
            self.status_label.setText(message)
            QMessageBox.information(self, "فایل خام ساخته شد", message)
        except Exception as e:
            error_message = f"خطا در ساخت فایل خام:\n{str(e)}"
            self.status_label.setText(error_message)
            QMessageBox.warning(self, "خطا", error_message)

    def open_reports_folder(self):
        try:
            folder_path = ReportService.ensure_reports_dir()

            if sys.platform.startswith("win"):
                os.startfile(folder_path)
            elif sys.platform.startswith("darwin"):
                subprocess.Popen(["open", folder_path])
            else:
                subprocess.Popen(["xdg-open", folder_path])

            self.status_label.setText(f"پوشه گزارش‌ها باز شد:\n{folder_path}")

        except Exception as e:
            error_message = f"خطا در باز کردن پوشه گزارش‌ها:\n{str(e)}"
            self.status_label.setText(error_message)
            QMessageBox.warning(self, "خطا", error_message)