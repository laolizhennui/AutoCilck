import sys
from PySide6.QtWidgets import QApplication
from ui import AutoClicker


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AutoClicker()
    window.show()
    sys.exit(app.exec())