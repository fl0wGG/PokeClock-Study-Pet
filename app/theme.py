# -*- coding: utf-8 -*-
"""iOS 风格设计系统：设计令牌、亮/暗主题 QSS、交互动效工具。

只包含 PySide6 标准能力，不改变任何业务功能。
"""
import os
import sys
from string import Template

from PySide6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRect, Qt,
)
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QDialog, QGraphicsOpacityEffect, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout,
)

# ---------- 设计令牌 ----------
LIGHT = {
    "BG": "#F2F2F7", "SURFACE": "#FFFFFF", "SURFACE2": "#F2F2F7",
    "HOVER": "#E9E9EE", "SEP": "#E5E5EA", "LABEL": "#1C1C1E",
    "LABEL2": "#8E8E93", "PLACEHOLDER": "#B0B0B5", "TINT": "#FF9500",
    "TINT_PRESS": "#E58500", "ON_TINT": "#FFFFFF", "WHITE": "#FFFFFF",
    "GREEN": "#34C759", "RED": "#FF3B30", "BLUE": "#007AFF",
    "RADIUS": 18, "GLASS_ALPHA": 210,
}
DARK = {
    "BG": "#000000", "SURFACE": "#1C1C1E", "SURFACE2": "#2C2C2E",
    "HOVER": "#3A3A3C", "SEP": "#38383A", "LABEL": "#F5F5F7",
    "LABEL2": "#98989D", "PLACEHOLDER": "#6E6E73", "TINT": "#FF9F0A",
    "TINT_PRESS": "#E08E08", "ON_TINT": "#FFFFFF", "WHITE": "#FFFFFF",
    "GREEN": "#30D158", "RED": "#FF453A", "BLUE": "#0A84FF",
    "RADIUS": 18, "GLASS_ALPHA": 178,
}

QSS_TEMPLATE = Template("""
* { font-family: "SF Pro Text", "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 13px; }
QWidget { color: $LABEL; }
QWidget#panel { background: $BG; }
QWidget#page { background: $SURFACE; border: 1px solid $SEP; border-radius: 18px; }
QFrame#card { background: $SURFACE; border: 1px solid $SEP; border-radius: 16px; }

/* 导航： iOS 分段控件风格 */
QTabWidget { border: 0; background: transparent; }
QTabWidget::pane { border: 0; background: transparent; top: -2px; }
QTabBar { qproperty-drawBase: 0; background: transparent; border: 0; }
QTabBar::tab { background: $SURFACE2; color: $LABEL2; border-radius: 10px;
               padding: 8px 18px; margin: 0 3px 8px 3px; font-weight: 600; }
QTabBar::tab:hover { background: $HOVER; }
QTabBar::tab:selected { background: $TINT; color: $ON_TINT; }

/* 标签 */
QLabel#title { font-size: 20px; font-weight: 700; color: $LABEL; }
QLabel#hint { color: $LABEL2; font-size: 12px; }
QLabel#status { background: $SURFACE; border: 1px solid $SEP; border-radius: 12px;
                padding: 6px 12px; color: $LABEL2; }
QLabel#bigTime { font-size: 56px; font-weight: 700; color: $TINT; }

/* 按钮 */
QPushButton { background: $TINT; color: $ON_TINT; border: 0; border-radius: 10px;
              padding: 8px 16px; font-weight: 600; }
QPushButton:hover { background: $TINT_PRESS; }
QPushButton:pressed { background: $TINT_PRESS; }
QPushButton:disabled { background: $SURFACE2; color: $PLACEHOLDER; }
QPushButton#secondary { background: $SURFACE2; color: $TINT; border: 1px solid $SEP; }
QPushButton#plain { background: transparent; color: $TINT; }
QPushButton#swatch { border: 2px solid $SEP; border-radius: 14px; min-height: 34px; }

/* 表单 */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTimeEdit, QDateTimeEdit {
    background: $SURFACE2; color: $LABEL; border: 1px solid $SEP;
    border-radius: 10px; padding: 6px 10px; selection-background-color: $TINT;
    selection-color: $ON_TINT; }
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
QTimeEdit:focus, QDateTimeEdit:focus { border-color: $TINT; }
QComboBox::drop-down { border: 0; width: 22px; }
QComboBox QAbstractItemView { background: $SURFACE; color: $LABEL; border: 1px solid $SEP;
    border-radius: 10px; selection-background-color: $TINT; selection-color: $ON_TINT; padding: 4px; }

/* 列表 */
QListWidget { background: $SURFACE; border: 1px solid $SEP; border-radius: 14px;
              padding: 4px; color: $LABEL; }
QListWidget::item { border-radius: 10px; padding: 8px; margin: 2px; }
QListWidget::item:hover { background: $HOVER; }
QListWidget::item:selected { background: $TINT; color: $ON_TINT; }

/* 开关与滑块 */
QCheckBox { color: $LABEL; spacing: 8px; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 5px;
                       border: 1px solid $SEP; background: $SURFACE2; }
QCheckBox::indicator:checked { background: $TINT; border-color: $TINT; }
QSlider::groove:horizontal { height: 5px; background: $SURFACE2; border-radius: 3px; }
QSlider::sub-page:horizontal { background: $TINT; border-radius: 3px; }
QSlider::handle:horizontal { width: 18px; height: 18px; margin: -7px 0;
    border-radius: 9px; background: $WHITE; border: 2px solid $TINT; }

/* 进度条 */
QProgressBar { background: $SURFACE2; border: 0; border-radius: 6px; height: 12px;
               text-align: center; color: $LABEL; }
QProgressBar::chunk { background: $TINT; border-radius: 6px; }

/* 弹层与滚动条 */
QToolTip { background: $SURFACE; color: $LABEL; border: 1px solid $SEP;
           border-radius: 8px; padding: 6px; }
QMenu { background: $SURFACE; color: $LABEL; border: 1px solid $SEP;
        border-radius: 12px; padding: 6px; }
QMenu::item { padding: 8px 24px; border-radius: 8px; }
QMenu::item:selected { background: $TINT; color: $ON_TINT; }
QMenu::separator { height: 1px; background: $SEP; margin: 4px 8px; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 4px; }
QScrollBar::handle:vertical { background: $SEP; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
QDialog { background: $BG; }
""")


