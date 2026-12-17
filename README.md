# PokeClock Study Pet · 精灵学习桌宠

**PokeClock Study Pet is a free, open-source Pokémon-themed desktop clock widget and virtual pet for Windows 10 and 11.** A floating clock sits on your desktop, a 2D animated creature lives inside it, and a Pomodoro focus timer, habit check-ins, evolution and a Pokédex turn studying into a game. [阅读中文指南](README.zh-CN.md)

**精灵学习桌宠**是一款开源的 Windows 桌面时钟挂件：悬浮时钟 + 2D 动画精灵 + 番茄钟 + 任务打卡 + 养成进化 + 精灵图鉴。所有数据保存在本地，无需联网、无需账号。

[Download for Windows x64](https://github.com/fl0wGG/PokeClock-Study-Pet/releases/download/v1.0.0/PokeClock.exe) · [Build from source](#build-from-source) · [fl0wGG/PokeClock-Study-Pet](https://github.com/fl0wGG/PokeClock-Study-Pet)

> **Legal note:** This project is an independent, non-commercial learning demo. Pokémon names and the bundled Gen‑V sprite GIFs are copyrighted by Nintendo / Game Freak / Creatures Inc. Replace `assets/sprites/` with original art before any public or commercial distribution. See [Copyright and credits](#copyright-and-credits) and the [Original Sprite Guide](docs/ORIGINAL_SPRITES.md) for the full replacement spec, sprite-slot table and licence templates.

---

## How do I get a Pokémon clock on my Windows desktop?

1. Download the [PokeClock.exe](https://github.com/fl0wGG/PokeClock-Study-Pet/releases/download/v1.0.0/PokeClock.exe) executable. It runs directly on Windows 10/11 x64 without administrator rights. To install it locally with a desktop shortcut, run `install.bat` from the source tree.
2. Start **PokeClock**. A small translucent widget appears at the top-left of your desktop showing the time, date and an animated Pikachu. Drag it anywhere; right-click for **Open panel**, **Lock position**, **Always on top** and **Quit**.
3. Click the creature to hear a line; click **Focus** in the widget to start a 25-minute Pomodoro; click **Check-in** to complete a study or water habit. Focus sessions and check-ins award EXP and coins, which level up and evolve your partner.
4. To build from source: `python -m pip install -r requirements.txt` then `python main.py`. Run `build.bat` to produce your own `dist/PokeClock.exe`.

For the full control center, click **面板 / Panel** in the widget, double-click the tray icon, or right-click the widget and choose **Open panel**.

## What can I do with the desk pet?

### Keep time without covering your desktop

The widget uses a transparent always-on-top window with adjustable **opacity, scale, font, text color, 12/24-hour clock** and light/dark appearance. It remembers its position, supports auto-start at login, and minimizes to the system tray. A subtle glass card, soft shadow and springy press feedback follow current iOS design conventions.

[![PokeClock floating widget in light and dark mode](docs/widget-light.png)](docs/widget-light.png)

### Play with your creature

Twenty-three creatures are available: Pikachu, Raichu, Eevee, Squirtle, Bulbasaur, Charmander, Jigglypuff, Psyduck, Meowth, Togepi, Lucario, Greninja, Sylveon, Snorlax, Gengar, Dragonite, Mew, Mewtwo, Rayquaza, Mimikyu, Charizard, Blastoise and Venusaur. Each has 2D animated GIF art, a color scheme, stage names and its own lines. Click it for a random reaction; its dialogue changes with morning, noon, evening, late night, study and rest states. Feeding, playing and cleaning raise affinity; level plus affinity unlocks three evolution stages with new sprites.

### Focus, check in, evolve

The **Focus** page offers a Pomodoro timer, a countdown and a stopwatch. A completed 25-minute session grants **75 EXP and 50 coins**. Habit check-ins (study, exercise, water, early sleep, or your own tasks) grant **20 EXP and 15 coins** and track consecutive days. **All creatures are available from the start — no coins needed to choose a partner.** Spend coins on feeding and other raising actions, and complete achievements such as Focus Rookie, Seven-Day Streak and Pokédex Collector.

### Let creatures roam your desktop (v2)

Switch from the floating clock to **Desktop Pet Mode** with one click. Creatures leave the widget and walk around your desktop: idle, walk, rest, play, sleep, follow your cursor, return near the widget, or celebrate when you finish a focus session or check-in. Choose activity bounds — **widget only / near the widget / a custom rectangle / the whole desktop** — and adjust size, opacity, top-most, auto-return and the number of simultaneous pets (1–8). Pets are mouse-transparent by default: clicks pass straight through to whatever is underneath, and only the creature's body reacts to hover and clicks. Right-click a pet for a quick menu, or drag it to a new spot. Creatures in study mode reduce their wandering while you focus. Everything — partner, positions, bounds, size and mode — is saved locally and restored on restart.

See the [v2 iteration notes](docs/ITERATION_V2.md) for the full feature list, data model and implementation details.

[![PokeClock control panel with iOS-style light theme](docs/panel-light.png)](docs/panel-light.png)
[![PokeClock control panel in dark theme](docs/panel-dark.png)](docs/panel-dark.png)

### Browse the Pokédex and your study stats

Search and filter caught and uncaught creatures, inspect evolution chains, and review a seven-day focus bar chart, streak counts, coins and achievements. Utility tools include an alarm, schedule countdown, to-do list and a daily encouragement line.

## Interface and controls

| Action | Result |
| --- | --- |
| Click the creature | Random line, +1 affinity, bouncing animation |
| Drag the widget | Move it; position is saved automatically |
| Right-click the widget | Open panel / lock / always on top / quit |
| Widget **Focus** button | Open the panel and start a Pomodoro |
| Widget **Check-in** button | Open the habit task page |
| Double-click the tray icon | Show or hide the panel |
| Finish focus or check-in | Earn EXP and coins; possible level-up or evolution |

## Frequently asked questions

**Does PokeClock work offline? Where is my progress saved?**

Yes. It uses a local JSON file and never contacts a server. Source runs store `data/save.json` beside the code; the packaged exe stores `%APPDATA%\PokeClockWidget\save.json`. Keep that file when upgrading.

**Is this an official Pokémon product?**

No. It is an independent fan-made learning project and is not affiliated with Nintendo, Game Freak or The Pokémon Company. For public release, swap in original creature art and names.

**Why does the widget show an Emoji instead of an animated sprite?**

The corresponding GIF in `assets/sprites/` is missing. Run `python download_sprites.py` to re-download all 37 Gen‑V animated GIFs (~1.5 MB). The app falls back to Emoji automatically so it never crashes.

**Can I change the look and feel?**

Open the panel → **时钟 / Clock** tab → **外观主题 / Appearance** and choose **Follow system**, **Light** or **Dark**. The widget, menus and tray follow the same theme. Font, color, opacity and size are on the same page.

**Why does my antivirus flag the exe?**

PyInstaller single-file executables are sometimes flagged heuristically. Build with `onedir` mode or sign the binary for distribution.

## Downloads and verification

The Windows executable is published on the [Releases page](https://github.com/fl0wGG/PokeClock-Study-Pet/releases). The SHA-256 checksum of the local build is listed in [docs/SHA256SUMS.txt](docs/SHA256SUMS.txt). To verify the download:

```powershell
Get-FileHash .\PokeClock.exe -Algorithm SHA256
```

## Build from source

Requirements: Windows 10+ x64, Python 3.10+ and internet access for the first dependency install.

```bat
git clone https://github.com/fl0wGG/PokeClock-Study-Pet.git
cd PokeClock-Study-Pet
python -m pip install -r requirements.txt
python download_sprites.py
python main.py
```

Run `build.bat` to package; quit the development app first. `python -m compileall -q app main.py` performs a quick syntax check.

- [`main.py`](main.py) — application entry, widget/panel/tray wiring and timers.
- [`app/widget.py`](app/widget.py) — transparent floating clock, drag, interaction and bubbles.
- [`app/panel.py`](app/panel.py) — seven pages: clock, focus, tasks, Pokédex, raising, stats, tools.
- [`app/theme.py`](app/theme.py) — iOS-style design tokens, light/dark QSS and animation helpers.
- [`app/game.py`](app/game.py), [`app/storage.py`](app/storage.py) — EXP, coins, evolution, streaks and JSON save.
- [`app/creatures.py`](app/creatures.py) — 23 creature definitions, evolution stages and dialogue.

See [README.zh-CN.md](README.zh-CN.md) for the Chinese guide and [CREDITS.md](CREDITS.md) for asset provenance.

## Roadmap

1. Replace copyrighted sprites with original creature art and rename all characters.
2. Add weather via Open-Meteo, skin packs and random in-app events.
3. Complete multi-stage evolution with unique actions per creature.
4. Support multiple pets on screen and optional cloud sync.
5. Ship a signed NSIS installer with an uninstaller.

## Copyright and credits

PokeClock's source code is released under the [MIT License](LICENSE). Bundled sprite GIFs come from the public [PokeAPI/sprites](https://github.com/PokeAPI/sprites) repository (Generation V, black-white animated) and remain the property of their respective rights holders; they are included for personal study only. The interface uses PySide6 (LGPLv3) and PyInstaller. See [CREDITS.md](CREDITS.md) for details.
