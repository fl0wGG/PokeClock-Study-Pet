# -*- coding: utf-8 -*-
"""JSON 本地存档：等级、经验、金币、任务、专注、设置、图鉴。"""
import datetime
import json
import os

from .creatures import CREATURES
from .utils import save_path


def today_str():
    return datetime.date.today().isoformat()


def default_data():
    creatures = {}
    for c in CREATURES:
        creatures[c["id"]] = {
            "level": 1,
            "exp": 0,
            "affinity": 50,
            "clean": 80,
            "feed": 0,
            "play": 0,
            "obtained": c["id"] == "pikachu",
            "stage": 1,
        }
    return {
        "version": 2,
        "settings": {
            "use24h": True,
            "font_family": "Microsoft YaHei",
            "font_size": 30,
            "clock_color": "#FFFFFF",
            "opacity": 0.88,
            "scale": 1.0,
            "theme": "system",
            "always_on_top": True,
            "locked": False,
            "autostart": False,
            "widget_pos": [80, 80],
            "work_minutes": 25,
            "break_minutes": 5,
            # ---- v2 桌面宠物 ----
            "pet_mode": "widget",          # widget | desk：时钟挂件 / 桌面宠物
            "pet_area": "near",            # widget | near | rect | desktop
            "pet_rect": [80, 120, 900, 620],
            "pet_size": 96,
            "pet_opacity": 95,
            "pet_top": True,
            "pet_paused": False,
            "pet_hide_widget": False,
            "pet_auto_return": True,
            "pet_follow_mouse": False,
            "pet_avoid_windows": True,
            "pet_max": 3,
            "pet_ids": ["pikachu"],        # 同时在桌面的精灵
            "pet_positions": {},           # cid -> [x, y]
        },
        "player": {"coins": 120, "total_exp": 0, "selected": "pikachu"},
        "creatures": creatures,
        "tasks": [
            {"id": "study", "name": "学习", "icon": "📚", "streak": 0, "total": 0, "last_done": ""},
            {"id": "exercise", "name": "运动", "icon": "🏃", "streak": 0, "total": 0, "last_done": ""},
            {"id": "water", "name": "喝水", "icon": "💧", "streak": 0, "total": 0, "last_done": ""},
            {"id": "sleep", "name": "早睡", "icon": "🌙", "streak": 0, "total": 0, "last_done": ""},
        ],
        "focus": {"sessions": 0, "minutes": 0, "history": []},
        "dex": {"achievements": []},
        "tools": {
            "alarm": {"enabled": False, "time": "07:30", "text": "起床啦！"},
            "countdown": {"title": "", "target": ""},
            "todos": [],
        },
    }


class Storage:
    def __init__(self):
        self.path = save_path()
        self.data = self._load()
        self._migrate()

    def _load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_data()

    def _migrate(self):
        defaults = default_data()
        for key, value in defaults.items():
            if key not in self.data:
                self.data[key] = value
        for key, value in defaults["settings"].items():
            if key not in self.data["settings"]:
                self.data["settings"][key] = value
        for cid, creature in defaults["creatures"].items():
            if cid not in self.data["creatures"]:
                self.data["creatures"][cid] = creature
            else:
                for key, value in creature.items():
                    if key not in self.data["creatures"][cid]:
                        self.data["creatures"][cid][key] = value
        for key, value in defaults["tools"].items():
            if key not in self.data["tools"]:
                self.data["tools"][key] = value
        # v2：桌面宠物设置补全 + 数据规整
        s = self.data["settings"]
        if not isinstance(s.get("pet_ids"), list) or not s["pet_ids"]:
            s["pet_ids"] = [self.data["player"].get("selected", "pikachu")]
        s["pet_ids"] = [cid for cid in s["pet_ids"] if cid in self.data["creatures"]][
            :int(s.get("pet_max", 3) or 3)]
        if not isinstance(s.get("pet_positions"), dict):
            s["pet_positions"] = {}
        self.data["version"] = defaults["version"]

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    @property
    def settings(self):
        return self.data["settings"]

    @property
    def player(self):
        return self.data["player"]
