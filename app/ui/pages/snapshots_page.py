from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.repositories.snapshot_repository import SnapshotRepository


class SnapshotsPage(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("pageCard")
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("لیست‌ها")
        title.setObjectName("pageTitle")

        description = QLabel(
            "در این بخش همه snapshot های ثبت‌شده نمایش داده می‌شود و می‌توانید آن‌ها را مدیریت یا حذف کنید."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self.summary_label = QLabel("در حال بارگذاری لیست‌ها...")
        self.summary_label.setObjectName("sectionTitle")

        self.refresh_button = QPushButton("بروزرسانی")
        self.refresh_button.clicked.connect(self.load_data)

        self.delete_button = QPushButton("حذف snapshot انتخاب‌شده")
        self.delete_button.clicked.connect(self.delete_selected_snapshot)

        top_row.addWidget(self.summary_label)
        top_row.addStretch()
        top_row.addWidget(self.refresh_button)
        top_row.addWidget(self.delete_button)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "شناسه",
            "عنوان",
            "تاریخ snapshot",
            "تعداد ردیف",
            "فایل منبع",
            "زمان ثبت",
        ])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setStretchLastSection(True)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addLayout(top_row)
        layout.addWidget(self.table)

    def load_data(self):
        snapshots = SnapshotRepository.get_all_snapshots()

        self.table.setRowCount(len(snapshots))

        if not snapshots:
            self.summary_label.setText("هیچ snapshot ی ثبت نشده است.")
            return

        self.summary_label.setText(f"تعداد snapshot ها: {len(snapshots)}")

        for row_index, snapshot in enumerate(snapshots):
            self._set_item(row_index, 0, str(snapshot["id"]))
            self._set_item(row_index, 1, snapshot["title"] or "")
            self._set_item(row_index, 2, snapshot["snapshot_date"] or "")
            self._set_item(row_index, 3, str(snapshot["row_count"] or 0))
            self._set_item(row_index, 4, snapshot["source_file"] or "")
            self._set_item(row_index, 5, snapshot["imported_at"] or "")

        self.table.resizeColumnsToContents()

    def delete_selected_snapshot(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(self, "خطا", "لطفاً ابتدا یک snapshot را انتخاب کنید.")
            return

        snapshot_id_item = self.table.item(selected_row, 0)

        if not snapshot_id_item:
            QMessageBox.warning(self, "خطا", "شناسه snapshot انتخاب‌شده معتبر نیست.")
            return

        snapshot_id = int(snapshot_id_item.text())

        confirm = QMessageBox.question(
            self,
            "تأیید حذف",
            f"آیا از حذف snapshot شماره {snapshot_id} مطمئن هستید؟",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm != QMessageBox.Yes:
            return

        try:
            SnapshotRepository.delete_snapshot(snapshot_id)
            QMessageBox.information(self, "موفق", "snapshot با موفقیت حذف شد.")
            self.load_data()
        except Exception as e:
            QMessageBox.warning(self, "خطا", f"خطا در حذف snapshot:\n{str(e)}")

    def _set_item(self, row: int, column: int, text: str):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row, column, item)