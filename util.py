import time
import ctypes
import re



MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010

def sleep(interval):
    target_time = time.perf_counter() + interval
    while time.perf_counter() <= target_time:
        pass

def click(button):
    if button == "left":
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    elif button == "right":
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
    
def cps_to_interval(cps):
    return 1.0 / cps

def text_to_key(text):
    keys = re.split('[+]', text)
    return keys if keys else [text]

if __name__ == '__main__':
    print(text_to_key("Ctrl+A"))
    print(text_to_key("Shift+Z"))
    print(text_to_key("Alt+X"))
    print(text_to_key("Win+V"))
    print(text_to_key("a"))
    print(text_to_key("z"))
    print(text_to_key("x"))
    print(text_to_key("v"))
    print(text_to_key("c"))