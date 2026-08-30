from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QDateEdit,
)

from app.services.excel_service import ExcelService
from app.services.import_service import ImportService


class ImportPage(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("pageCard")
        self.selected_file_path = ""
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        title = QLabel("ثبت فایل جدید")
        title.setObjectName("pageTitle")

        description = QLabel(
            "در این بخش فایل اکسل بدهکاران را انتخاب کنید، تاریخ snapshot را از تقویم تعیین کنید و سپس عملیات ثبت را انجام دهید."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        form_container = QWidget()
        form_layout = QFormLayout(form_container)
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setFormAlignment(Qt.AlignTop)
        form_layout.setContentsMargins(0, 8, 0, 0)
        form_layout.setHorizontalSpacing(16)
        form_layout.setVerticalSpacing(14)

        self.file_path_input = QLineEdit()
        self.file_path_input.setReadOnly(True)
        self.file_path_input.setPlaceholderText("مسیر فایل اکسل انتخاب‌شده در اینجا نمایش داده می‌شود")

        browse_button = QPushButton("انتخاب فایل")
        browse_button.clicked.connect(self.browse_file)

        file_row = QWidget()
        file_row_layout = QHBoxLayout(file_row)
        file_row_layout.setContentsMargins(0, 0, 0, 0)
        file_row_layout.setSpacing(10)
        file_row_layout.addWidget(self.file_path_input)
        file_row_layout.addWidget(browse_button)

        self.snapshot_date_edit = QDateEdit()
        self.snapshot_date_edit.setCalendarPopup(True)
        self.snapshot_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.snapshot_date_edit.setDate(QDate.currentDate())

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("مثلاً: لیست مطالبات پایان ماه")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("توضیحات اختیاری...")
        self.description_input.setFixedHeight(120)

        form_layout.addRow("فایل اکسل:", file_row)
        form_layout.addRow("تاریخ snapshot:", self.snapshot_date_edit)
        form_layout.addRow("عنوان:", self.title_input)
        form_layout.addRow("توضیحات:", self.description_input)

        button_row = QWidget()
        button_layout = QHBoxLayout(button_row)
        button_layout.setContentsMargins(0, 12, 0, 0)
        button_layout.setSpacing(12)

        self.import_button = QPushButton("ثبت و ذخیره")
        self.import_button.clicked.connect(self.import_snapshot)

        self.template_button = QPushButton("ساخت فایل خام")
        self.template_button.clicked.connect(self.create_template)

        self.clear_button = QPushButton("پاک کردن فرم")
        self.clear_button.clicked.connect(self.clear_form)

        button_layout.addWidget(self.import_button)
        button_layout.addWidget(self.template_button)
        button_layout.addWidget(self.clear_button)
        button_layout.addStretch()

        self.status_box = QFrame()
        self.status_box.setObjectName("statusBox")

        status_layout = QVBoxLayout(self.status_box)
        status_layout.setContentsMargins(16, 16, 16, 16)
        status_layout.setSpacing(8)

        status_title = QLabel("وضعیت عملیات")
        status_title.setObjectName("sectionTitle")

        self.status_label = QLabel("هنوز عملیاتی انجام نشده است.")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setWordWrap(True)

        status_layout.addWidget(status_title)
        status_layout.addWidget(self.status_label)

        main_layout.addWidget(form_container)
        main_layout.addWidget(button_row)
        main_layout.addWidget(self.status_box)
        main_layout.addStretch()

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "انتخاب فایل اکسل",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if file_path:
            self.selected_file_path = file_path
            self.file_path_input.setText(file_path)
            self.status_label.setText("فایل انتخاب شد. آماده ثبت است.")

    def import_snapshot(self):
        file_path = self.selected_file_path.strip()
        snapshot_date = self.snapshot_date_edit.date().toString("yyyy-MM-dd")
        title = self.title_input.text().strip()
        description = self.description_input.toPlainText().strip()

        if not file_path:
            self._show_warning("خطا", "لطفاً ابتدا فایل اکسل را انتخاب کنید.")
            return

        try:
            self.import_button.setEnabled(False)
            self.status_label.setText("در حال ثبت فایل و ذخیره اطلاعات...")

            result = ImportService.import_snapshot(
                file_path=file_path,
                snapshot_date=snapshot_date,
                title=title,
                description=description
            )

            if result["success"]:
                message = (
                    f"ثبت فایل با موفقیت انجام شد.\n"
                    f"شناسه snapshot: {result['snapshot_id']}\n"
                    f"تعداد ردیف ثبت‌شده: {result['row_count']}"
                )
                self.status_label.setText(message)
                self._show_info("موفق", message)
            else:
                error_text = "\n".join(result["errors"])
                self.status_label.setText(f"ثبت انجام نشد:\n{error_text}")
                self._show_warning("خطا در ثبت", error_text)

        except Exception as e:
            error_message = f"خطا در پردازش فایل:\n{str(e)}"
            self.status_label.setText(error_message)
            self._show_warning("خطای سیستمی", error_message)

        finally:
            self.import_button.setEnabled(True)

    def create_template(self):
        try:
            template_path = ExcelService.create_raw_import_template()
            message = f"فایل خام با موفقیت ساخته شد:\n{template_path}"
            self.status_label.setText(message)
            self._show_info("فایل خام ساخته شد", message)
        except Exception as e:
            error_message = f"خطا در ساخت فایل خام:\n{str(e)}"
            self.status_label.setText(error_message)
            self._show_warning("خطا", error_message)

    def clear_form(self):
        self.selected_file_path = ""
        self.file_path_input.clear()
        self.snapshot_date_edit.setDate(QDate.currentDate())
        self.title_input.clear()
        self.description_input.clear()
        self.status_label.setText("فرم پاک شد. آماده ثبت فایل جدید هستید.")

    def _show_info(self, title: str, message: str):
        QMessageBox.information(self, title, message)

    def _show_warning(self, title: str, message: str):
        QMessageBox.warning(self, title, message)