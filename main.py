# -*- coding: utf-8 -*-
"""神奇宝贝主题桌面时钟挂件 - 程序入口。

运行：python main.py
打包：pyinstaller build.spec --clean --noconfirm
"""
import sys

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication

from app.creatures import CREATURE_MAP
from app.panel import MainPanel
from app.pet import PetManager
from app.storage import Storage
from app.tray import Tray
from app.widget import FloatingWidget


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PokeClockWidget")
    app.setQuitOnLastWindowClosed(False)

    storage = Storage()
    widget = FloatingWidget(storage)
    pets = PetManager(storage, widget)
    panel = MainPanel(storage, widget, pets)
    tray = Tray(storage, widget, panel, app, pets)

    def open_panel():
        panel.show()
        panel.raise_()
        panel.activateWindow()

    def quick(action):
        if action == "toggle_pet_mode":
            pets.toggle_mode()
            panel._update_mode_button()
        elif action == "focus":
            open_panel()
            panel.tabs.setCurrentIndex(1)
            if not panel.focus_running:
                panel._focus_start()
        elif action == "tasks":
            open_panel()
            panel.tabs.setCurrentIndex(2)

    def pet_quick(action):
        if action.startswith("feed:") or action.startswith("play"):
            open_panel()
            panel.tabs.setCurrentIndex(4)
            if action.startswith("feed:"):
                panel._do_feed()
            else:
                panel._do_play()

    def pet_partner(cid):
        panel.storage.player["selected"] = cid
        panel.save()
        panel.refresh_all()
        widget.say("你好呀，我是" + CREATURE_MAP[cid]["name"] + "！", 4)

    def save_on_exit():
        s = storage.settings
        s["pet_positions"] = {
            cid: [int(pet.pos_float.x()), int(pet.pos_float.y())]
            for cid, pet in pets.pets.items()
        }
        storage.save()

    app.aboutToQuit.connect(save_on_exit)

    pets.sigOpenPanel.connect(open_panel)
    pets.sigQuick.connect(pet_quick)
    pets.sigPetPartner.connect(pet_partner)
    pets.sigQuick.connect(lambda a: quick(a) if a in ("focus", "tasks") else None)
    widget.sigOpenPanel.connect(open_panel)
    widget.sigQuick.connect(quick)
    widget.sigRequestQuit.connect(app.quit)

    widget.show()
    QTimer.singleShot(900, lambda: widget.say(
        "嗨！点我互动，点面板管理专注和打卡吧～", 6))

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
