import PySide6.QtWidgets as QtWidgets
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPainterPath, QPen, QColor

text_style = """
QLabel {
    background-color: rgba(0, 0, 0, 150);
    color: white;
    border-radius: 3px;
    padding: 2px 5px;
    font-weight: bold;
    font-size: 12px;
    qproperty-alignment: AlignCenter;
}
"""


class StyledLabel(QtWidgets.QLabel):
    def __init__(self, text=""):
        super().__init__(text)
        self.outline_color = QColor(0, 0, 0, 200)  # 黑色描边
        self.outline_width = 2  # 描边宽度

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 创建路径用于绘制描边
        path = QPainterPath()
        path.addText(0, self.fontMetrics().ascent(), self.font(), self.text())

        # 绘制描边
        pen = QPen(self.outline_color)
        pen.setWidth(self.outline_width)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

        # 绘制文字
        painter.setPen(QPen(QColor(255, 255, 255)))  # 白色文字
        painter.setBrush(Qt.NoBrush)
        painter.drawText(0, self.fontMetrics().ascent(), self.text())


class FloatingStatusWindow(QtWidgets.QWidget):
    def __init__(self, auto_clicker):
        super().__init__()
        self.auto_clicker = auto_clicker
        self.dragging = False
        self.drag_position = None
        self.move(0,0)
        self.initUI()
        
        # 创建定时器更新状态
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_status)
        self.timer.start(100)  # 每100ms更新一次

    def initUI(self):
        # 设置无边框透明窗口，移除状态栏
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        # 设置窗口透明
        self.setAttribute(Qt.WA_TranslucentBackground)

        layout = QtWidgets.QVBoxLayout()

        # 创建状态标签（使用自定义描边标签）
        self.left_status_label = StyledLabel("左键: 关闭")
        self.right_status_label = StyledLabel("右键: 关闭")

        self.left_status_label.setStyleSheet(text_style)
        self.right_status_label.setStyleSheet(text_style)

        layout.addWidget(self.left_status_label)
        layout.addWidget(self.right_status_label)

        self.setLayout(layout)

        # 设置窗口大小
        self.resize(120, 60)
        
        # 初始化拖动相关变量
        self.dragging = False
        self.drag_position = None
        
        # 设置鼠标跟踪
        self.setMouseTracking(True)
        
        # 设置光标样式为可移动
        self.setCursor(Qt.SizeAllCursor)

    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        if self.dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = False
            self.auto_clicker.floating_window_x.blockSignals(True)
            self.auto_clicker.floating_window_y.blockSignals(True)
            self.auto_clicker.floating_window_x.setValue(self.x())
            self.auto_clicker.floating_window_y.setValue(self.y())
            self.auto_clicker.floating_window_x.blockSignals(False)
            self.auto_clicker.floating_window_y.blockSignals(False)
            self.auto_clicker.save_config()
            event.accept()

    def update_status(self):
        # 更新左键状态
        if self.auto_clicker.left_active:
            self.left_status_label.setText("左键: 点击中")
            self.left_status_label.setStyleSheet(text_style)
        elif self.auto_clicker.left_toggle.isChecked():
            self.left_status_label.setText("左键: 已启用")
            self.left_status_label.setStyleSheet(text_style)
        else:
            self.left_status_label.setText("左键: 关闭")
            self.left_status_label.setStyleSheet(text_style)    

        # 更新右键状态
        if self.auto_clicker.right_active:
            self.right_status_label.setText("右键: 点击中")
            self.right_status_label.setStyleSheet(text_style)
        elif self.auto_clicker.right_toggle.isChecked():
            self.right_status_label.setText("右键: 已启用")
            self.right_status_label.setStyleSheet(text_style)
        else:
            self.right_status_label.setText("右键: 关闭")
            self.right_status_label.setStyleSheet(text_style)
