# -*- coding: utf-8 -*-
"""下载 2D 动画精灵素材（Gen-V 黑白版 animated GIF）。

源：PokeAPI/sprites 公开仓库（Nintendo / Game Freak 版权素材，仅限个人/学习用途）。
运行：python download_sprites.py
"""
import os
import urllib.request

from app.creatures import SPRITE_IDS

BASE = ("https://raw.githubusercontent.com/PokeAPI/sprites/master/"
        "sprites/pokemon/versions/generation-v/black-white/animated/{}.gif")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sprites")
os.makedirs(OUT, exist_ok=True)

ids = sorted({i for group in SPRITE_IDS.values() for i in group})
print("需要下载 %d 个独立 GIF" % len(ids))
ok = 0
for pid in ids:
    path = os.path.join(OUT, "%d.gif" % pid)
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        ok += 1
        continue
    try:
        urllib.request.urlretrieve(BASE.format(pid), path)
        size = os.path.getsize(path)
        if size < 1000:
            raise ValueError("文件过小: %d" % size)
        ok += 1
        print("OK  %d.gif  %d bytes" % (pid, size))
    except Exception as exc:
        print("FAIL %d.gif  %s" % (pid, exc))
print("完成：%d / %d" % (ok, len(ids)))
