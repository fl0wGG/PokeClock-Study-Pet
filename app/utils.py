# -*- coding: utf-8 -*-
"""通用工具：路径、托盘图标、开机自启。"""
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont

APP_NAME = "PokeClockWidget"


def app_data_dir():
    """源码运行放到项目 data/；打包后放到 %APPDATA%/PokeClockWidget/。"""
    if getattr(sys, "frozen", False):
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
        path = os.path.join(base, APP_NAME)
    else:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    os.makedirs(path, exist_ok=True)
    return path


def save_path():
    return os.path.join(app_data_dir(), "save.json")


def resource_path(relative):
    """打包后用 sys._MEIPASS 定位内置素材，源码运行用项目目录。"""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        return os.path.join(base, relative)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), relative)


def sprite_path(pid):
    return resource_path(os.path.join("assets", "sprites", "%d.gif" % pid))


def set_autostart(enabled, exe_path=None):
    """写/删 HKCU Run 项，返回是否成功。"""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_WRITE,
        )
        if enabled:
            if exe_path:
                target = '"%s"' % exe_path
            elif getattr(sys, "frozen", False):
                target = '"%s"' % sys.executable
            else:
                main_py = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
                target = '"%s" "%s"' % (sys.executable, main_py)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, target)
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception:
        return False


def make_tray_icon(emoji="⚡"):
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#FFD54F"))
    p.drawRoundedRect(3, 3, 58, 58, 16, 16)
    font = QFont("Segoe UI Emoji", 34)
    p.setFont(font)
    p.drawText(pix.rect(), Qt.AlignCenter, emoji)
    p.end()
    return QIcon(pix)