def detect_system_dark():
    """读取 Windows 应用主题；返回 True 表示系统正在使用深色模式。"""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return int(value) == 0
    except Exception:
        return False


def palette(dark):
    return dict(DARK if dark else LIGHT)


def build_qss(dark):
    return QSS_TEMPLATE.substitute(palette(dark))


def resolve_dark(theme_setting):
    """theme_setting: system / light / dark"""
    if theme_setting == "dark":
        return True
    if theme_setting == "light":
        return False
    return detect_system_dark()


# ---------- 交互动效 ----------
def fade_widget(widget, duration=200, target=1.0):
    """控件淡入（保留 effect 引用，避免被垃圾回收）。"""
    effect = widget.property("_ios_effect")
    if effect is None:
        effect = QGraphicsOpacityEffect(widget)
        widget.setProperty("_ios_effect", effect)
        widget.setGraphicsEffect(effect)
    effect.setEnabled(True)
    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(effect.opacity())
    anim.setEndValue(target)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    widget.setProperty("_ios_fade_anim", anim)
    anim.start()
    return anim


def animate_progress(bar, target, duration=320):
    anim = QPropertyAnimation(bar, b"value", bar)
    anim.setDuration(duration)
    anim.setStartValue(bar.value())
    anim.setEndValue(int(target))
    anim.setEasingCurve(QEasingCurve.OutCubic)
    bar.setProperty("_ios_progress_anim", anim)
    anim.start()
    return anim


def bind_button_feedback(button):
    """为按钮绑定按压缩放感的透明度反馈。"""
    def down():
        fade_widget(button, 80, 0.62)

    def up():
        fade_widget(button, 160, 1.0)

    button.pressed.connect(down)
    button.released.connect(up)


def apply_button_feedback(root):
    for button in root.findChildren(QPushButton):
        bind_button_feedback(button)


def set_page_margins(tab_widget, left=18, top=16, right=18, bottom=16):
    """统一页面内边距，不改变页面结构。"""
    for i in range(tab_widget.count()):
        page = tab_widget.widget(i)
        page.setObjectName("page")
        layout = page.layout()
        if layout is not None:
            layout.setContentsMargins(left, top, right, bottom)


# ---------- 统一颜色弹窗 ----------
SWATCHES = [
    "#FFFFFF", "#FF9500", "#FF3B30", "#FF2D55", "#AF52DE",
    "#007AFF", "#34C759", "#5AC8FA", "#1C1C1E", "#8E8E93",
]


class IosColorDialog(QDialog):
    """应用内颜色选择器，替代系统原生取色弹窗，风格与面板一致。"""

    def __init__(self, current="#FFFFFF", parent=None, dark=False):
        super().__init__(parent)
        self.setWindowTitle("选择颜色")
        self.setModal(True)
        self.resize(320, 200)
        self.setStyleSheet(build_qss(dark))
        self.selected = QColor(current)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(14)
        hint = QLabel("主题色 / 自选颜色")
        hint.setObjectName("hint")
        root.addWidget(hint)

        grid = QGridLayout()
        grid.setSpacing(10)
        for i, color in enumerate(SWATCHES):
            btn = QPushButton()
            btn.setObjectName("swatch")
            btn.setStyleSheet(
                "QPushButton#swatch { background: %s; }" % color)
            btn.setToolTip(color)
            btn.clicked.connect(lambda checked=False, c=color: self._pick(c))
            grid.addWidget(btn, i // 5, i % 5)
        root.addLayout(grid)

        row = QHBoxLayout()
        self.ed_hex = QLineEdit(current)
        self.ed_hex.setPlaceholderText("#RRGGBB")
        row.addWidget(self.ed_hex)
        ok = QPushButton("完成")
        ok.setObjectName("secondary")
        ok.clicked.connect(self.accept)
        row.addWidget(ok)
        root.addLayout(row)

    def _pick(self, color):
        self.selected = QColor(color)
        self.ed_hex.setText(color)

    def result_color(self):
        c = QColor(self.ed_hex.text())
        return c if c.isValid() else self.selected

    @staticmethod
    def getColor(initial, parent=None, dark=False):
        dialog = IosColorDialog(
            initial.name() if isinstance(initial, QColor) else initial, parent, dark)
        if dialog.exec() == QDialog.Accepted:
            return dialog.result_color()
        return QColor()
