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
        "version": 1,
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
