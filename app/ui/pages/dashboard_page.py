from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.repositories.snapshot_repository import SnapshotRepository
from app.services.analysis_service import AnalysisService
from app.services.risk_service import RiskService


class StatCard(QFrame):
    clicked = Signal()

    def __init__(self, title: str, value: str, color: str = "#2f6fed", clickable: bool = False):
        super().__init__()
        self.setObjectName("statCard")
        self.clickable = clickable

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(8)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("statCardTitle")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("statCardValue")
        self.value_label.setStyleSheet(f"color: {color};")
        self.value_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addStretch()

    def set_value(self, value: str):
        self.value_label.setText(value)

    def mousePressEvent(self, event):
        if self.clickable and event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def enterEvent(self, event):
        if self.clickable:
            self.setCursor(Qt.PointingHandCursor)
        super().enterEvent(event)


class DashboardPage(QFrame):
    def __init__(self, open_detail_callback=None):
        super().__init__()
        self.setObjectName("pageCard")
        self.cards = {}
        self.open_detail_callback = open_detail_callback
        self.latest_rows = []
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        title = QLabel("داشبورد")
        title.setObjectName("pageTitle")
        title.setAlignment(Qt.AlignLeft)

        description = QLabel(
            "در این صفحه خلاصه آماری آخرین تحلیل مطالبات نمایش داده می‌شود."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignLeft)

        left_box = QVBoxLayout()
        left_box.setSpacing(10)
        left_box.addWidget(title)
        left_box.addWidget(description)

        self.refresh_button = QPushButton("بروزرسانی")
        self.refresh_button.clicked.connect(self.load_data)
        left_box.addWidget(self.refresh_button, alignment=Qt.AlignLeft)
        left_box.addStretch()

        self.summary_label = QLabel("در حال بارگذاری اطلاعات داشبورد...")
        self.summary_label.setObjectName("sectionTitle")
        self.summary_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        top_row.addLayout(left_box, 1)
        top_row.addStretch()
        top_row.addWidget(self.summary_label, 1)

        self.grid = QGridLayout()
        self.grid.setSpacing(14)

        card_definitions = [
            ("total_customers", "تعداد کل مشتریان", "#1e88e5", True),
            ("total_previous_amount", "جمع مبلغ قبلی", "#6d4c41", False),
            ("total_current_amount", "جمع مبلغ فعلی", "#3949ab", False),
            ("new_count", "بدهکار جدید", "#1e88e5", True),

            ("settled_count", "تسویه شده", "#43a047", True),
            ("increased_count", "افزایش بدهی", "#e53935", True),
            ("decreased_count", "کاهش بدهی", "#fb8c00", True),
            ("unchanged_count", "بدون تغییر", "#8e24aa", True),

            ("low_risk_count", "کم‌ریسک", "#43a047", True),
            ("medium_risk_count", "متوسط", "#f9a825", True),
            ("high_risk_count", "پرریسک", "#ef6c00", True),
            ("critical_risk_count", "بحرانی", "#c62828", True),
        ]

        for index, (key, title_text, color, clickable) in enumerate(card_definitions):
            card = StatCard(title_text, "-", color, clickable)
            if clickable:
                card.clicked.connect(lambda k=key: self.handle_card_click(k))
            self.cards[key] = card

            row = index // 4
            col = index % 4
            self.grid.addWidget(card, row, col)

        grid_container = QWidget()
        grid_container.setLayout(self.grid)

        main_layout.addLayout(top_row)
        main_layout.addWidget(grid_container)
        main_layout.addStretch()

    def load_data(self):
        latest_snapshot = SnapshotRepository.get_latest_snapshot()

        if not latest_snapshot:
            self.summary_label.setText("هنوز هیچ snapshot ی ثبت نشده است.")
            self.latest_rows = []
            self._clear_cards()
            return

        analysis_result = AnalysisService.analyze_snapshot(latest_snapshot["id"])

        if not analysis_result["success"]:
            self.summary_label.setText("خطا در تحلیل اطلاعات داشبورد.")
            self.latest_rows = []
            self._clear_cards()
            return

        rows = RiskService.enrich_analysis_rows(analysis_result["rows"])
        self.latest_rows = rows

        summary = dict(analysis_result["summary"])
        risk_summary = RiskService.build_risk_summary(rows)
        summary.update(risk_summary)

        self.summary_label.setText(
            f"آخرین snapshot: {latest_snapshot['title']} | تاریخ: {latest_snapshot['snapshot_date']}"
        )

        self.cards["total_customers"].set_value(str(summary.get("total_customers", 0)))
        self.cards["total_previous_amount"].set_value(self._format_amount(summary.get("total_previous_amount", 0)))
        self.cards["total_current_amount"].set_value(self._format_amount(summary.get("total_current_amount", 0)))
        self.cards["new_count"].set_value(str(summary.get("new_count", 0)))
        self.cards["settled_count"].set_value(str(summary.get("settled_count", 0)))
        self.cards["increased_count"].set_value(str(summary.get("increased_count", 0)))
        self.cards["decreased_count"].set_value(str(summary.get("decreased_count", 0)))
        self.cards["unchanged_count"].set_value(str(summary.get("unchanged_count", 0)))
        self.cards["low_risk_count"].set_value(str(summary.get("low_risk_count", 0)))
        self.cards["medium_risk_count"].set_value(str(summary.get("medium_risk_count", 0)))
        self.cards["high_risk_count"].set_value(str(summary.get("high_risk_count", 0)))
        self.cards["critical_risk_count"].set_value(str(summary.get("critical_risk_count", 0)))

    def handle_card_click(self, key: str):
        if not self.latest_rows or not self.open_detail_callback:
            return

        title = "جزئیات"
        report_prefix = "dashboard_detail"
        filtered_rows = []

        if key == "total_customers":
            title = "لیست کل مشتریان"
            report_prefix = "total_customers"
            filtered_rows = self.latest_rows
        elif key == "new_count":
            title = "لیست بدهکاران جدید"
            report_prefix = "new_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("status") == "بدهکار جدید"]
        elif key == "settled_count":
            title = "لیست مشتریان تسویه شده"
            report_prefix = "settled_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("status") == "تسویه شده"]
        elif key == "increased_count":
            title = "لیست مشتریان با افزایش بدهی"
            report_prefix = "increased_debt"
            filtered_rows = [r for r in self.latest_rows if r.get("status") == "افزایش بدهی"]
        elif key == "decreased_count":
            title = "لیست مشتریان با کاهش بدهی"
            report_prefix = "decreased_debt"
            filtered_rows = [r for r in self.latest_rows if r.get("status") == "کاهش بدهی"]
        elif key == "unchanged_count":
            title = "لیست مشتریان بدون تغییر"
            report_prefix = "unchanged_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("status") == "بدون تغییر"]
        elif key == "low_risk_count":
            title = "لیست مشتریان کم‌ریسک"
            report_prefix = "low_risk_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("risk_level") == "کم‌ریسک"]
        elif key == "medium_risk_count":
            title = "لیست مشتریان با ریسک متوسط"
            report_prefix = "medium_risk_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("risk_level") == "متوسط"]
        elif key == "high_risk_count":
            title = "لیست مشتریان پرریسک"
            report_prefix = "high_risk_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("risk_level") == "پرریسک"]
        elif key == "critical_risk_count":
            title = "لیست مشتریان بحرانی"
            report_prefix = "critical_risk_customers"
            filtered_rows = [r for r in self.latest_rows if r.get("risk_level") == "بحرانی"]

        self.open_detail_callback(title, filtered_rows, report_prefix)

    def _clear_cards(self):
        for card in self.cards.values():
            card.set_value("-")

    def _format_amount(self, value) -> str:
        try:
            return f"{float(value):,.0f}"
        except (TypeError, ValueError):
            return "0"