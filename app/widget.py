# -*- coding: utf-8 -*-
"""桌面悬浮挂件：透明无边框、可拖拽、点击精灵互动、快捷按钮。"""
import math
import os
import random
import time

from PySide6.QtCore import (
    Qt, QTimer, Signal, QRectF, QPointF, Property, QPropertyAnimation, QEasingCurve,
)
from PySide6.QtGui import (
    QPainter, QColor, QFont, QLinearGradient, QBrush, QPen, QFontMetrics,
    QMovie, QPolygonF, QPainterPath,
)
from PySide6.QtWidgets import QWidget, QMenu

from .creatures import (
    CREATURE_MAP, greeting_by_hour, lines_for, sprite_id, stage_emoji, stage_name,
)
from .theme import build_qss, palette, resolve_dark
from .utils import sprite_path


class FloatingWidget(QWidget):
    sigOpenPanel = Signal()
    sigQuick = Signal(str)
    sigRequestQuit = Signal()

    LOGICAL_W = 280
    LOGICAL_H = 212

    def _get_press(self):
        return self._press

    def _set_press(self, value):
        self._press = float(value)
        self.update()

    pressFactor = Property(float, _get_press, _set_press)

    def __init__(self, storage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.scale = 1.0
        self.bubble = ""
        self.bubble_until = 0
        self.state = "idle"
        self.drag_pos = None
        self.dragging = False
        self.tick_count = 0
        self.movies = {}
        self._press = 1.0
        self._press_anim = None
        self.hover_action = None
        self.dark = False

        self.setWindowTitle("神奇宝贝桌面时钟")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setMouseTracking(True)

        self.timer = QTimer(self)
        self.timer.setInterval(60)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

        self.apply_settings()
        pos = self.storage.settings.get("widget_pos", [80, 80])
        self.move(int(pos[0]), int(pos[1]))

    # ---------- 外观 ----------
    def apply_settings(self):
        s = self.storage.settings
        self.dark = resolve_dark(s.get("theme", "system"))
        self.setProperty("ios_dark", self.dark)
        self.scale = float(s.get("scale", 1.0))
        self.setFixedSize(int(self.LOGICAL_W * self.scale), int(self.LOGICAL_H * self.scale))
        self.setWindowOpacity(max(0.25, min(1.0, float(s.get("opacity", 0.88)))))
        flags = Qt.FramelessWindowHint | Qt.Tool
        if s.get("always_on_top", True):
            flags |= Qt.WindowStaysOnTopHint
        visible = self.isVisible()
        self.setWindowFlags(flags)
        if visible:
            self.show()

    def refresh_flags(self):
        self.apply_settings()

    def set_state(self, state):
        self.state = state
        if state == "study":
            self.say(random.choice(lines_for(self._creature(), "study")), 4)

    # ---------- 动画素材 ----------
    def _movie_for(self, creature, stage):
        pid = sprite_id(creature, stage)
        if pid is None:
            return None
        path = sprite_path(pid)
        if not os.path.exists(path):
            return None
        if pid not in self.movies:
            movie = QMovie(path)
            if not movie.isValid():
                return None
            movie.start()
            self.movies[pid] = movie
        return self.movies[pid]

    # ---------- 逻辑 ----------
    def _creature(self):
        cid = self.storage.player.get("selected", "pikachu")
        return CREATURE_MAP.get(cid, CREATURE_MAP["pikachu"])

    def _tick(self):
        self.tick_count += 1
        now = time.time()
        if self.bubble and now > self.bubble_until:
            self.bubble = ""
        self.update()

    def say(self, text, seconds=3.5):
        self.bubble = text
        self.bubble_until = time.time() + seconds
        self.update()

    def interact(self):
        cid = self.storage.player["selected"]
        creature = self._creature()
        state = self.state if self.state in ("study", "rest") else greeting_by_hour(self._hour())
        line = random.choice(lines_for(creature, "click") + lines_for(creature, state))
        state_data = self.storage.data["creatures"][cid]
        state_data["affinity"] = min(100, state_data.get("affinity", 50) + 1)
        self.storage.save()
        self.say(line)
        self.sigQuick.emit("interact")

    def _hour(self):
        import datetime
        return datetime.datetime.now().hour

    # ---------- 绘制 ----------
    def paintEvent(self, event):
        t = palette(self.dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.LOGICAL_W / 2.0, self.LOGICAL_H / 2.0
        p.translate(cx, cy)
        p.scale(self.scale * self._press, self.scale * self._press)
        p.translate(-cx, -cy)
        s = self.storage.settings
        c = self._creature()
        st = self.storage.data["creatures"][c["id"]]

        # iOS 风格投影（多层柔和阴影）
        p.setPen(Qt.NoPen)
        for i in range(3):
            shadow_rect = QRectF(6 - i, 10 + i, self.LOGICAL_W - 12 + 2 * i,
                                 self.LOGICAL_H - 12 + 2 * i)
            p.setBrush(QColor(0, 0, 0, 20 - i * 4))
            p.drawRoundedRect(shadow_rect, 28 + i, 28 + i)

        # 毛玻璃材质：主题色半透明 + 高光层
        card_rect = QRectF(5, 5, self.LOGICAL_W - 10, self.LOGICAL_H - 10)
        c1 = QColor(c["c1"])
        c2 = QColor(c["c2"])
        alpha = int(t["GLASS_ALPHA"])
        if self.dark:
            c1 = c1.darker(125)
            c2 = c2.darker(135)
        c1.setAlpha(alpha)
        c2.setAlpha(alpha)
        grad = QLinearGradient(0, 0, self.LOGICAL_W, self.LOGICAL_H)
        grad.setColorAt(0, c1)
        grad.setColorAt(1, c2)
        p.setBrush(QBrush(grad))
        p.drawRoundedRect(card_rect, 26, 26)

        path = QPainterPath()
        path.addRoundedRect(card_rect, 26, 26)
        p.setClipPath(path)
        sheen = QLinearGradient(0, 0, 0, self.LOGICAL_H * 0.7)
        sheen.setColorAt(0, QColor(255, 255, 255, 70 if not self.dark else 28))
        sheen.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(sheen))
        p.drawRect(card_rect)
        p.setClipping(False)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 150), 1.2))
        p.drawRoundedRect(card_rect, 26, 26)

        text_color = QColor(s.get("clock_color", "#FFFFFF"))
        # 时间 / 日期
        import datetime
        now = datetime.datetime.now()
        use24 = bool(s.get("use24h", True))
        h = now.hour if use24 else (now.hour % 12 or 12)
        ampm = "" if use24 else (" AM" if now.hour < 12 else " PM")
        time_text = "%02d:%02d:%02d%s" % (h, now.minute, now.second, ampm)
        p.setPen(text_color)
        f = QFont(s.get("font_family", "Microsoft YaHei"), int(s.get("font_size", 30)), QFont.Bold)
        p.setFont(f)
        p.drawText(QRectF(18, 14, 190, 48), Qt.AlignLeft | Qt.AlignVCenter, time_text)

        f2 = QFont(s.get("font_family", "Microsoft YaHei"), 12)
        p.setFont(f2)
        p.setPen(QColor(255, 255, 255, 235))
        weeks = ["一", "二", "三", "四", "五", "六", "日"]
        date_text = "%d年%d月%d日  周%s" % (
            now.year, now.month, now.day, weeks[now.weekday()])
        p.drawText(QRectF(18, 58, 176, 24), Qt.AlignLeft | Qt.AlignVCenter, date_text)

        # 状态指示（专注 / 休息）
        if self.state in ("study", "rest"):
            dot = t["GREEN"] if self.state == "study" else t["BLUE"]
            p.setBrush(QColor(dot))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(18, 87, 8, 8))
            p.setPen(QColor(255, 255, 255, 230))
            p.setFont(QFont(s.get("font_family", "Microsoft YaHei"), 10))
            p.drawText(QRectF(30, 82, 80, 18), Qt.AlignLeft | Qt.AlignVCenter,
                       "专注中" if self.state == "study" else "休息中")

        # 精灵动画（带上下浮动）
        bob = math.sin(self.tick_count * 0.09) * 4
        sprite_rect = QRectF(196, 16 + bob, 76, 80)
        movie = self._movie_for(c, st["stage"])
        if movie is not None:
            pix = movie.currentPixmap()
            if not pix.isNull():
                scaled = pix.scaled(int(sprite_rect.width()), int(sprite_rect.height()),
                                    Qt.KeepAspectRatio, Qt.SmoothTransformation)
                p.drawPixmap(int(sprite_rect.x() + (sprite_rect.width() - scaled.width()) / 2),
                             int(sprite_rect.y() + (sprite_rect.height() - scaled.height()) / 2),
                             scaled)
        else:
            p.setFont(QFont("Segoe UI Emoji", 60))
            p.drawText(sprite_rect, Qt.AlignCenter, stage_emoji(c, st["stage"]))

        p.setFont(QFont(s.get("font_family", "Microsoft YaHei"), 11))
        p.setPen(QColor(255, 255, 255, 245))
        p.drawText(QRectF(166, 92, 102, 20), Qt.AlignCenter,
                   "%s Lv.%d" % (stage_name(c, st["stage"]), st["level"]))

        # 台词气泡
        if self.bubble:
            self._draw_bubble(p, self.bubble, QRectF(16, 116, 248, 44), text_color)

        # iOS 分段控件风格快捷按钮
        container = QRectF(16, 168, 248, 34)
        p.setBrush(QColor(255, 255, 255, 55 if not self.dark else 30))
        p.setPen(QPen(QColor(255, 255, 255, 90), 1))
        p.drawRoundedRect(container, 13, 13)
        labels = [("focus", "专注"), ("tasks", "打卡"), ("panel", "面板")]
        seg_w = container.width() / 3.0
        for i, (action, label) in enumerate(labels):
            seg = QRectF(container.x() + 3 + i * seg_w, container.y() + 3,
                         seg_w - 6, container.height() - 6)
            hovered = self.hover_action == action
            if hovered:
                accent = QColor(t["TINT"])
                accent.setAlpha(230)
                p.setBrush(accent)
                p.setPen(Qt.NoPen)
                p.drawRoundedRect(seg, 10, 10)
            p.setPen(QColor(255, 255, 255, 250))
            p.setFont(QFont(s.get("font_family", "Microsoft YaHei"), 12, QFont.Bold))
            p.drawText(seg, Qt.AlignCenter, label)
        p.end()

    def _draw_bubble(self, p, text, rect, color):
        t = palette(self.dark)
        # 气泡阴影
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 45))
        p.drawRoundedRect(QRectF(rect.x(), rect.y() + 2, rect.width(), rect.height()), 14, 14)
        bubble = QColor(t["SURFACE"])
        bubble.setAlpha(246)
        p.setBrush(bubble)
        p.setPen(QPen(QColor(t["SEP"]), 1))
        p.drawRoundedRect(rect, 14, 14)
        # 指向精灵的小尖角
        tail = QPolygonF([
            QPointF(rect.center().x() - 6, rect.bottom() - 1),
            QPointF(rect.center().x() + 6, rect.bottom() - 1),
            QPointF(rect.center().x(), rect.bottom() + 7),
        ])
        p.setBrush(bubble)
        p.setPen(Qt.NoPen)
        p.drawPolygon(tail)

        font = QFont("Microsoft YaHei", 11)
        p.setFont(font)
        fm = QFontMetrics(font)
        max_w = int(rect.width() - 20)
        lines = []
        current = ""
        for ch in text:
            if fm.horizontalAdvance(current + ch) > max_w and current:
                lines.append(current)
                current = ch
            else:
                current += ch
        if current:
            lines.append(current)
        p.setPen(QColor(t["LABEL"]))
        y = rect.y() + 7 + max(0, (rect.height() - len(lines) * 15) / 2)
        for line in lines[:2]:
            p.drawText(QRectF(rect.x() + 10, y, rect.width() - 20, 15),
                       Qt.AlignLeft | Qt.AlignVCenter, line)
            y += 15

    # ---------- 交互 ----------
    def _animate_press(self, target):
        anim = QPropertyAnimation(self, b"pressFactor", self)
        anim.setDuration(110 if target < 1.0 else 170)
        anim.setStartValue(self._press)
        anim.setEndValue(target)
        anim.setEasingCurve(QEasingCurve.OutQuad)
        self._press_anim = anim
        anim.start()

    def _button_at(self, pos):
        scale = self.scale
        for label, rect, action in [
            ("⏱", QRectF(16, 166, 76, 32), "focus"),
            ("✓", QRectF(102, 166, 76, 32), "tasks"),
            ("⚙", QRectF(188, 166, 76, 32), "panel"),
        ]:
            r = QRectF(rect.x() * scale, rect.y() * scale, rect.width() * scale, rect.height() * scale)
            if r.contains(pos):
                return action
        return None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._animate_press(0.965)
            if self._button_at(event.position()) is None and not self.storage.settings.get("locked", False):
                self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                self.dragging = False
        elif event.button() == Qt.RightButton:
            self._show_menu(event.globalPosition().toPoint())
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        action = self._button_at(event.position())
        logical_pos = QPointF(event.position().x() / self.scale,
                              event.position().y() / self.scale)
        if action is None and QRectF(190, 10, 84, 96).contains(logical_pos):
            action = "creature"
        if action != self.hover_action:
            self.hover_action = action
            self.setCursor(Qt.PointingHandCursor if action else Qt.ArrowCursor)
            self.update()
        if self.drag_pos is not None and event.buttons() & Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self.drag_pos - self.frameGeometry().topLeft()
            if abs(delta.x()) + abs(delta.y()) > 2:
                self.dragging = True
            self.move(event.globalPosition().toPoint() - self.drag_pos)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self.hover_action = None
        self.unsetCursor()
        self.update()
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._animate_press(1.0)
            action = self._button_at(event.position())
            if action:
                if action == "panel":
                    self.sigOpenPanel.emit()
                else:
                    self.sigQuick.emit(action)
            elif not self.dragging:
                self.interact()
            if self.drag_pos is not None:
                pos = self.pos()
                self.storage.settings["widget_pos"] = [pos.x(), pos.y()]
                self.storage.save()
            self.drag_pos = None
            self.dragging = False
        super().mouseReleaseEvent(event)

    def _show_menu(self, global_pos):
        menu = QMenu(self)
        menu.setStyleSheet(build_qss(self.dark))
        menu.addAction("打开面板", self.sigOpenPanel.emit)
        menu.addSeparator()
        locked = bool(self.storage.settings.get("locked", False))
        menu.addAction("解锁位置" if locked else "锁定位置", self._toggle_lock)
        top = bool(self.storage.settings.get("always_on_top", True))
        menu.addAction("取消置顶" if top else "置顶显示", self._toggle_top)
        menu.addSeparator()
        menu.addAction("切换桌面宠物模式", lambda: self.sigQuick.emit("toggle_pet_mode"))
        menu.addSeparator()
        menu.addAction("退出", self.sigRequestQuit.emit)
        menu.exec(global_pos)

    def _toggle_lock(self):
        self.storage.settings["locked"] = not self.storage.settings.get("locked", False)
        self.storage.save()

    def _toggle_top(self):
        self.storage.settings["always_on_top"] = not self.storage.settings.get("always_on_top", True)
        self.storage.save()
        self.refresh_flags()
