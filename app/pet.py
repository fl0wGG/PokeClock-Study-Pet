# -*- coding: utf-8 -*-
"""桌面自由活动精灵：独立透明窗口 + 状态机移动 + 鼠标穿透 + 多精灵管理。

设计要点：
- 每个精灵是独立的无边框 Tool 窗口，默认 WA_TransparentForMouseEvents=True，
  鼠标事件完全穿透到下方软件；只有鼠标真正进入精灵身体矩形时才临时接收点击。
- 所有精灵共用一个 QTimer（默认 90ms）驱动状态机，静止时不重绘，避免持续高 CPU。
- 活动范围由 settings['pet_area'] 决定：widget / near / rect / desktop。
- 位置、当前伙伴、范围、大小、模式等写入 settings，重启恢复。
"""
import math
import os
import random
import time

from PySide6.QtCore import (
    Qt, QTimer, Signal, QObject, QRect, QPoint, QRectF, QPointF, QSize,
)
from PySide6.QtGui import (
    QPainter, QPixmap, QColor, QFont, QFontMetrics, QMovie, QCursor,
    QGuiApplication, QTransform, QPainterPath,
)
from PySide6.QtWidgets import QWidget, QMenu

from .creatures import (
    CREATURES, CREATURE_MAP, lines_for, sprite_id, stage_emoji, stage_name,
    greeting_by_hour,
)
from .theme import build_qss, palette, resolve_dark
from .utils import sprite_path


# 身体命中区域占窗口的比例（其余留白区域鼠标穿透）
BODY_RATIO = 0.78
IDLE_TICKS = (18, 55)        # 停留 1.6s ~ 5s（90ms/tick）
WALK_TICKS = (10, 30)
STATE_POOL = ["walk", "walk", "walk", "rest", "play", "sleep"]


