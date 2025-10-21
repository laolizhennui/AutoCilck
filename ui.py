from operator import imod
import time
import threading
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QCheckBox,
    QHBoxLayout,
    QSpinBox,
    QLineEdit,
)
from PySide6.QtCore import Qt, Signal
from pynput import keyboard, mouse
import defines
import util
import ctypes
import json
import floating_status_window


click_dll = ctypes.WinDLL("./click.dll")
# 点击+计时+等待函数
click_dll.left_click_with_timing.argtypes = [ctypes.c_double]
click_dll.left_click_with_timing.restype = None
click_dll.right_click_with_timing.argtypes = [ctypes.c_double]
click_dll.right_click_with_timing.restype = None


class AutoClicker(QWidget):
    update_signal = Signal(str, bool)

    def get_left_cps(self):
        return self.left_cps_input.value()

    def get_right_cps(self):
        return self.right_cps_input.value()

    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.init_ui()
        self.left_active = False
        self.right_active = False
        self.listener = None
        self.start_listener()
        
        # 创建悬浮窗
        self.floating_window = floating_status_window.FloatingStatusWindow(self)
        
        # 加载保存的悬浮窗位置
        if "floating_window_position" in self.config:
            position = self.config["floating_window_position"]
            x = position.get("x", 0)
            y = position.get("y", 0)
            self.floating_window.move(x, y)
        
        # 根据配置决定是否显示悬浮窗
        if self.config.get("show_floating_window", True):
            self.floating_window.show()
        else:
            self.floating_window.hide()

    def closeEvent(self, event):
        self.save_config()
                # 添加悬浮窗位置保存        # 关闭悬浮窗
        if hasattr(self, 'floating_window'):
            self.floating_window.close()
               
        event.accept()

    def init_ui(self):
        layout = QVBoxLayout()

        """ 快捷键设置 """
        hotkey_layout = QHBoxLayout()
        hotkey_layout.addWidget(QLabel("左键快捷键:"))
        self.left_hotkey = QLineEdit(self.config.get("left_hotkey", "F6"))
        self.left_hotkey.focusInEvent = lambda e: self.start_key_capture("left")
        self.left_hotkey.focusOutEvent = lambda e: self.stop_key_capture()
        hotkey_layout.addWidget(self.left_hotkey)
        self.left_hotkey.setReadOnly(True)  # 只读模式，外观不变

        hotkey_layout.addWidget(QLabel("右键快捷键:"))
        self.right_hotkey = QLineEdit(self.config.get("right_hotkey", "F7"))
        self.right_hotkey.focusInEvent = lambda e: self.start_key_capture("right")
        self.right_hotkey.focusOutEvent = lambda e: self.stop_key_capture()
        hotkey_layout.addWidget(self.right_hotkey)
        layout.addLayout(hotkey_layout)
        self.right_hotkey.setReadOnly(True)  # 只读模式，外观不变

        """CPS输入"""
        # 左键CPS设置
        left_cps_layout = QHBoxLayout()
        left_cps_layout.addWidget(QLabel("左键CPS:"))
        self.left_cps_input = QSpinBox()
        self.left_cps_input.setRange(1, 1000)
        self.left_cps_input.setValue(self.config.get("left_cps", 10))
        self.left_cps_input.valueChanged.connect(self.save_config)
        left_cps_layout.addWidget(self.left_cps_input)
        layout.addLayout(left_cps_layout)
        
        # 右键CPS设置
        right_cps_layout = QHBoxLayout()
        right_cps_layout.addWidget(QLabel("右键CPS:"))
        self.right_cps_input = QSpinBox()
        self.right_cps_input.setRange(1, 1000)
        self.right_cps_input.setValue(self.config.get("right_cps", 10))
        self.right_cps_input.valueChanged.connect(self.save_config)
        right_cps_layout.addWidget(self.right_cps_input)
        layout.addLayout(right_cps_layout)
        """开关"""
        self.left_toggle = QCheckBox("启用左键连点")
        self.right_toggle = QCheckBox("启用右键连点")
        layout.addWidget(self.left_toggle)
        layout.addWidget(self.right_toggle)
        self.left_toggle.setChecked(self.config.get("left_toggle", False))
        self.right_toggle.setChecked(self.config.get("right_toggle", False))
        self.left_toggle.stateChanged.connect(self.save_config)
        self.right_toggle.stateChanged.connect(self.save_config)
        
        """悬浮窗显示选项"""
        self.floating_window_toggle = QCheckBox("显示悬浮窗")
        self.floating_window_toggle.setChecked(self.config.get("show_floating_window", True))
        self.floating_window_toggle.stateChanged.connect(self.toggle_floating_window)
        layout.addWidget(self.floating_window_toggle)
        
        """悬浮窗位置设置"""
        position_layout = QHBoxLayout()
        position_layout.addWidget(QLabel("X坐标:"))
        self.floating_window_x = QSpinBox()
        self.floating_window_x.setRange(0, 9999)
        self.floating_window_x.setValue(self.config.get("floating_window_position", {}).get("x", 0))
        self.floating_window_x.valueChanged.connect(self.update_floating_window_position)
        position_layout.addWidget(self.floating_window_x)
        
        position_layout.addWidget(QLabel("Y坐标:"))
        self.floating_window_y = QSpinBox() 
        self.floating_window_y.setRange(0, 9999)
        self.floating_window_y.setValue(self.config.get("floating_window_position", {}).get("y", 0))
        self.floating_window_y.valueChanged.connect(self.update_floating_window_position)
        position_layout.addWidget(self.floating_window_y)
        
        layout.addLayout(position_layout)
        
        """状态显示"""
        self.status_label = QLabel("状态: 等待中")
        layout.addWidget(self.status_label)
        """其他"""
        self.setLayout(layout)
        self.setWindowTitle("AutoClicker")
        self.resize(300, 200)
        self.setFocusPolicy(Qt.StrongFocus)
        """信号连接"""
        self.update_signal.connect(self.update_status)
        
        # 实时保存设置（参数变化时自动保存）
        self.left_hotkey.textChanged.connect(self.save_config)
        self.right_hotkey.textChanged.connect(self.save_config)
        
    def update_status(self, button, pressed):
        status = "点击中" if pressed else "停止"
        self.status_label.setText(f"{button}状态: {status}")
    
    def toggle_floating_window(self, state):
        """切换悬浮窗显示状态"""
        if state:
            self.floating_window.show()
        else:
            self.floating_window.hide()
        self.save_config()
    
    def update_floating_window_position(self):
        """更新悬浮窗位置"""
        if hasattr(self, 'floating_window'):
            x = self.floating_window_x.value()
            y = self.floating_window_y.value()
            self.floating_window.move(x, y)
            self.save_config()

    def left_click(self):
        interval = util.cps_to_interval(self.get_left_cps()) * 1000.0
        while self.left_active and self.left_toggle.isChecked():
            click_dll.left_click_with_timing(interval)
            
    def right_click(self):
        interval = util.cps_to_interval(self.get_right_cps()) * 1000.0
        while self.right_active and self.right_toggle.isChecked():
            click_dll.right_click_with_timing(interval)

    def on_click(self, x, y, button, pressed, injected):
        if injected:
            return
        
        if button == mouse.Button.left and self.left_toggle.isChecked():
            self.left_active = pressed
            self.update_status("左键", pressed)
            if pressed:
                threading.Thread(target=self.left_click, daemon=True).start()
        elif button == mouse.Button.right and self.right_toggle.isChecked():
            self.right_active = pressed
            self.update_status("右键", pressed)
            if pressed:
                threading.Thread(target=self.right_click, daemon=True).start()

    def start_key_capture(self, side):
        self.capturing_side = side
        self.temp_listener = keyboard.Listener(on_press=self.on_capture_key)
        self.temp_listener.start()

    def stop_key_capture(self):
        if hasattr(self, "temp_listener"):
            self.temp_listener.stop()

    def on_capture_key(self, key):
        # 复用之前的按键解析逻辑
        try:
            key_str: str = key.char.upper()
            key_str = key_str.lower()
        except AttributeError:
            vk_code = key.value.vk
            key_str = defines.VK_MAP.get(
                vk_code, key.name.lower() if hasattr(key, "name") else str(key)
            )

        # 更新对应输入框
        if self.capturing_side == "left":
            self.left_hotkey.setText(key_str.upper())
        else:
            self.right_hotkey.setText(key_str.upper())

    def on_key_press(self, key):
        try:
            # 处理字符按键（如字母/数字）
            key_str = key.char.upper()
            key_str = key_str.lower()
        except AttributeError:
            # 获取按键的虚拟键码
            vk_code = key.value.vk
            key_str = defines.VK_MAP.get(
                vk_code, str(vk_code)
            )

        if key_str == self.left_hotkey.text().lower():
            self.left_toggle.setChecked(not self.left_toggle.isChecked())
        if key_str == self.right_hotkey.text().lower():
            self.right_toggle.setChecked(not self.right_toggle.isChecked())
        if self.focusWidget() in [self.left_hotkey, self.right_hotkey]:
            self.focusWidget().clearFocus()

    def save_config(self):
        config = {
            "left_hotkey": self.left_hotkey.text(),
            "right_hotkey": self.right_hotkey.text(),
            "left_cps": self.left_cps_input.value(),
            "right_cps": self.right_cps_input.value(),
            "left_toggle": self.left_toggle.isChecked(),
            "right_toggle": self.right_toggle.isChecked(),
            "show_floating_window": self.floating_window_toggle.isChecked(),
        }
        
        if hasattr(self, 'floating_window'):
            config["floating_window_position"] = {
                "x": self.floating_window.x(),
                "y": self.floating_window.y()
            }
                
        with open("config.json", "w+", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=4)
            
    def load_config(self):
        try:
            with open("config.json", "r") as f:
                return json.load(f)
        except:
            return {}

    def start_listener(self):
        def keyboard_listener_thread():
            with keyboard.Listener(on_press=self.on_key_press) as listener:
                listener.join()

        def mouse_listener_thread():
            with mouse.Listener(on_click=self.on_click) as listener:
                listener.join()

        threading.Thread(target=keyboard_listener_thread, daemon=True).start()
        threading.Thread(target=mouse_listener_thread, daemon=True).start()
