from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt

class FloatingWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # 设置无边框窗口，移除状态栏
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        
        layout = QVBoxLayout()

        label = QLabel("这是一个悬浮窗")
        layout.addWidget(label)

        self.setLayout(layout)
        
        # 设置窗口位置到左上角
        self.move(0, 0)

if __name__ == "__main__":
    app = QApplication([])
    window = FloatingWindow()
    window.show()
    app.exec()