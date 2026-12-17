# -*- coding: utf-8 -*-
"""完整功能面板：时钟设置、专注、任务、图鉴、养成、统计、工具。"""
import datetime
import os

from PySide6.QtCore import Qt, QTimer, QRectF, QSize
from PySide6.QtGui import QColor, QFont, QPainter, QBrush, QPen, QMovie
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QTabWidget, QLabel,
    QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QSlider, QCheckBox,
    QLineEdit, QListWidget, QProgressBar, QTimeEdit,
    QDateTimeEdit, QAbstractItemView,
)

from . import game
from .creatures import (
    CREATURES, CREATURE_MAP, lines_for, sprite_id, stage_emoji, stage_name,
)
from .game import encouragement
from .storage import today_str
from .utils import set_autostart, sprite_path
from .theme import (
    IosColorDialog, animate_progress, apply_button_feedback, bind_button_feedback,
    build_qss, fade_widget, palette, resolve_dark, set_page_margins,
)


class BarChart(QWidget):
    """近 7 天专注分钟数柱状图（自绘，无第三方依赖）。"""

    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.values = data
        self.setMinimumHeight(150)

    def paintEvent(self, event):
        t = palette(bool(self.property("ios_dark")))
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QBrush(QColor(t["SURFACE"])))
        p.setPen(QPen(QColor(t["SEP"]), 1))
        p.drawRoundedRect(QRectF(2, 2, w - 4, h - 4), 16, 16)
        if not self.values:
            p.end()
            return
        max_v = max(1, max(v for _, v in self.values))
        n = len(self.values)
        slot = (w - 30) / max(n, 1)
        bw = min(34, slot * 0.55)
        base = h - 28
        for i, (label, value) in enumerate(self.values):
            x = 15 + i * slot + (slot - bw) / 2
            bar_h = (base - 16) * value / max_v
            p.setBrush(QBrush(QColor(t["TINT"])))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(x, base - bar_h, bw, bar_h), 6, 6)
            p.setPen(QColor(t["LABEL2"]))
            f = QFont("Microsoft YaHei", 9)
            p.setFont(f)
            p.drawText(QRectF(x - 8, base + 4, bw + 16, 18), Qt.AlignCenter, label)
        p.end()