class DeskPet(QWidget):
    """桌面上的单只精灵窗口。"""

    sigOpenPanel = Signal()
    sigQuick = Signal(str)
    sigPartner = Signal(str)
    sigRemoved = Signal(str)

    def __init__(self, cid, storage, manager, parent=None):
        super().__init__(parent)
        self.cid = cid
        self.storage = storage
        self.manager = manager
        self.dark = resolve_dark(storage.settings.get("theme", "system"))

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool |
                            (Qt.WindowStaysOnTopHint if storage.settings.get("pet_top", True) else 0))
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)  # 默认鼠标穿透
        self.setMouseTracking(True)

        self.state = "idle"
        self.state_left = random.randint(*IDLE_TICKS)
        self.direction = 1 if random.random() < 0.5 else -1
        self.speed = random.uniform(0.7, 1.8)
        self.target = QPointF(0, 0)
        self.pos_float = QPointF(0, 0)
        self.bubble = ""
        self.bubble_until = 0
        self.dragging = False
        self.drag_offset = QPoint(0, 0)
        self.hover = False
        self.movie = None
        self._last_pos = QPoint(-9999, -9999)

        self.apply_settings()
        stored = storage.settings.get("pet_positions", {}).get(cid)
        if stored and len(stored) >= 2:
            self.pos_float = QPointF(float(stored[0]), float(stored[1]))
        else:
            self.pos_float = QPointF(float(random.randint(120, 700)),
                                     float(random.randint(100, 500)))
        self.move(int(self.pos_float.x()), int(self.pos_float.y()))
        self._pick_target()

    # ---------- 外观 ----------
    def creature(self):
        return CREATURE_MAP.get(self.cid, CREATURE_MAP["pikachu"])

    def stage(self):
        return int(self.storage.data["creatures"].get(self.cid, {}).get("stage", 1))

    def apply_settings(self):
        s = self.storage.settings
        size = max(48, min(160, int(s.get("pet_size", 96))))
        self.size = size
        self.setFixedSize(size, size)
        self.setWindowOpacity(max(0.2, min(1.0, int(s.get("pet_opacity", 95)) / 100.0)))
        flags = Qt.FramelessWindowHint | Qt.Tool
        if s.get("pet_top", True):
            flags |= Qt.WindowStaysOnTopHint
        visible = self.isVisible()
        was_transparent = self.testAttribute(Qt.WA_TransparentForMouseEvents)
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, was_transparent)
        if visible:
            self.show()
        self._refresh_movie()

    def _refresh_movie(self):
        c = self.creature()
        pid = sprite_id(c, self.stage())
        if pid is None:
            self.movie = None
            return
        path = sprite_path(pid)
        if not os.path.exists(path):
            self.movie = None
            return
        movie = self.manager.movie(pid, path)
        if movie is not None:
            movie.setScaledSize(QSize(self.size - 8, self.size - 8))
        self.movie = movie

    # ---------- 状态 ----------
    def say(self, text, seconds=3.5):
        self.bubble = text
        self.bubble_until = time.time() + seconds
        if not self.testAttribute(Qt.WA_TransparentForMouseEvents):
            self.update()

    def setState(self, state, seconds=None):
        if state not in ("idle", "walk", "rest", "play", "sleep", "study",
                         "celebrate", "follow", "return", "hide"):
            return
        self.state = state
        self.state_left = seconds if seconds is not None else {
            "study": 10 ** 9, "hide": 10 ** 9, "celebrate": 30,
            "return": 60,
        }.get(state, random.randint(*IDLE_TICKS))
        if state == "study":
            self.say("认真学习中，别打扰我～", 6)
        elif state == "celebrate":
            self.say(random.choice(["太棒啦！", "目标达成！", "继续加油哦！"]), 4)
        elif state == "sleep":
            self.say("Zzz……", 4)
        elif state == "play":
            self.say(random.choice(lines_for(self.creature(), "click")), 4)

    def tick(self):
        if self.dragging:
            return
        s = self.storage.settings
        if s.get("pet_paused"):
            return
        now = time.time()
        if self.bubble and now > self.bubble_until:
            self.bubble = ""
            if not self.testAttribute(Qt.WA_TransparentForMouseEvents):
                self.update()
        self.state_left -= 1

        if self.state == "hide":
            self.hide()
            return
        if not self.isVisible():
            self.show()

        # 跟随鼠标 / 回位 / 随机状态切换
        if self.state == "follow":
            self.target = QPointF(QCursor.pos().x() - self.size / 2,
                                  QCursor.pos().y() - self.size / 2)
        elif self.state == "return":
            anchor = self.manager.widget_anchor()
            self.target = QPointF(anchor.x() + random.randint(-20, 120),
                                  anchor.y() + random.randint(-20, 120))
            if self.state_left <= 0:
                self.setState("idle")
        elif self.state_left <= 0:
            if self.state == "study":
                self.state_left = 40  # 专注时仅做原地微动
                self.target = QPointF(self.pos_float.x(), self.pos_float.y())
            elif self.state == "celebrate":
                self.setState("idle")
            else:
                self._random_state()

        self._move()
        # 鼠标命中检测：只在身体矩形内接收点击
        self._update_hover()

    def _random_state(self):
        s = self.storage.settings
        if self.state == "study":
            self.state = "rest"
        else:
            self.state = random.choice(STATE_POOL)
        self.state_left = random.randint(*IDLE_TICKS)
        if self.state == "walk":
            self._pick_target()
            self.state_left = random.randint(*WALK_TICKS)
        elif self.state == "return" and s.get("pet_auto_return", True):
            anchor = self.manager.widget_anchor()
            self.target = QPointF(anchor.x() + random.randint(-30, 120),
                                  anchor.y() + random.randint(-30, 120))
        elif self.state == "rest" or self.state == "sleep":
            self.target = QPointF(self.pos_float.x(), self.pos_float.y())

    def _pick_target(self):
        rect = self.manager.area_rect(self.size)
        if rect.isNull():
            self.target = QPointF(self.pos_float.x(), self.pos_float.y())
            return
        for _ in range(14):
            x = random.randint(max(0, rect.left()), max(0, rect.right() - self.size))
            y = random.randint(max(0, rect.top()), max(0, rect.bottom() - self.size))
            cand = QPointF(x, y)
            box = QRect(x, y, self.size, self.size)
            # 避让前台窗口：只避开大面积矩形，避免把小窗口也当障碍
            if self.storage.settings.get("pet_avoid_windows", True) and \
                    self.manager.intersects_active_window(box):
                continue
            # 精灵之间碰撞避让：目标点不与其他精灵重叠
            if any(other is not self and other.isVisible() and
                   box.intersects(QRect(int(other.pos_float.x()), int(other.pos_float.y()),
                                        other.size, other.size))
                   for other in self.manager.pets.values()):
                continue
            self.target = cand
            return
        self.target = QPointF(self.pos_float.x(), self.pos_float.y())

    def _move(self):
        if self.state in ("rest", "sleep", "study", "idle"):
            if self.state == "idle":
                # 原地轻微上下浮动，不产生窗口移动
                self.update()
            return
        dx = self.target.x() - self.pos_float.x()
        dy = self.target.y() - self.pos_float.y()
        dist = math.hypot(dx, dy)
        if dist < 2:
            if self.state == "walk":
                self.state_left = min(self.state_left, random.randint(0, 6))
            return
        step = min(dist, self.speed * (1.6 if self.state == "celebrate" else 1.0))
        self.pos_float += QPointF(dx / dist * step, dy / dist * step)
        if abs(dx) > 1:
            self.direction = 1 if dx > 0 else -1
        new_pos = QPoint(int(self.pos_float.x()), int(self.pos_float.y()))
        if new_pos != self._last_pos:
            self.move(new_pos)
            self._last_pos = new_pos
            if self.movie is not None:
                self.update()

    def _update_hover(self):
        if self.dragging:
            return
        cursor = QCursor.pos()
        local = self.mapFromGlobal(cursor)
        inside = self._on_body(QPointF(local.x(), local.y()))
        want_transparent = not inside
        if want_transparent != self.testAttribute(Qt.WA_TransparentForMouseEvents):
            self.setAttribute(Qt.WA_TransparentForMouseEvents, want_transparent)
            if inside:
                self.setCursor(Qt.PointingHandCursor)
                self.update()
            else:
                self.unsetCursor()

    # ---------- 绘制 ----------
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        size = self.size
        pix = None
        if self.movie is not None:
            pix = self.movie.currentPixmap()
        if pix is None or pix.isNull():
            p.setRenderHint(QPainter.TextAntialiasing)
            p.setFont(QFont("Segoe UI Emoji", int(size * 0.7)))
            p.drawText(self.rect(), Qt.AlignCenter, stage_emoji(self.creature(), self.stage()))
        else:
            x = (size - pix.width()) // 2
            y = (size - pix.height()) // 2
            if self.direction < 0:
                p.save()
                p.translate(size, 0)
                p.scale(-1, 1)
                p.drawPixmap(size - x - pix.width(), y, pix)
                p.restore()
            else:
                p.drawPixmap(x, y, pix)
        if self.bubble:
            self._draw_bubble(p)
        p.end()

    def _draw_bubble(self, p):
        t = palette(self.dark)
        f = QFont("Microsoft YaHei", 10)
        p.setFont(f)
        fm = QFontMetrics(f)
        text = self.bubble
        max_w = max(90, self.size * 2)
        lines = []
        cur = ""
        for ch in text:
            if fm.horizontalAdvance(cur + ch) > max_w and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)
        lines = lines[:2]
        w = max(fm.horizontalAdvance(line) for line in lines) + 18
        h = len(lines) * 15 + 10
        x = (self.size - w) / 2
        y = -h - 2
        p.setBrush(QColor(t["SURFACE"]))
        p.setPen(QColor(t["SEP"]))
        p.drawRoundedRect(QRectF(x, y, w, h), 10, 10)
        p.setPen(QColor(t["LABEL"]))
        for i, line in enumerate(lines):
            p.drawText(QRectF(x + 9, y + 5 + i * 15, w - 18, 15),
                       Qt.AlignLeft | Qt.AlignVCenter, line)

    # ---------- 交互 ----------
    def _on_body(self, local_pos):
        body = int(self.size * BODY_RATIO)
        offset = (self.size - body) // 2
        return QRect(offset, offset, body, body).contains(
            QPoint(int(local_pos.x()), int(local_pos.y())))

    def mousePressEvent(self, event):
        local = event.position()
        if not self._on_body(local):
            # 透明留白区域：不吃点击，恢复穿透交给下层窗口
            self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            return
        if event.button() == Qt.LeftButton:
            self.dragging = False
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        elif event.button() == Qt.RightButton:
            self._show_menu(event.globalPosition().toPoint())
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & Qt.LeftButton:
            pos = event.globalPosition().toPoint() - self.drag_offset
            self.move(pos)
            self.pos_float = QPointF(pos.x(), pos.y())
            self.dragging = True
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            if not self.dragging:
                self._interact()
            self.drag_offset = None
            self.dragging = False
            self.storage.settings.setdefault("pet_positions", {})[self.cid] = [
                int(self.pos_float.x()), int(self.pos_float.y())]
            self.storage.save()
        super().mouseReleaseEvent(event)

    def _interact(self):
        cid = self.cid
        st = self.storage.data["creatures"].setdefault(cid, {})
        st["affinity"] = min(100, st.get("affinity", 50) + 1)
        self.storage.save()
        hour = self.manager.widget_current_hour()
        state = self.manager.panel_state()
        pool = lines_for(self.creature(), "click")
        if state in ("study", "rest"):
            pool += lines_for(self.creature(), state)
        else:
            pool += lines_for(self.creature(), greeting_by_hour(hour))
        self.say(random.choice(pool), 4)
        self.setState("play", 14)
        self.sigQuick.emit("interact")

    def _show_menu(self, global_pos):
        menu = QMenu(self)
        menu.setStyleSheet(build_qss(self.dark))
        partner = self.storage.player.get("selected") == self.cid
        if not partner:
            menu.addAction("设为伙伴", lambda: self.sigPartner.emit(self.cid))
        menu.addAction("打开面板", self.sigOpenPanel.emit)
        menu.addAction("喂食", lambda: self.sigQuick.emit("feed:" + self.cid))
        menu.addAction("玩耍", lambda: self.sigQuick.emit("play"))
        menu.addAction("回挂件附近", lambda: self.setState("return", 60))
        menu.addAction("隐藏精灵", lambda: self.setState("hide"))
        menu.addAction("从桌面移除", lambda: self.sigRemoved.emit(self.cid))
        menu.exec(global_pos)


