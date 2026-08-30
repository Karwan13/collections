from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.ui.pages.dashboard_page import DashboardPage
from app.ui.pages.dashboard_detail_page import DashboardDetailPage
from app.ui.pages.import_page import ImportPage
from app.ui.pages.snapshots_page import SnapshotsPage
from app.ui.pages.customers_page import CustomersPage
from app.ui.pages.reports_page import ReportsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("سامانه تحلیل مطالبات")
        self.resize(1400, 850)
        self._setup_ui()
        self._apply_styles()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(260)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(16)

        title_label = QLabel("سامانه تحلیل مطالبات")
        title_label.setObjectName("appTitle")
        title_label.setAlignment(Qt.AlignCenter)

        subtitle_label = QLabel("نسخه تک‌کاربره مدیریت بدهکاران")
        subtitle_label.setObjectName("appSubtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)

        self.menu_list = QListWidget()
        self.menu_list.setObjectName("menuList")
        self.menu_list.setSpacing(8)

        menu_items = [
            "داشبورد",
            "ثبت فایل جدید",
            "مشتریان",
            "لیست‌ها",
            "گزارش‌ها",
        ]

        for item_text in menu_items:
            item = QListWidgetItem(item_text)
            self.menu_list.addItem(item)

        self.menu_list.setCurrentRow(0)

        sidebar_layout.addWidget(title_label)
        sidebar_layout.addWidget(subtitle_label)
        sidebar_layout.addSpacing(12)
        sidebar_layout.addWidget(self.menu_list)

        self.content_frame = QFrame()
        self.content_frame.setObjectName("contentFrame")

        content_layout = QVBoxLayout(self.content_frame)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()

        self.dashboard_page = DashboardPage(open_detail_callback=self.open_dashboard_detail)
        self.dashboard_detail_page = DashboardDetailPage()
        self.dashboard_detail_page.back_button.clicked.connect(self.back_to_dashboard)

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(ImportPage())
        self.stack.addWidget(CustomersPage())
        self.stack.addWidget(SnapshotsPage())
        self.stack.addWidget(ReportsPage())
        self.stack.addWidget(self.dashboard_detail_page)

        content_layout.addWidget(self.stack)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_frame)

        self.menu_list.currentRowChanged.connect(self.change_page)

    def change_page(self, index: int):
        if index < 5:
            self.stack.setCurrentIndex(index)

    def open_dashboard_detail(self, title: str, rows: list, report_prefix: str):
        self.dashboard_detail_page.set_data(title, rows, report_prefix)
        self.stack.setCurrentWidget(self.dashboard_detail_page)

    def back_to_dashboard(self):
        self.menu_list.setCurrentRow(0)
        self.stack.setCurrentWidget(self.dashboard_page)

    def _apply_styles(self):
        self.setFont(QFont("Segoe UI", 10))

        self.setStyleSheet("""
            QMainWindow {
                background-color: #f4f7fb;
            }

            #sidebar {
                background-color: #182339;
                border: none;
            }

            #appTitle {
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 8px;
            }

            #appSubtitle {
                color: #b7c3d7;
                font-size: 11px;
                padding-bottom: 8px;
            }

            #contentFrame {
                background-color: #f4f7fb;
            }

            QListWidget#menuList {
                background-color: transparent;
                border: none;
                color: white;
                outline: none;
                font-size: 14px;
            }

            QListWidget#menuList::item {
                background-color: transparent;
                border-radius: 10px;
                padding: 14px 16px;
                margin: 2px 0px;
            }

            QListWidget#menuList::item:selected {
                background-color: #2f4f7f;
                color: white;
                font-weight: bold;
            }

            QListWidget#menuList::item:hover {
                background-color: #22314f;
            }

            QFrame#pageCard {
                background-color: white;
                border-radius: 16px;
                border: 1px solid #e4eaf2;
            }

            QFrame#statCard {
                background-color: white;
                border: 1px solid #dde6f0;
                border-radius: 14px;
            }

            QLabel#statCardTitle {
                font-size: 13px;
                color: #617287;
            }

            QLabel#statCardValue {
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#pageTitle {
                font-size: 22px;
                font-weight: bold;
                color: #1d2a3a;
            }

            QLabel#pageDescription {
                font-size: 13px;
                color: #66758a;
            }

            QLabel#sectionTitle {
                font-size: 15px;
                font-weight: bold;
                color: #1d2a3a;
            }

            QLabel#statusLabel {
                font-size: 13px;
                color: #445468;
                line-height: 1.6;
            }

            QFrame#statusBox {
                background-color: #f8fbff;
                border: 1px solid #d9e6f2;
                border-radius: 14px;
            }

            QLineEdit, QTextEdit, QDateEdit, QComboBox {
                background-color: white;
                border: 1px solid #ccd6e2;
                border-radius: 10px;
                padding: 10px 12px;
                font-size: 13px;
                color: #1d2a3a;
            }

            QLineEdit:focus, QTextEdit:focus, QDateEdit:focus, QComboBox:focus {
                border: 1px solid #4b7bec;
            }

            QPushButton {
                background-color: #2f6fed;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #255ed0;
            }

            QPushButton:disabled {
                background-color: #9db7ea;
                color: #eef4ff;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #dbe4ee;
                border-radius: 12px;
                gridline-color: #edf2f7;
                font-size: 13px;
            }

            QHeaderView::section {
                background-color: #eef4fb;
                color: #314255;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #dbe4ee;
                font-weight: bold;
            }
        """)