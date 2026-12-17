# -*- coding: utf-8 -*-
"""系统托盘图标与菜单。"""
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from .creatures import CREATURE_MAP, stage_emoji
from .theme import build_qss, resolve_dark
from .utils import make_tray_icon


class Tray(QSystemTrayIcon):
    def __init__(self, storage, widget, panel, app, pets=None, parent=None):
        cid = storage.player.get("selected", "pikachu")
        creature = CREATURE_MAP.get(cid, CREATURE_MAP["pikachu"])
        stage = storage.data["creatures"][cid].get("stage", 1)
        super().__init__(make_tray_icon(stage_emoji(creature, stage)), parent)
        self.storage = storage
        self.widget = widget
        self.panel = panel
        self.app = app
        self.pets = pets
        self.setToolTip("神奇宝贝桌面时钟\n左键/双击：显示面板")

        menu = QMenu()
        menu.setStyleSheet(build_qss(
            resolve_dark(storage.settings.get("theme", "system"))))
        menu.addAction("显示 / 隐藏面板", self.toggle_panel)
        menu.addAction("显示挂件", self.show_widget)
        menu.addAction("切换时钟 / 宠物模式", self.toggle_mode)
        menu.addAction("显示所有精灵", self.show_pets)
        menu.addSeparator()
        menu.addAction("退出", self.app.quit)
        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)
        self.show()

    def _on_activated(self, reason):
        if reason in (QSystemTrayIcon.DoubleClick, QSystemTrayIcon.Trigger):
            self.toggle_panel()

    def toggle_panel(self):
        if self.panel.isVisible():
            self.panel.hide()
        else:
            self.panel.show()
            self.panel.raise_()
            self.panel.activateWindow()

    def show_widget(self):
        self.widget.show()
        self.widget.raise_()

    def toggle_mode(self):
        if self.pets is not None:
            self.pets.toggle_mode()
        if hasattr(self.panel, "_update_mode_button"):
            self.panel._update_mode_button()

    def show_pets(self):
        if self.pets is None:
            return
        s = self.storage.settings
        s["pet_mode"] = "desk"
        s["pet_hide_widget"] = False
        for pet in self.pets.pets.values():
            pet.setState("idle")
            pet.show()
        self.pets.sync()
        self.panel._update_mode_button()
