from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
)

from app.services.report_service import ReportService


class DashboardDetailPage(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("pageCard")
        self.rows = []
        self.report_prefix = "dashboard_detail"
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self.title_label = QLabel("جزئیات")
        self.title_label.setObjectName("pageTitle")

        self.export_button = QPushButton("گزارش اکسل")
        self.export_button.clicked.connect(self.export_report)

        self.back_button = QPushButton("بازگشت به داشبورد")

        top_row.addWidget(self.title_label)
        top_row.addStretch()
        top_row.addWidget(self.export_button)
        top_row.addWidget(self.back_button)

        self.summary_label = QLabel("لیست جزئیات")
        self.summary_label.setObjectName("sectionTitle")

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "کد",
            "نام",
            "مبلغ قبلی",
            "مبلغ فعلی",
            "اختلاف",
            "درصد پرداخت",
            "وضعیت",
            "امتیاز ریسک",
            "سطح ریسک",
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)

        layout.addLayout(top_row)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.table)

    def set_data(self, title: str, rows: list, report_prefix: str):
        self.title_label.setText(title)
        self.rows = rows or []
        self.report_prefix = report_prefix
        self.summary_label.setText(f"تعداد رکوردها: {len(self.rows)}")
        self._populate_table()

    def export_report(self):
        try:
            if not self.rows:
                QMessageBox.warning(self, "خطا", "داده‌ای برای گزارش‌گیری وجود ندارد.")
                return

            file_path = ReportService.export_rows_to_excel(
                rows=self.rows,
                report_prefix=self.report_prefix,
                sheet_name="DashboardDetail"
            )

            QMessageBox.information(
                self,
                "گزارش ساخته شد",
                f"گزارش اکسل با موفقیت ساخته شد:\n{file_path}"
            )
        except Exception as e:
            QMessageBox.warning(self, "خطا", f"خطا در تولید گزارش:\n{str(e)}")

    def _populate_table(self):
        self.table.setRowCount(len(self.rows))

        for row_index, row_data in enumerate(self.rows):
            self._set_item(row_index, 0, row_data.get("customer_code", ""))
            self._set_item(row_index, 1, row_data.get("customer_name", ""))
            self._set_item(row_index, 2, self._format_amount(row_data.get("previous_amount", 0)))
            self._set_item(row_index, 3, self._format_amount(row_data.get("current_amount", 0)))
            self._set_item(row_index, 4, self._format_amount(row_data.get("difference", 0)))
            self._set_item(row_index, 5, self._format_percent(row_data.get("payment_percent")))
            self._set_item(row_index, 6, row_data.get("status", ""), self._get_status_color(row_data.get("status", "")))
            self._set_item(row_index, 7, str(row_data.get("risk_score", 0)))
            self._set_item(row_index, 8, row_data.get("risk_level", ""), self._get_risk_color(row_data.get("risk_level", "")))

        self.table.resizeColumnsToContents()

    def _set_item(self, row: int, column: int, text: str, color: QColor = None):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)

        if color:
            item.setForeground(color)

        self.table.setItem(row, column, item)

    def _format_amount(self, value) -> str:
        try:
            return f"{float(value):,.0f}"
        except (TypeError, ValueError):
            return "0"

    def _format_percent(self, value) -> str:
        if value is None:
            return "-"
        try:
            return f"{float(value):.1f}%"
        except (TypeError, ValueError):
            return "-"

    def _get_status_color(self, status: str):
        if status == "بدهکار جدید":
            return QColor("#1e88e5")
        if status == "تسویه شده":
            return QColor("#43a047")
        if status == "افزایش بدهی":
            return QColor("#e53935")
        if status == "کاهش بدهی":
            return QColor("#fb8c00")
        if status == "بدون تغییر":
            return QColor("#8e24aa")
        return None

    def _get_risk_color(self, level: str):
        if level == "کم‌ریسک":
            return QColor("#43a047")
        if level == "متوسط":
            return QColor("#f9a825")
        if level == "پرریسک":
            return QColor("#ef6c00")
        if level == "بحرانی":
            return QColor("#c62828")
        return None