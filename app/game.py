# -*- coding: utf-8 -*-
"""养成/奖励规则层：经验、金币、升级、进化、打卡、成就。"""
import datetime
import random

from .creatures import CREATURE_MAP, ENCOURAGEMENTS, stage_name
from .storage import today_str


def exp_needed(level):
    """升到下一级所需经验。"""
    return 80 + int(level) * 40


def add_exp(data, cid, amount):
    state = data["creatures"].get(cid)
    if state is None:
        return 0
    state["exp"] += int(amount)
    data["player"]["total_exp"] += int(amount)
    levels = 0
    while state["exp"] >= exp_needed(state["level"]):
        state["exp"] -= exp_needed(state["level"])
        state["level"] += 1
        levels += 1
    return levels


def add_coins(data, amount):
    data["player"]["coins"] += int(amount)
    return data["player"]["coins"]


def spend_coins(data, amount):
    if data["player"]["coins"] < int(amount):
        return False
    data["player"]["coins"] -= int(amount)
    return True


def complete_focus(data, minutes, mode="pomodoro"):
    """完成一次专注，返回 (经验, 金币)。"""
    minutes = max(1, int(minutes))
    exp = max(5, minutes * 3)
    coins = max(3, minutes * 2)
    cid = data["player"]["selected"]
    lv = add_exp(data, cid, exp)
    add_coins(data, coins)
    focus = data["focus"]
    focus["sessions"] += 1
    focus["minutes"] += minutes
    focus["history"].append({"date": today_str(), "minutes": minutes, "mode": mode})
    if len(focus["history"]) > 500:
        focus["history"] = focus["history"][-500:]
    check_achievements(data)
    return exp + lv * 10, coins + lv * 5


def complete_task(data, task_id):
    """完成任务打卡，返回 (经验, 金币, 连续天数) 或 None（今天已完成）。"""
    task = next((t for t in data["tasks"] if t["id"] == task_id), None)
    if task is None:
        return None
    today = today_str()
    if task.get("last_done") == today:
        return None
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    task["streak"] = (task.get("streak", 0) + 1) if task.get("last_done") == yesterday else 1
    task["last_done"] = today
    task["total"] = task.get("total", 0) + 1
    cid = data["player"]["selected"]
    lv = add_exp(data, cid, 20)
    add_coins(data, 15)
    check_achievements(data)
    return 20 + lv * 10, 15 + lv * 5, task["streak"]


def feed(data, cid):
    if not spend_coins(data, 10):
        return False, 0
    state = data["creatures"][cid]
    state["feed"] += 1
    state["affinity"] = min(100, state["affinity"] + 6)
    state["clean"] = max(0, state["clean"] - 3)
    levels = add_exp(data, cid, 12)
    return True, levels


def play(data, cid):
    state = data["creatures"][cid]
    state["play"] += 1
    state["affinity"] = min(100, state["affinity"] + 4)
    state["clean"] = max(0, state["clean"] - 5)
    levels = add_exp(data, cid, 8)
    return True, levels


def clean(data, cid):
    state = data["creatures"][cid]
    state["clean"] = 100
    state["affinity"] = min(100, state["affinity"] + 2)
    levels = add_exp(data, cid, 5)
    return True, levels


def check_evolution(data, cid):
    """满足条件则进化，返回新阶段号或 None。"""
    c = CREATURE_MAP[cid]
    state = data["creatures"][cid]
    target = int(state["stage"]) + 1
    if target > len(c["emojis"]):
        return None
    idx = target - 2
    if state["level"] >= c["evolve_levels"][idx] and state["affinity"] >= c["evolve_affinity"][idx]:
        state["stage"] = target
        state["affinity"] = min(100, state["affinity"] + 5)
        unlock(data, cid)
        award(data, "evolve1", "初次进化")
        return target
    return None


def unlock(data, cid):
    """选中即获得，填充图鉴。"""
    data["creatures"][cid]["obtained"] = True


def award(data, aid, name):
    if aid not in data["dex"]["achievements"]:
        data["dex"]["achievements"].append(aid)
        return True
    return False


def check_achievements(data):
    created = []
    if data["focus"]["sessions"] >= 1:
        created.append(("first_focus", "专注新星"))
    if data["focus"]["sessions"] >= 10:
        created.append(("focus10", "专注达人"))
    if any(t.get("streak", 0) >= 7 for t in data["tasks"]):
        created.append(("streak7", "七日坚持"))
    if data["player"]["coins"] >= 500:
        created.append(("coin500", "小小富翁"))
    if sum(1 for v in data["creatures"].values() if v.get("obtained")) >= 10:
        created.append(("dex10", "图鉴 collector"))
    new = []
    for aid, name in created:
        if award(data, aid, name):
            new.append(name)
    return new


def encouragement():
    return random.choice(ENCOURAGEMENTS)
