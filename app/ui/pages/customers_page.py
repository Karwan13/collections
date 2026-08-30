from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.repositories.snapshot_repository import SnapshotRepository
from app.services.analysis_service import AnalysisService
from app.services.risk_service import RiskService


class CustomersPage(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("pageCard")
        self.all_rows = []
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("مشتریان")
        title.setObjectName("pageTitle")

        description = QLabel(
            "در این صفحه آخرین تحلیل مطالبات نمایش داده می‌شود. اطلاعات بر اساس آخرین snapshot ثبت‌شده محاسبه می‌گردد."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("جستجو بر اساس کد یا نام مشتری...")
        self.search_input.textChanged.connect(self.apply_filters)

        self.status_filter = QComboBox()
        self.status_filter.addItems([
            "همه وضعیت‌ها",
            "بدهکار جدید",
            "تسویه شده",
            "افزایش بدهی",
            "کاهش بدهی",
            "بدون تغییر",
        ])
        self.status_filter.currentIndexChanged.connect(self.apply_filters)

        self.risk_filter = QComboBox()
        self.risk_filter.addItems([
            "همه سطوح ریسک",
            "کم‌ریسک",
            "متوسط",
            "پرریسک",
            "بحرانی",
        ])
        self.risk_filter.currentIndexChanged.connect(self.apply_filters)

        self.clear_filters_button = QPushButton("پاک کردن فیلترها")
        self.clear_filters_button.clicked.connect(self.clear_filters)

        self.refresh_button = QPushButton("بروزرسانی")
        self.refresh_button.clicked.connect(self.load_data)

        filter_row.addWidget(self.search_input)
        filter_row.addWidget(self.status_filter)
        filter_row.addWidget(self.risk_filter)
        filter_row.addWidget(self.clear_filters_button)
        filter_row.addWidget(self.refresh_button)

        self.summary_label = QLabel("در حال بارگذاری اطلاعات...")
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

        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addLayout(filter_row)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.table)

    def load_data(self):
        latest_snapshot = SnapshotRepository.get_latest_snapshot()

        if not latest_snapshot:
            self.summary_label.setText("هنوز هیچ snapshot ی ثبت نشده است.")
            self.table.setRowCount(0)
            self.all_rows = []
            return

        analysis_result = AnalysisService.analyze_snapshot(latest_snapshot["id"])

        if not analysis_result["success"]:
            self.summary_label.setText("خطا در تحلیل اطلاعات.")
            self.table.setRowCount(0)
            self.all_rows = []
            return

        self.all_rows = RiskService.enrich_analysis_rows(analysis_result["rows"])
        self.apply_filters()

    def apply_filters(self):
        search_text = self.search_input.text().strip().lower()
        selected_status = self.status_filter.currentText()
        selected_risk = self.risk_filter.currentText()

        filtered_rows = []

        for row in self.all_rows:
            customer_code = str(row.get("customer_code", "")).lower()
            customer_name = str(row.get("customer_name", "")).lower()
            status = row.get("status", "")
            risk_level = row.get("risk_level", "")

            matches_search = (
                not search_text
                or search_text in customer_code
                or search_text in customer_name
            )

            matches_status = (
                selected_status == "همه وضعیت‌ها"
                or status == selected_status
            )

            matches_risk = (
                selected_risk == "همه سطوح ریسک"
                or risk_level == selected_risk
            )

            if matches_search and matches_status and matches_risk:
                filtered_rows.append(row)

        self._populate_table(filtered_rows)
        self.summary_label.setText(
            f"تعداد نمایش‌داده‌شده: {len(filtered_rows)} از {len(self.all_rows)} رکورد"
        )

    def clear_filters(self):
        self.search_input.clear()
        self.status_filter.setCurrentIndex(0)
        self.risk_filter.setCurrentIndex(0)
        self.apply_filters()

    def _populate_table(self, rows):
        self.table.setRowCount(len(rows))

        for row_index, row_data in enumerate(rows):
            self._set_item(row_index, 0, row_data["customer_code"])
            self._set_item(row_index, 1, row_data["customer_name"])
            self._set_item(row_index, 2, self._format_amount(row_data["previous_amount"]))
            self._set_item(row_index, 3, self._format_amount(row_data["current_amount"]))
            self._set_item(row_index, 4, self._format_amount(row_data["difference"]))
            self._set_item(row_index, 5, self._format_percent(row_data["payment_percent"]))
            self._set_item(row_index, 6, row_data["status"], self._get_status_color(row_data["status"]))
            self._set_item(row_index, 7, str(row_data["risk_score"]))
            self._set_item(row_index, 8, row_data["risk_level"], self._get_risk_color(row_data["risk_level"]))

        self.table.resizeColumnsToContents()

    def _set_item(self, row: int, column: int, text: str, color: QColor = None):
        item = QTableWidgetItem(text)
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
            return QColor("#6d4c41")
        return None

    def _get_risk_color(self, level: str):
        if level == "کم‌ریسک":
            return QColor("#43a047")
        if level == "متوسط":
            return QColor("#fb8c00")
        if level == "پرریسک":
            return QColor("#ef6c00")
        if level == "بحرانی":
            return QColor("#d32f2f")
        return None