class MainPanel(QWidget):
    def __init__(self, storage, widget, pet_manager=None, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.widget = widget
        self.pet_manager = pet_manager
        self.setObjectName("panel")
        self.setWindowTitle("神奇宝贝桌面时钟 · 控制台")
        self.dark = resolve_dark(self.storage.settings.get("theme", "system"))
        self.setStyleSheet(build_qss(self.dark))
        self.resize(900, 640)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 12)
        root.setSpacing(10)
        self.tabs = QTabWidget()
        self.tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self.tabs)

        self.status = QLabel("准备就绪 ｜ " + encouragement())
        self.status.setObjectName("status")
        root.addWidget(self.status)

        self._build_clock_page()
        self._build_focus_page()
        self._build_tasks_page()
        self._build_dex_page()
        self._build_raise_page()
        self._build_stats_page()
        self._build_tools_page()

        self.check_timer = QTimer(self)
        self.check_timer.setInterval(20000)
        self.check_timer.timeout.connect(self._check_alarm_and_countdown)
        self.check_timer.start()

        self.refresh_all()
        set_page_margins(self.tabs)
        apply_button_feedback(self)
        self._apply_theme()
        QTimer.singleShot(0, self._on_tab_changed)

    # ---------- 主题与动效 ----------
    def _apply_theme(self):
        self.setProperty("ios_dark", self.dark)
        self.setStyleSheet(build_qss(self.dark))
        if hasattr(self, "chart"):
            self.chart.setProperty("ios_dark", self.dark)
            self.chart.update()
        if hasattr(self, "cb_theme"):
            self.cb_theme.blockSignals(True)
            self.cb_theme.setCurrentText(
                {"system": "跟随系统", "light": "浅色", "dark": "深色"}.get(
                    self.storage.settings.get("theme", "system"), "跟随系统"))
            self.cb_theme.blockSignals(False)
        if hasattr(self, "btn_theme"):
            self.btn_theme.setText("☾ 深色" if not self.dark else "☀ 浅色")

    def _on_theme_setting(self, text):
        mapping = {"跟随系统": "system", "浅色": "light", "深色": "dark"}
        self.storage.settings["theme"] = mapping.get(text, "system")
        self.dark = resolve_dark(self.storage.settings["theme"])
        self.save()
        self._apply_theme()
        self.widget.apply_settings()
        fade_widget(self, 260, 0.96)
        QTimer.singleShot(120, lambda: fade_widget(self, 180, 1.0))
        self.notify("外观已切换：" + text)

    def _toggle_theme(self):
        self.storage.settings["theme"] = "light" if self.dark else "dark"
        self.dark = resolve_dark("light" if self.dark else "dark")
        self.save()
        self._apply_theme()
        self.widget.apply_settings()
        self.notify("已切换到" + ("深色" if self.dark else "浅色") + "模式")

    def _on_tab_changed(self, *_):
        current = self.tabs.currentWidget()
        if current is not None:
            effect = current.property("_ios_effect")
            if effect is None:
                from PySide6.QtWidgets import QGraphicsOpacityEffect
                effect = QGraphicsOpacityEffect(current)
                current.setProperty("_ios_effect", effect)
                current.setGraphicsEffect(effect)
            effect.setOpacity(0.55)
            fade_widget(current, 220, 1.0)

    # ---------- 通用 ----------
    def notify(self, text):
        self.status.setText(text)
        fade_widget(self.status, 240, 0.7)
        QTimer.singleShot(80, lambda: fade_widget(self.status, 220, 1.0))

    def save(self):
        self.storage.save()

    def _settings_changed(self):
        self.save()
        self.widget.apply_settings()

    def refresh_all(self):
        self.refresh_tasks()
        self.refresh_dex()
        self.refresh_raise()
        self.refresh_stats()
        self.refresh_todos()

    def _title(self, text):
        lab = QLabel(text)
        lab.setObjectName("title")
        return lab

    def _row(self, label, widget):
        w = QWidget()
        box = QHBoxLayout(w)
        box.setContentsMargins(0, 0, 0, 0)
        box.addWidget(QLabel(label))
        box.addWidget(widget)
        return w

    # ---------- 时钟 / 设置 ----------
    def _build_clock_page(self):
        page = QWidget()
        grid = QGridLayout(page)
        grid.setSpacing(12)
        s = self.storage.settings

        grid.addWidget(self._title("时钟与挂件设置"), 0, 0, 1, 2)

        self.cb_time = QComboBox()
        self.cb_time.addItems(["24 小时制", "12 小时制"])
        self.cb_time.setCurrentIndex(0 if s.get("use24h", True) else 1)
        self.cb_time.currentIndexChanged.connect(self._on_time_format)
        grid.addWidget(self._row("时间格式", self.cb_time), 1, 0)

        self.cb_font = QComboBox()
        self.cb_font.addItems(["Microsoft YaHei", "SimHei", "Segoe UI", "Arial", "KaiTi"])
        if s.get("font_family") in [self.cb_font.itemText(i) for i in range(self.cb_font.count())]:
            self.cb_font.setCurrentText(s["font_family"])
        self.cb_font.currentTextChanged.connect(self._on_font)
        grid.addWidget(self._row("字体", self.cb_font), 1, 1)

        self.sp_font_size = QSpinBox()
        self.sp_font_size.setRange(16, 56)
        self.sp_font_size.setValue(int(s.get("font_size", 30)))
        self.sp_font_size.valueChanged.connect(self._on_font_size)
        grid.addWidget(self._row("字号", self.sp_font_size), 2, 0)

        self.btn_color = QPushButton("选择颜色")
        self.btn_color.clicked.connect(self._on_color)
        grid.addWidget(self._row("时钟颜色", self.btn_color), 2, 1)

        self.sl_opacity = QSlider(Qt.Horizontal)
        self.sl_opacity.setRange(30, 100)
        self.sl_opacity.setValue(int(float(s.get("opacity", 0.88)) * 100))
        self.sl_opacity.valueChanged.connect(self._on_opacity)
        grid.addWidget(self._row("透明度 %", self.sl_opacity), 3, 0)

        self.sl_scale = QSlider(Qt.Horizontal)
        self.sl_scale.setRange(75, 180)
        self.sl_scale.setValue(int(float(s.get("scale", 1.0)) * 100))
        self.sl_scale.valueChanged.connect(self._on_scale)
        grid.addWidget(self._row("挂件大小 %", self.sl_scale), 3, 1)

        self.ck_top = QCheckBox("置顶显示")
        self.ck_top.setChecked(bool(s.get("always_on_top", True)))
        self.ck_top.stateChanged.connect(self._on_top)
        grid.addWidget(self.ck_top, 4, 0)

        self.ck_lock = QCheckBox("锁定位置")
        self.ck_lock.setChecked(bool(s.get("locked", False)))
        self.ck_lock.stateChanged.connect(self._on_lock)
        grid.addWidget(self.ck_lock, 4, 1)

        self.ck_auto = QCheckBox("开机自启")
        self.ck_auto.setChecked(bool(s.get("autostart", False)))
        self.ck_auto.stateChanged.connect(self._on_autostart)
        grid.addWidget(self.ck_auto, 5, 0)

        reset = QPushButton("挂件归位 (左上角)")
        reset.clicked.connect(self._on_reset_pos)
        grid.addWidget(reset, 5, 1)

        self.lbl_enc = QLabel("每日鼓励：" + encouragement())
        self.lbl_enc.setWordWrap(True)
        self.lbl_enc.setObjectName("hint")
        grid.addWidget(self.lbl_enc, 6, 0, 1, 2)

        tip = QLabel("提示：拖动挂件移动；右键可锁定/置顶/退出；点击精灵互动；底部按钮为专注、打卡、面板。")
        tip.setWordWrap(True)
        tip.setObjectName("hint")
        grid.addWidget(tip, 7, 0, 1, 2)

        self.cb_theme = QComboBox()
        self.cb_theme.blockSignals(True)
        self.cb_theme.addItems(["跟随系统", "浅色", "深色"])
        self.cb_theme.blockSignals(False)
        self.cb_theme.currentTextChanged.connect(self._on_theme_setting)
        grid.addWidget(self._row("外观主题", self.cb_theme), 8, 0)

        self.btn_theme = QPushButton("☾ 深色")
        self.btn_theme.setObjectName("secondary")
        self.btn_theme.clicked.connect(self._toggle_theme)
        grid.addWidget(self.btn_theme, 8, 1)

        # ---- v2 桌面宠物模式 ----
        line = QLabel("─" * 12 + "  桌面宠物模式  " + "─" * 12)
        line.setAlignment(Qt.AlignCenter)
        line.setObjectName("hint")
        grid.addWidget(line, 9, 0, 1, 2)

        self.btn_mode = QPushButton("")
        self.btn_mode.clicked.connect(self._toggle_pet_mode)
        grid.addWidget(self.btn_mode, 10, 0)

        self.cb_area = QComboBox()
        self.cb_area.addItems(["仅挂件区域", "挂件附近", "指定矩形区域", "整个桌面"])
        self.cb_area.setCurrentIndex(
            {"widget": 0, "near": 1, "rect": 2, "desktop": 3}.get(
                s.get("pet_area", "near"), 1))
        self.cb_area.currentIndexChanged.connect(self._on_pet_area)
        grid.addWidget(self._row("活动范围", self.cb_area), 10, 1)

        self.sp_pet_size = QSpinBox()
        self.sp_pet_size.setRange(48, 160)
        self.sp_pet_size.setValue(int(s.get("pet_size", 96)))
        self.sp_pet_size.valueChanged.connect(self._on_pet_size)
        grid.addWidget(self._row("精灵大小", self.sp_pet_size), 11, 0)

        self.sl_pet_opacity = QSlider(Qt.Horizontal)
        self.sl_pet_opacity.setRange(20, 100)
        self.sl_pet_opacity.setValue(int(s.get("pet_opacity", 95)))
        self.sl_pet_opacity.valueChanged.connect(self._on_pet_opacity)
        grid.addWidget(self._row("精灵透明度 %", self.sl_pet_opacity), 11, 1)

        self.sp_pet_max = QSpinBox()
        self.sp_pet_max.setRange(1, 8)
        self.sp_pet_max.setValue(int(s.get("pet_max", 3)))
        self.sp_pet_max.valueChanged.connect(self._on_pet_max)
        grid.addWidget(self._row("精灵数量上限", self.sp_pet_max), 12, 0)

        self.cb_rect = QPushButton("设置矩形区域")
        self.cb_rect.setObjectName("secondary")
        self.cb_rect.clicked.connect(self._on_pet_rect)
        grid.addWidget(self._row("自定义区域", self.cb_rect), 12, 1)

        self.ck_pet_top = QCheckBox("精灵置顶")
        self.ck_pet_top.setChecked(bool(s.get("pet_top", True)))
        self.ck_pet_top.stateChanged.connect(self._on_pet_top)
        grid.addWidget(self.ck_pet_top, 13, 0)

        self.ck_pet_pause = QCheckBox("暂停活动")
        self.ck_pet_pause.setChecked(bool(s.get("pet_paused", False)))
        self.ck_pet_pause.stateChanged.connect(self._on_pet_paused)
        grid.addWidget(self.ck_pet_pause, 13, 1)

        self.ck_pet_return = QCheckBox("自动回位")
        self.ck_pet_return.setChecked(bool(s.get("pet_auto_return", True)))
        self.ck_pet_return.stateChanged.connect(lambda v: self._set_setting("pet_auto_return", bool(v)))
        grid.addWidget(self.ck_pet_return, 14, 0)

        self.ck_pet_follow = QCheckBox("跟随鼠标")
        self.ck_pet_follow.setChecked(bool(s.get("pet_follow_mouse", False)))
        self.ck_pet_follow.stateChanged.connect(self._on_pet_follow)
        grid.addWidget(self.ck_pet_follow, 14, 1)

        self.ck_pet_avoid = QCheckBox("避开活动窗口")
        self.ck_pet_avoid.setChecked(bool(s.get("pet_avoid_windows", True)))
        self.ck_pet_avoid.stateChanged.connect(lambda v: self._set_setting("pet_avoid_windows", bool(v)))
        grid.addWidget(self.ck_pet_avoid, 15, 0)

        self.ck_hide_widget = QCheckBox("宠物模式隐藏时钟")
        self.ck_hide_widget.setChecked(bool(s.get("pet_hide_widget", False)))
        self.ck_hide_widget.stateChanged.connect(self._on_hide_widget)
        grid.addWidget(self.ck_hide_widget, 15, 1)

        tip2 = QLabel("精灵默认鼠标穿透，不影响其他软件；只有鼠标移到精灵身上才会接收点击。"
                      "右键精灵可打开快捷菜单。")
        tip2.setObjectName("hint")
        tip2.setWordWrap(True)
        grid.addWidget(tip2, 16, 0, 1, 2)
        grid.setRowStretch(17, 1)
        self._update_mode_button()
        self.tabs.addTab(page, "时钟")

    def _on_time_format(self, idx):
        self.storage.settings["use24h"] = idx == 0
        self._settings_changed()

    def _on_font(self, text):
        self.storage.settings["font_family"] = text
        self._settings_changed()

    def _on_font_size(self, val):
        self.storage.settings["font_size"] = val
        self._settings_changed()

    def _on_color(self):
        color = IosColorDialog.getColor(
            QColor(self.storage.settings["clock_color"]), self, self.dark)
        if color.isValid():
            self.storage.settings["clock_color"] = color.name()
            self._settings_changed()

    def _on_opacity(self, val):
        self.storage.settings["opacity"] = val / 100.0
        self._settings_changed()

    def _on_scale(self, val):
        self.storage.settings["scale"] = val / 100.0
        self._settings_changed()

    def _on_top(self, state):
        self.storage.settings["always_on_top"] = bool(state)
        self._settings_changed()
        self.widget.refresh_flags()

    def _on_lock(self, state):
        self.storage.settings["locked"] = bool(state)
        self._settings_changed()

    def _on_autostart(self, state):
        ok = set_autostart(bool(state))
        self.storage.settings["autostart"] = bool(state) if ok else False
        self._settings_changed()
        self.notify("开机自启已" + ("开启" if ok and state else "关闭") if ok else "设置自启失败，请手动运行")

    def _on_reset_pos(self):
        self.storage.settings["widget_pos"] = [80, 80]
        self.widget.move(80, 80)
        self._settings_changed()

    # ---------- 桌面宠物设置 ----------
    def _update_mode_button(self):
        if hasattr(self, "btn_mode"):
            desk = self.storage.settings.get("pet_mode") == "desk"
            self.btn_mode.setText("🐾 桌面宠物模式" if desk else "🕐 时钟挂件模式")
            self.btn_mode.setObjectName("secondary" if desk else "")
            self.btn_mode.setStyle(self.btn_mode.style())

    def _toggle_pet_mode(self):
        if self.pet_manager is None:
            return
        self.pet_manager.toggle_mode()
        self._update_mode_button()
        self.notify("已切换到" + ("桌面宠物模式" if self.storage.settings.get("pet_mode") == "desk"
                                 else "时钟挂件模式"))

    def _pet_apply(self):
        if self.pet_manager is not None:
            self.pet_manager.apply_settings()
        self.save()

    def _on_pet_area(self, idx):
        self.storage.settings["pet_area"] = ["widget", "near", "rect", "desktop"][idx]
        self._pet_apply()

    def _on_pet_size(self, val):
        self.storage.settings["pet_size"] = val
        self._pet_apply()

    def _on_pet_opacity(self, val):
        self.storage.settings["pet_opacity"] = val
        self._pet_apply()

    def _on_pet_max(self, val):
        self.storage.settings["pet_max"] = val
        if self.pet_manager is not None:
            self.pet_manager.sync()
        self.save()

    def _on_pet_top(self, state):
        self.storage.settings["pet_top"] = bool(state)
        self._pet_apply()

    def _on_pet_paused(self, state):
        if self.pet_manager is not None:
            self.pet_manager.set_paused(bool(state))
        else:
            self.storage.settings["pet_paused"] = bool(state)
            self.save()

    def _on_pet_follow(self, state):
        if self.pet_manager is not None:
            self.pet_manager.set_follow(bool(state))
        else:
            self.storage.settings["pet_follow_mouse"] = bool(state)
            self.save()

    def _on_hide_widget(self, state):
        self.storage.settings["pet_hide_widget"] = bool(state)
        if self.pet_manager is not None:
            self.pet_manager.sync()
        self.save()

    def _on_pet_rect(self):
        from PySide6.QtWidgets import QInputDialog
        r = self.storage.settings.get("pet_rect", [80, 120, 900, 620])
        text, ok = QInputDialog.getText(
            self, "指定矩形区域", "输入 left, top, width, height：",
            text="%d, %d, %d, %d" % tuple(r))
        if not ok:
            return
        try:
            vals = [int(x.strip()) for x in text.split(",")]
            if len(vals) != 4 or vals[2] < 200 or vals[3] < 200:
                raise ValueError
            self.storage.settings["pet_rect"] = vals
            self.save()
            self.notify("活动区域已设为：" + str(vals))
        except Exception:
            self.notify("格式不对，请用：left, top, width, height（宽高至少 200）")

    # ---------- 专注 ----------
    def _build_focus_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("专注训练"))

        row = QHBoxLayout()
        self.cb_focus_mode = QComboBox()
        self.cb_focus_mode.addItems(["番茄钟", "倒计时", "正计时"])
        row.addWidget(QLabel("模式"))
        row.addWidget(self.cb_focus_mode)
        row.addWidget(QLabel("工作(分)"))
        self.sp_work = QSpinBox()
        self.sp_work.setRange(1, 180)
        self.sp_work.setValue(int(self.storage.settings.get("work_minutes", 25)))
        self.sp_work.valueChanged.connect(lambda v: self._set_setting("work_minutes", v))
        row.addWidget(self.sp_work)
        row.addWidget(QLabel("休息(分)"))
        self.sp_break = QSpinBox()
        self.sp_break.setRange(1, 60)
        self.sp_break.setValue(int(self.storage.settings.get("break_minutes", 5)))
        self.sp_break.valueChanged.connect(lambda v: self._set_setting("break_minutes", v))
        row.addWidget(self.sp_break)
        v.addLayout(row)

        self.lbl_focus = QLabel("25:00")
        self.lbl_focus.setAlignment(Qt.AlignCenter)
        self.lbl_focus.setObjectName("bigTime")
        v.addWidget(self.lbl_focus)

        self.bar_focus = QProgressBar()
        self.bar_focus.setRange(0, 100)
        v.addWidget(self.bar_focus)

        btns = QHBoxLayout()
        self.btn_start = QPushButton("开始")
        self.btn_start.clicked.connect(self._focus_start)
        self.btn_pause = QPushButton("暂停")
        self.btn_pause.clicked.connect(self._focus_pause)
        self.btn_reset = QPushButton("重置")
        self.btn_reset.clicked.connect(self._focus_reset)
        btns.addWidget(self.btn_start)
        btns.addWidget(self.btn_pause)
        btns.addWidget(self.btn_reset)
        v.addLayout(btns)

        self.lbl_focus_info = QLabel("完成后获得经验、金币和道具，集满条件还能进化。")
        self.lbl_focus_info.setObjectName("hint")
        v.addWidget(self.lbl_focus_info)

        self.focus_timer = QTimer(self)
        self.focus_timer.setInterval(1000)
        self.focus_timer.timeout.connect(self._focus_tick)
        self.focus_phase = "work"
        self.focus_total = 25 * 60
        self.focus_left = 25 * 60
        self.focus_running = False
        self.focus_elapsed = 0
        self.tabs.addTab(page, "专注")

    def _set_setting(self, key, value):
        self.storage.settings[key] = value
        self.save()

    def _fmt_time(self, seconds):
        seconds = max(0, int(seconds))
        return "%02d:%02d" % (seconds // 60, seconds % 60)

    def _focus_start(self):
        mode = self.cb_focus_mode.currentText()
        self.focus_running = True
        self.widget.set_state("study")
        if self.pet_manager is not None:
            self.pet_manager.set_state("study")
        if mode == "正计时":
            self.focus_total = 0
            self.focus_left = 0
            self.focus_elapsed = 0
        elif not self.focus_left or self.focus_left <= 0:
            minutes = int(self.sp_work.value()) if self.focus_phase == "work" else int(self.sp_break.value())
            self.focus_total = minutes * 60
            self.focus_left = self.focus_total
        self.focus_timer.start()
        self.btn_start.setEnabled(False)
        self.notify("专注开始，我陪你一起！")

    def _focus_pause(self):
        self.focus_running = False
        self.focus_timer.stop()
        self.btn_start.setEnabled(True)
        self.widget.set_state("rest")
        if self.pet_manager is not None:
            self.pet_manager.set_state("rest")
        self.notify("已暂停，休息一下吧。")

    def _focus_reset(self):
        self.focus_running = False
        self.focus_timer.stop()
        self.btn_start.setEnabled(True)
        self.focus_phase = "work"
        self.focus_total = int(self.sp_work.value()) * 60
        self.focus_left = self.focus_total
        self.focus_elapsed = 0
        self.lbl_focus.setText(self._fmt_time(self.focus_left))
        self.bar_focus.setValue(0)
        self.widget.set_state("idle")
        if self.pet_manager is not None:
            self.pet_manager.set_state("idle")

    def _focus_tick(self):
        mode = self.cb_focus_mode.currentText()
        if mode == "正计时":
            self.focus_elapsed += 1
            self.lbl_focus.setText(self._fmt_time(self.focus_elapsed))
            return
        self.focus_left -= 1
        self.lbl_focus.setText(self._fmt_time(self.focus_left))
        if self.focus_total:
            animate_progress(self.bar_focus,
                             int((self.focus_total - self.focus_left) / self.focus_total * 100), 320)
        if self.focus_left <= 0:
            self._focus_complete()

    def _focus_complete(self):
        self.focus_timer.stop()
        self.focus_running = False
        self.btn_start.setEnabled(True)
        mode = self.cb_focus_mode.currentText()
        if self.focus_phase == "work":
            minutes = int(self.sp_work.value())
            exp, coins = game.complete_focus(self.storage.data, minutes, mode)
            cid = self.storage.player["selected"]
            creature = CREATURE_MAP[cid]
            self.widget.say("专注完成！+%d EXP，+%d 金币！" % (exp, coins), 6)
            if self.pet_manager is not None:
                self.pet_manager.celebrate()
            self.notify("专注完成！+%d 经验，+%d 金币" % (exp, coins))
            evolved = game.check_evolution(self.storage.data, cid)
            if evolved:
                self.widget.say(creature["name"] + " 进化成 " + stage_name(creature, evolved) + "！", 8)
                self.notify("恭喜！%s 进化到阶段 %d" % (creature["name"], evolved))
            self.save()
            self.refresh_all()
            self.focus_phase = "break"
            self.focus_total = int(self.sp_break.value()) * 60
        else:
            self.focus_phase = "work"
            self.focus_total = int(self.sp_work.value()) * 60
            self.notify("休息结束，准备下一轮专注吧！")
            self.widget.set_state("idle")
            if self.pet_manager is not None:
                self.pet_manager.set_state("idle")
        self.focus_left = self.focus_total
        self.lbl_focus.setText(self._fmt_time(self.focus_left))
        self.bar_focus.setValue(0)

    # ---------- 任务打卡 ----------
    def _build_tasks_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("任务打卡"))
        h = QHBoxLayout()
        self.ed_task_name = QLineEdit()
        self.ed_task_name.setPlaceholderText("新任务名称，例如：背单词")
        h.addWidget(self.ed_task_name)
        add = QPushButton("添加")
        add.clicked.connect(self._add_task)
        h.addWidget(add)
        v.addLayout(h)

        self.list_tasks = QListWidget()
        self.list_tasks.setSelectionMode(QAbstractItemView.SingleSelection)
        v.addWidget(self.list_tasks)

        h2 = QHBoxLayout()
        done = QPushButton("完成打卡 (+20 EXP / +15 金币)")
        done.clicked.connect(self._done_task)
        remove = QPushButton("删除任务")
        remove.clicked.connect(self._remove_task)
        h2.addWidget(done)
        h2.addWidget(remove)
        v.addLayout(h2)
        self.tabs.addTab(page, "任务")

    def refresh_tasks(self):
        self.list_tasks.clear()
        today = today_str()
        for t in self.storage.data["tasks"]:
            mark = "✅ 今日已完成" if t.get("last_done") == today else "⬜ 今日未完成"
            self.list_tasks.addItem("%s %s ｜ 连续 %d 天 ｜ 累计 %d 次" % (
                t.get("icon", "⭐"), t["name"], t.get("streak", 0), t.get("total", 0)) + "  " + mark)

    def _add_task(self):
        name = self.ed_task_name.text().strip()
        if not name:
            return
        self.storage.data["tasks"].append({
            "id": "custom_%d" % int(datetime.datetime.now().timestamp()),
            "name": name, "icon": "⭐", "streak": 0, "total": 0, "last_done": "",
        })
        self.ed_task_name.clear()
        self.save()
        self.refresh_tasks()
        self.notify("任务已添加：" + name)

    def _done_task(self):
        row = self.list_tasks.currentRow()
        if row < 0:
            self.notify("请先选择一个任务")
            return
        tid = self.storage.data["tasks"][row]["id"]
        result = game.complete_task(self.storage.data, tid)
        if result is None:
            self.notify("这个任务今天已经打过卡啦")
            return
        exp, coins, streak = result
        cid = self.storage.player["selected"]
        self.widget.say("打卡成功！连续 %d 天，+%d 经验！" % (streak, exp), 5)
        if self.pet_manager is not None:
            self.pet_manager.celebrate()
        game.check_evolution(self.storage.data, cid)
        self.save()
        self.refresh_all()
        self.notify("打卡成功！连续 %d 天，+%d 经验，+%d 金币" % (streak, exp, coins))

    def _remove_task(self):
        row = self.list_tasks.currentRow()
        if row >= 0 and row < len(self.storage.data["tasks"]):
            name = self.storage.data["tasks"][row]["name"]
            del self.storage.data["tasks"][row]
            self.save()
            self.refresh_tasks()
            self.notify("已删除任务：" + name)

    # ---------- 图鉴 ----------
    def _build_dex_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("精灵图鉴"))
        h = QHBoxLayout()
        self.ed_search = QLineEdit()
        self.ed_search.setPlaceholderText("搜索名称 / 属性")
        self.ed_search.textChanged.connect(self.refresh_dex)
        h.addWidget(self.ed_search)
        self.cb_filter = QComboBox()
        self.cb_filter.addItems(["全部", "已获得", "未获得"])
        self.cb_filter.currentIndexChanged.connect(self.refresh_dex)
        h.addWidget(self.cb_filter)
        v.addLayout(h)

        self.list_dex = QListWidget()
        v.addWidget(self.list_dex)

        h2 = QHBoxLayout()
        self.btn_partner = QPushButton("选择为伙伴")
        self.btn_partner.clicked.connect(self._select_creature)
        self.btn_preview = QPushButton("预览互动")
        self.btn_preview.setObjectName("secondary")
        self.btn_preview.clicked.connect(self._preview_creature)
        self.btn_desk = QPushButton("加入桌面")
        self.btn_desk.setObjectName("secondary")
        self.btn_desk.clicked.connect(self._toggle_desk_pet)
        h2.addWidget(self.btn_partner)
        h2.addWidget(self.btn_preview)
        h2.addWidget(self.btn_desk)
        v.addLayout(h2)
        self.lbl_dex_info = QLabel("")
        self.lbl_dex_info.setObjectName("hint")
        self.lbl_dex_info.setWordWrap(True)
        v.addWidget(self.lbl_dex_info)
        self.tabs.addTab(page, "图鉴")

    def refresh_dex(self):
        self.list_dex.clear()
        keyword = self.ed_search.text().strip().lower()
        flt = self.cb_filter.currentIndex()
        obtained_count = 0
        for c in CREATURES:
            st = self.storage.data["creatures"][c["id"]]
            got = bool(st.get("obtained"))
            if got:
                obtained_count += 1
            if flt == 1 and not got:
                continue
            if flt == 2 and got:
                continue
            if keyword and keyword not in (c["name"] + c["en"] + c["kind"]).lower():
                continue
            chain = " → ".join(c["emojis"])
            partner = "★伙伴 " if self.storage.player.get("selected") == c["id"] else ""
            mark = "★" if got else "☆"
            on_desk = "🖥" if c["id"] in self.storage.settings.get("pet_ids", []) else ""
            self.list_dex.addItem("%s%s%s %s (%s) ｜ Lv.%d ｜ 亲密 %d ｜ 阶段 %d ｜ %s" % (
                partner, mark, on_desk, c["name"], c["kind"],
                st["level"], st["affinity"], st["stage"], chain))
        self.lbl_dex_info.setText(
            "已获得 %d / %d ｜ 全部精灵均可直接选择，无金币门槛；未获得也可预览互动。\n"
            "★伙伴=当前伙伴  ★=已获得  ☆=未获得  🖥=已在桌面  ｜ 成就：%s" % (
                obtained_count, len(CREATURES),
                "、".join(self.storage.data["dex"]["achievements"]) or "暂无"))
        self._update_dex_buttons()

    def _selected_creature(self):
        row = self.list_dex.currentRow()
        if row < 0:
            return None
        keyword = self.ed_search.text().strip().lower()
        flt = self.cb_filter.currentIndex()
        items = []
        for c in CREATURES:
            st = self.storage.data["creatures"][c["id"]]
            got = bool(st.get("obtained"))
            if flt == 1 and not got:
                continue
            if flt == 2 and got:
                continue
            if keyword and keyword not in (c["name"] + c["en"] + c["kind"]).lower():
                continue
            items.append(c)
        return items[row] if row < len(items) else None

    def _update_dex_buttons(self):
        c = self._selected_creature()
        if not c:
            self.btn_partner.setText("选择为伙伴")
            self.btn_partner.setEnabled(False)
            self.btn_preview.setEnabled(False)
            self.btn_desk.setEnabled(False)
            self.btn_desk.setText("加入桌面")
            return
        self.btn_partner.setEnabled(True)
        self.btn_preview.setEnabled(True)
        self.btn_desk.setEnabled(True)
        self.btn_partner.setText(
            "已是伙伴" if self.storage.player.get("selected") == c["id"] else "选择为伙伴")
        self.btn_desk.setText(
            "移出桌面" if c["id"] in self.storage.settings.get("pet_ids", []) else "加入桌面")

    def _select_creature(self):
        c = self._selected_creature()
        if not c:
            self.notify("请先选择一只精灵")
            return
        already = self.storage.player.get("selected") == c["id"]
        self.storage.player["selected"] = c["id"]
        game.unlock(self.storage.data, c["id"])  # 选中即登记图鉴，不消耗金币
        game.check_achievements(self.storage.data)
        self.save()
        self.refresh_all()
        self.widget.apply_settings()
        self.widget.say("你好呀，我是" + c["name"] + "！", 4)
        if self.pet_manager is not None:
            self.pet_manager.sync()
        self.notify(("伙伴仍是：" if already else "伙伴已切换为：") + c["name"])

    def _preview_creature(self):
        """未获得精灵也可预览动画与台词、试听互动。"""
        c = self._selected_creature()
        if not c:
            return
        from PySide6.QtWidgets import QDialog, QDialogButtonBox
        from PySide6.QtCore import QSize
        dlg = QDialog(self)
        dlg.setWindowTitle("预览 · " + c["name"])
        dlg.setStyleSheet(build_qss(self.dark))
        lay = QVBoxLayout(dlg)
        lab = QLabel()
        lab.setAlignment(Qt.AlignCenter)
        lab.setFixedSize(160, 160)
        pid = sprite_id(c, self.storage.data["creatures"][c["id"]]["stage"])
        path = sprite_path(pid) if pid is not None else ""
        movie = None
        if path and os.path.exists(path):
            movie = QMovie(path)
            if movie.isValid():
                movie.setScaledSize(QSize(150, 150))
                lab.setMovie(movie)
                movie.start()
        if movie is None:
            lab.setText(stage_emoji(c, self.storage.data["creatures"][c["id"]]["stage"]))
            lab.setStyleSheet("font-size:96px;")
        lay.addWidget(lab, 0, Qt.AlignCenter)
        got = self.storage.data["creatures"][c["id"]].get("obtained")
        line = random.choice(lines_for(c, "click"))
        info = QLabel("%s (%s) ｜ %s ｜ Lv.%d ｜ 亲密度 %d\n「%s」\n%s" % (
            c["name"], c["en"], c["kind"],
            self.storage.data["creatures"][c["id"]]["level"],
            self.storage.data["creatures"][c["id"]]["affinity"],
            line,
            "已登记图鉴" if got else "未获得 · 但可直接选为伙伴并互动"))
        info.setWordWrap(True)
        info.setAlignment(Qt.AlignCenter)
        lay.addWidget(info)
        bb = QDialogButtonBox(QDialogButtonBox.Ok)
        bb.accepted.connect(dlg.accept)
        lay.addWidget(bb)
        dlg.resize(320, 300)
        dlg.exec()

    def _toggle_desk_pet(self):
        c = self._selected_creature()
        if not c or self.pet_manager is None:
            return
        ids = self.storage.settings.get("pet_ids", [])
        if c["id"] in ids:
            self.pet_manager.remove_pet(c["id"])
            self.notify("已把 " + c["name"] + " 从桌面移出")
        else:
            ok = self.pet_manager.add_pet(c["id"])
            if not ok:
                self.notify("桌面精灵已达数量上限，请先在时钟页调高上限")
            else:
                self.storage.settings["pet_mode"] = "desk"
                self.pet_manager.sync()
                self.widget.say(c["name"] + " 来桌面陪你啦！", 4)
                self.notify("已把 " + c["name"] + " 放到桌面")
        self.refresh_dex()
        self.refresh_stats()

    # ---------- 养成 ----------
    def _build_raise_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("精灵养成"))

        self.lbl_big = QLabel()
        self.lbl_big.setAlignment(Qt.AlignCenter)
        self.lbl_big.setStyleSheet("font-size:72px;")
        self.lbl_big.setFixedSize(150, 150)
        self.raise_movie = None
        v.addWidget(self.lbl_big, 0, Qt.AlignCenter)

        self.lbl_raise = QLabel("")
        self.lbl_raise.setAlignment(Qt.AlignCenter)
        v.addWidget(self.lbl_raise)

        self.bar_exp = QProgressBar()
        v.addWidget(self.bar_exp)

        h = QHBoxLayout()
        self.btn_feed = QPushButton("喂食 (10金币)")
        self.btn_feed.clicked.connect(self._do_feed)
        self.btn_play = QPushButton("玩耍")
        self.btn_play.clicked.connect(self._do_play)
        self.btn_clean = QPushButton("清洁")
        self.btn_clean.clicked.connect(self._do_clean)
        self.btn_evolve = QPushButton("检查进化")
        self.btn_evolve.clicked.connect(self._do_evolve)
        for b in (self.btn_feed, self.btn_play, self.btn_clean, self.btn_evolve):
            h.addWidget(b)
        v.addLayout(h)

        self.lbl_evolve_tip = QLabel("")
        self.lbl_evolve_tip.setObjectName("hint")
        self.lbl_evolve_tip.setWordWrap(True)
        v.addWidget(self.lbl_evolve_tip)
        v.addStretch(1)
        self.tabs.addTab(page, "养成")

    def refresh_raise(self):
        cid = self.storage.player["selected"]
        c = CREATURE_MAP[cid]
        st = self.storage.data["creatures"][cid]
        if self.raise_movie is not None:
            self.raise_movie.stop()
            self.raise_movie = None
        pid = sprite_id(c, st["stage"])
        path = sprite_path(pid) if pid is not None else ""
        movie = None
        if path and os.path.exists(path):
            movie = QMovie(path)
            if movie.isValid():
                movie.setScaledSize(QSize(140, 140))
                movie.start()
                self.raise_movie = movie
                self.lbl_big.setMovie(movie)
        if movie is None:
            self.lbl_big.setText(stage_emoji(c, st["stage"]))
        self.lbl_raise.setText("%s ｜ Lv.%d ｜ 亲密度 %d ｜ 清洁 %d ｜ 金币 %d" % (
            stage_name(c, st["stage"]), st["level"], st["affinity"], st["clean"],
            self.storage.player["coins"]))
        need = game.exp_needed(st["level"])
        self.bar_exp.setRange(0, need)
        animate_progress(self.bar_exp, st["exp"])
        self.bar_exp.setFormat("经验 %d / %d" % (st["exp"], need))
        next_stage = int(st["stage"]) + 1
        if next_stage <= len(c["emojis"]):
            idx = next_stage - 2
            self.lbl_evolve_tip.setText(
                "进化条件：等级 ≥ %d 且亲密度 ≥ %d（当前 Lv.%d / 亲密 %d）" % (
                    c["evolve_levels"][idx], c["evolve_affinity"][idx], st["level"], st["affinity"]))
        else:
            self.lbl_evolve_tip.setText("已经是最终形态啦！解锁了全部动作与皮肤。")

    def _raise_action(self, func, state):
        cid = self.storage.player["selected"]
        ok, levels = func(self.storage.data, cid)
        if not ok:
            self.notify("金币不足")
            return
        c = CREATURE_MAP[cid]
        self.widget.say(random_line(c, state), 4)
        if levels:
            self.widget.say("升级啦！Lv.%d" % self.storage.data["creatures"][cid]["level"], 5)
        game.check_evolution(self.storage.data, cid)
        self.save()
        self.refresh_all()
        self.notify("互动成功！亲密度 +")

    def _do_feed(self):
        self._raise_action(game.feed, "feed")

    def _do_play(self):
        self._raise_action(game.play, "play")

    def _do_clean(self):
        self._raise_action(game.clean, "clean")

    def _do_evolve(self):
        cid = self.storage.player["selected"]
        result = game.check_evolution(self.storage.data, cid)
        if result:
            c = CREATURE_MAP[cid]
            self.widget.say("进化！" + stage_name(c, result) + " 登场！", 8)
            self.notify("进化成功！阶段 %d" % result)
            self.save()
            self.refresh_all()
        else:
            self.notify("还没满足进化条件，继续加油！")

    # ---------- 统计 ----------
    def _build_stats_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("学习统计"))
        self.lbl_stats = QLabel("")
        self.lbl_stats.setWordWrap(True)
        v.addWidget(self.lbl_stats)
        self.chart = BarChart([], self)
        v.addWidget(self.chart)
        v.addStretch(1)
        self.tabs.addTab(page, "统计")

    def refresh_stats(self):
        focus = self.storage.data["focus"]
        tasks = self.storage.data["tasks"]
        total_task = sum(t.get("total", 0) for t in tasks)
        max_streak = max([t.get("streak", 0) for t in tasks] or [0])
        self.lbl_stats.setText(
            "专注次数：%d 次 ｜ 专注时长：%d 分钟 ｜ 任务完成：%d 次\n"
            "最长连续打卡：%d 天 ｜ 累计经验：%d ｜ 当前金币：%d ｜ 已获精灵：%d" % (
                focus["sessions"], focus["minutes"], total_task, max_streak,
                self.storage.player["total_exp"], self.storage.player["coins"],
                sum(1 for v in self.storage.data["creatures"].values() if v.get("obtained"))))
        self.chart.values = self._weekly_data()
        self.chart.update()

    def _weekly_data(self):
        counts = {}
        for item in self.storage.data["focus"]["history"]:
            counts[item["date"]] = counts.get(item["date"], 0) + item["minutes"]
        result = []
        today = datetime.date.today()
        for i in range(6, -1, -1):
            d = today - datetime.timedelta(days=i)
            result.append((d.strftime("%m/%d"), counts.get(d.isoformat(), 0)))
        return result

    # ---------- 工具 ----------
    def _build_tools_page(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.addWidget(self._title("实用工具"))

        alarm_box = QHBoxLayout()
        self.ck_alarm = QCheckBox("闹钟")
        tools = self.storage.data["tools"]
        self.ck_alarm.setChecked(bool(tools["alarm"]["enabled"]))
        self.time_alarm = QTimeEdit()
        self.time_alarm.setDisplayFormat("HH:mm")
        self.time_alarm.setTime(self._qtime(tools["alarm"]["time"]))
        self.ed_alarm_text = QLineEdit(tools["alarm"]["text"])
        save_alarm = QPushButton("保存闹钟")
        save_alarm.clicked.connect(self._save_alarm)
        alarm_box.addWidget(self.ck_alarm)
        alarm_box.addWidget(self.time_alarm)
        alarm_box.addWidget(self.ed_alarm_text)
        alarm_box.addWidget(save_alarm)
        v.addLayout(alarm_box)

        cd_box = QHBoxLayout()
        self.ed_cd_title = QLineEdit(tools["countdown"]["title"])
        self.ed_cd_title.setPlaceholderText("日程名称")
        self.dt_countdown = QDateTimeEdit()
        self.dt_countdown.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.dt_countdown.setCalendarPopup(True)
        self.dt_countdown.setDateTime(self._qdatetime(tools["countdown"]["target"]))
        save_cd = QPushButton("保存倒计时")
        save_cd.clicked.connect(self._save_countdown)
        cd_box.addWidget(self.ed_cd_title)
        cd_box.addWidget(self.dt_countdown)
        cd_box.addWidget(save_cd)
        v.addLayout(cd_box)
        self.lbl_countdown = QLabel("")
        v.addWidget(self.lbl_countdown)

        todo_box = QHBoxLayout()
        self.ed_todo = QLineEdit()
        self.ed_todo.setPlaceholderText("待办事项")
        add_todo = QPushButton("添加")
        add_todo.clicked.connect(self._add_todo)
        del_todo = QPushButton("删除")
        del_todo.clicked.connect(self._del_todo)
        todo_box.addWidget(self.ed_todo)
        todo_box.addWidget(add_todo)
        todo_box.addWidget(del_todo)
        v.addLayout(todo_box)
        self.list_todos = QListWidget()
        v.addWidget(self.list_todos)
        v.addStretch(1)
        self.tabs.addTab(page, "工具")

    def _qtime(self, text):
        from PySide6.QtCore import QTime
        try:
            h, m = [int(x) for x in text.split(":")]
            return QTime(h, m)
        except Exception:
            return QTime(7, 30)

    def _qdatetime(self, text):
        from PySide6.QtCore import QDateTime
        dt = QDateTime.fromString(text, "yyyy-MM-dd HH:mm")
        if not dt.isValid():
            dt = QDateTime.currentDateTime().addDays(1)
        return dt

    def _save_alarm(self):
        tools = self.storage.data["tools"]["alarm"]
        tools["enabled"] = self.ck_alarm.isChecked()
        tools["time"] = self.time_alarm.time().toString("HH:mm")
        tools["text"] = self.ed_alarm_text.text()
        self.save()
        self.notify("闹钟已保存")

    def _save_countdown(self):
        tools = self.storage.data["tools"]["countdown"]
        tools["title"] = self.ed_cd_title.text()
        tools["target"] = self.dt_countdown.dateTime().toString("yyyy-MM-dd HH:mm")
        self.save()
        self.notify("日程倒计时已保存")

    def _add_todo(self):
        text = self.ed_todo.text().strip()
        if not text:
            return
        self.storage.data["tools"]["todos"].append(text)
        self.ed_todo.clear()
        self.save()
        self.refresh_todos()

    def _del_todo(self):
        row = self.list_todos.currentRow()
        if row >= 0:
            del self.storage.data["tools"]["todos"][row]
            self.save()
            self.refresh_todos()

    def refresh_todos(self):
        self.list_todos.clear()
        for t in self.storage.data["tools"]["todos"]:
            self.list_todos.addItem(t)
        self._check_alarm_and_countdown()

    def _check_alarm_and_countdown(self):
        tools = self.storage.data["tools"]
        now = datetime.datetime.now()
        alarm = tools["alarm"]
        if alarm.get("enabled") and alarm.get("last_trigger_date") != today_str():
            if now.strftime("%H:%M") == alarm.get("time"):
                alarm["last_trigger_date"] = today_str()
                self.save()
                self.widget.say("⏰ " + alarm.get("text", "时间到！"), 10)
                self.notify("闹钟：" + alarm.get("text", "时间到！"))
        cd = tools["countdown"]
        if cd.get("target"):
            try:
                target = datetime.datetime.strptime(cd["target"], "%Y-%m-%d %H:%M")
                delta = target - now
                if delta.total_seconds() > 0:
                    days = delta.days
                    hours = int(delta.seconds // 3600)
                    mins = int((delta.seconds % 3600) // 60)
                    self.lbl_countdown.setText("⏳ %s：还有 %d 天 %d 小时 %d 分钟" % (
                        cd.get("title", "日程"), days, hours, mins))
                else:
                    self.lbl_countdown.setText("✅ " + cd.get("title", "日程") + " 已到期")
            except ValueError:
                pass


def random_line(creature, state):
    import random
    return random.choice(lines_for(creature, state))
