# -*- coding: utf-8 -*-
"""神奇宝贝主题桌面时钟挂件 - 程序入口。

运行：python main.py
打包：pyinstaller build.spec --clean --noconfirm
"""
import sys

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication

from app.panel import MainPanel
from app.storage import Storage
from app.tray import Tray
from app.widget import FloatingWidget


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PokeClockWidget")
    app.setQuitOnLastWindowClosed(False)

    storage = Storage()
    widget = FloatingWidget(storage)
    panel = MainPanel(storage, widget)
    tray = Tray(storage, widget, panel, app)

    def open_panel():
        panel.show()
        panel.raise_()
        panel.activateWindow()

    def quick(action):
        if action == "focus":
            open_panel()
            panel.tabs.setCurrentIndex(1)
            if not panel.focus_running:
                panel._focus_start()
        elif action == "tasks":
            open_panel()
            panel.tabs.setCurrentIndex(2)

    widget.sigOpenPanel.connect(open_panel)
    widget.sigQuick.connect(quick)
    widget.sigRequestQuit.connect(app.quit)

    widget.show()
    QTimer.singleShot(900, lambda: widget.say(
        "嗨！点我互动，点面板管理专注和打卡吧～", 6))

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
