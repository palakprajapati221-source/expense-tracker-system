
import sys

from PySide6.QtWidgets import QApplication

from database.db import Database
from ui.main_window import MainWindow
from ui.styles import APP_STYLE


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("Expense Tracker")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    database = Database()

    window = MainWindow(database)
    window.show()

    app.aboutToQuit.connect(database.close)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
