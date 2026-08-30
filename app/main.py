import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.database.init_db import init_database
from app.ui.main_window import MainWindow


def main():
    init_database()

    app = QApplication(sys.argv)
    app.setApplicationName("سامانه تحلیل مطالبات")
    app.setLayoutDirection(Qt.RightToLeft)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

    #python -m app.main