class PetManager(QObject):
    """桌面精灵管理器：统一定时器、范围计算、模式切换、多精灵同步。"""

    sigOpenPanel = Signal()
    sigQuick = Signal(str)
    sigPetPartner = Signal(str)
    sigPetState = Signal(str)

    def __init__(self, storage, widget, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.widget = widget
        self.pets = {}
        self._movies = {}
        self.panel_state_value = "idle"
        self._tick_count = 0

        self.timer = QTimer(self)
        self.timer.setInterval(90)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self.sync()

    def movie(self, pid, path):
        """按编号缓存 QMovie，多只精灵共享同一素材时只解码一次。"""
        if pid not in self._movies:
            m = QMovie(path)
            if not m.isValid():
                return None
            m.frameChanged.connect(self._on_frame)
            m.start()
            self._movies[pid] = m
        return self._movies[pid]

    def _on_frame(self):
        """GIF 换帧时刷新可见精灵（只在有新帧时重绘，无空转）。"""
        for pet in self.pets.values():
            if pet.isVisible():
                pet.update()

    # ---------- 同步与模式 ----------
    def sync(self):
        s = self.storage.settings
        ids = [cid for cid in s.get("pet_ids", []) if cid in CREATURE_MAP]
        max_n = max(1, min(8, int(s.get("pet_max", 3) or 3)))
        ids = ids[:max_n]
        s["pet_ids"] = ids
        mode = s.get("pet_mode", "widget")
        hide = bool(s.get("pet_hide_widget", False)) and mode == "desk"
        for cid, pet in list(self.pets.items()):
            if cid not in ids:
                pet.hide()
                pet.deleteLater()
                del self.pets[cid]
        for cid in ids:
            if cid not in self.pets:
                pet = DeskPet(cid, self.storage, self)
                pet.sigOpenPanel.connect(self.sigOpenPanel.emit)
                pet.sigQuick.connect(self.sigQuick.emit)
                pet.sigPartner.connect(self.sigPetPartner.emit)
                pet.sigRemoved.connect(self.remove_pet)
                self.pets[cid] = pet
            pet.setVisible(mode == "desk" and not hide and pet.state != "hide")
        if mode == "widget":
            self.widget.show()
        else:
            self.widget.setVisible(not hide)

    def set_mode(self, mode):
        if mode not in ("widget", "desk"):
            return
        self.storage.settings["pet_mode"] = mode
        self.storage.save()
        self.sync()
        for pet in self.pets.values():
            if mode == "widget":
                pet.setState("idle")
            else:
                pet.say("我来陪你啦！", 3)

    def toggle_mode(self):
        self.set_mode("desk" if self.storage.settings.get("pet_mode") == "widget" else "widget")

    def add_pet(self, cid):
        s = self.storage.settings
        ids = list(s.get("pet_ids", []))
        if cid in ids:
            return False
        if len(ids) >= max(1, min(8, int(s.get("pet_max", 3) or 3))):
            return False
        ids.append(cid)
        s["pet_ids"] = ids
        self.storage.save()
        self.sync()
        return True

    def remove_pet(self, cid):
        s = self.storage.settings
        s["pet_ids"] = [x for x in s.get("pet_ids", []) if x != cid]
        s.get("pet_positions", {}).pop(cid, None)
        self.storage.save()
        self.sync()

    def apply_settings(self):
        for pet in self.pets.values():
            pet.apply_settings()
        self.sync()

    # ---------- 范围 ----------
    def area_rect(self, size):
        s = self.storage.settings
        mode = s.get("pet_area", "near")
        screen = QGuiApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
        anchor = self.widget.pos()
        if mode == "widget":
            r = QRect(anchor.x(), anchor.y(), self.widget.width(), self.widget.height())
        elif mode == "near":
            pad = 160
            r = QRect(anchor.x() - pad, anchor.y() - pad,
                      self.widget.width() + pad * 2, self.widget.height() + pad * 2)
        elif mode == "rect":
            try:
                x, y, w, h = [int(v) for v in s.get("pet_rect", [80, 120, 900, 620])]
            except Exception:
                x, y, w, h = 80, 120, 900, 620
            r = QRect(x, y, w, h)
        else:
            r = avail
        r = r.intersected(avail)
        if r.width() < size or r.height() < size:
            return QRect(0, 0, max(size, 100), max(size, 100))
        return r

    def intersects_active_window(self, rect):
        """避让前台窗口：用 Win32 API 取前台窗口矩形（非本应用）。"""
        if os.name != "nt":
            return False
        try:
            import ctypes
            from ctypes import wintypes
            u = ctypes.windll.user32
            hwnd = u.GetForegroundWindow()
            if not hwnd:
                return False
            rect_win = wintypes.RECT()
            u.GetWindowRect(hwnd, ctypes.byref(rect_win))
            mine = {int(w.winId()) for w in self.pets.values()}
            if int(hwnd) in mine or int(hwnd) == int(self.widget.winId()):
                return False
            wr = QRect(rect_win.left, rect_win.top,
                       rect_win.right - rect_win.left, rect_win.bottom - rect_win.top)
            if wr.width() < 420 or wr.height() < 320:
                return False
            return wr.intersects(rect)
        except Exception:
            return False

    def widget_anchor(self):
        return self.widget.pos()

    def widget_current_hour(self):
        import datetime
        return datetime.datetime.now().hour

    def panel_state(self):
        return self.panel_state_value

    # ---------- 状态联动 ----------
    def set_state(self, state):
        self.panel_state_value = state
        for pet in self.pets.values():
            pet.setState("study" if state == "study" else
                         "rest" if state == "rest" else "idle")
        self.sigPetState.emit(state)

    def celebrate(self):
        for pet in self.pets.values():
            pet.setState("celebrate", 30)
            pet.say("目标达成，撒花！", 4)

    def set_follow(self, enabled):
        self.storage.settings["pet_follow_mouse"] = bool(enabled)
        for pet in self.pets.values():
            pet.setState("follow" if enabled else "idle")
        self.storage.save()

    def set_paused(self, paused):
        self.storage.settings["pet_paused"] = bool(paused)
        self.storage.save()

    # ---------- 心跳 ----------
    def _tick(self):
        if self.storage.settings.get("pet_mode") != "desk":
            return
        s = self.storage.settings
        for pet in self.pets.values():
            if s.get("pet_follow_mouse") and pet.state not in ("follow", "hide"):
                pet.setState("follow")
            elif not s.get("pet_follow_mouse") and pet.state == "follow":
                pet.setState("idle")
            pet.tick()
        self._tick_count += 1
        if self._tick_count % 60 == 0:  # 约 5.4s 落盘一次
            s["pet_positions"] = {
                cid: [int(p.pos_float.x()), int(p.pos_float.y())]
                for cid, p in self.pets.items()
            }
            self.storage.save()
