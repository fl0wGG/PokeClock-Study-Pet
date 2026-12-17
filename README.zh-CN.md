# PokeClock 精灵学习桌宠

**PokeClock 是一款免费开源的 Windows 10 / 11 桌面时钟挂件与桌宠**：透明悬浮时钟显示时间、日期和星期，一只 2D 动画精灵陪伴学习，番茄钟、任务打卡、养成进化和精灵图鉴把专注变成游戏。全部数据保存在本地，不需要联网或注册账号。

[English guide](README.md) · [GitHub 仓库](https://github.com/fl0wGG/PokeClock-Study-Pet)

> 本项目为独立非商业学习演示。Pokémon / 神奇宝贝名称及内置 Gen‑V 精灵 GIF 素材版权归 Nintendo / Game Freak / Creatures 等权利人所有。公开分发前请替换为原创形象，详见[版权与素材来源](#版权与素材来源)与[原创精灵 GIF 素材说明](docs/ORIGINAL_SPRITES.md)（含技术规格、槽位对照表、替换步骤和授权模板）。

---

## 怎样在 Windows 桌面上放一只时钟精灵？

1. 克隆仓库，执行 `python -m pip install -r requirements.txt`，再用 `python main.py` 启动。需要 Windows 10+ x64 与 Python 3.10+。
2. 桌面左上角出现一个小挂件，显示时间、日期和一只动画皮卡丘。可拖动位置；右键菜单提供打开面板、锁定位置、置顶和退出。
3. 点击精灵会冒出台词；底部「专注」直接开始 25 分钟番茄钟；「打卡」完成学习、喝水等任务。专注和打卡获得经验与金币，用于升级和进化。
4. 想要独立程序？运行 `build.bat` 生成 `dist/PokeClock.exe`（单文件，约 46 MB）；运行 `install.bat` 复制到 `%LOCALAPPDATA%\PokeClock` 并创建桌面快捷方式。

完整控制台：点击挂件「面板」、双击托盘图标，或右键挂件选择「打开面板」。

## 这只桌宠能做什么？

### 时钟挂件：看得见时间，挡不住桌面

透明置顶窗口支持调节透明度、大小、字体、字号、文字颜色、12/24 小时制以及亮/暗主题；位置自动记忆，支持开机自启和最小化到托盘。毛玻璃卡片、柔和投影与按压缩放反馈参照最新 iOS 视觉规范设计。

![浅色模式挂件](docs/widget-light.png)

### 精灵互动：23 只伙伴，三种进化阶段

内置皮卡丘、雷丘、伊布、杰尼龟、妙蛙种子、小火龙、胖丁、可达鸭、喵喵、波克比、路卡利欧、甲贺忍蛙、仙子伊布、卡比兽、耿鬼、快龙、梦幻、超梦、烈空坐、谜拟丘、喷火龙、水箭龟、妙蛙花共 23 只精灵。每只都有动画 GIF、专属配色、阶段名称和台词。点击随机互动；台词随早晨、中午、晚上、深夜、学习、休息状态变化。喂食、玩耍、清洁提升亲密度，等级 + 亲密度达标后切换进化形态。

### 专注与打卡：学习即养成

「专注」页提供番茄钟、倒计时和正计时；完成 25 分钟专注奖励 75 经验 + 50 金币。任务打卡（学习、运动、喝水、早睡或自定义）奖励 20 经验 + 15 金币，并记录连续天数。金币可解锁新精灵、喂食，并解锁专注新星、七日坚持、图鉴收藏家等成就。

![浅色模式控制台](docs/panel-light.png)
![深色模式控制台](docs/panel-dark.png)

### 图鉴与统计：看得见的进步

图鉴支持已获得/未获得筛选、名称与属性搜索、进化链查看；统计页展示近 7 天专注柱状图、连续天数、金币和成就。工具页包含闹钟、日程倒计时、待办事项和每日鼓励语。

## 操作提示

| 操作 | 效果 |
| --- | --- |
| 点击精灵 | 随机台词、亲密度 +1、弹跳动画 |
| 拖动挂件 | 移动位置并自动保存 |
| 右键挂件 | 打开面板 / 锁定 / 置顶 / 退出 |
| 底部「专注」 | 打开面板并开始番茄钟 |
| 底部「打卡」 | 打开任务页 |
| 双击托盘图标 | 显示 / 隐藏面板 |
| 完成专注或打卡 | 获得经验金币，可能升级或进化 |

## 常见问题

**离线能用吗？存档在哪里？**
可以。数据保存在本地 JSON 文件，源码运行位于项目 `data/save.json`，打包运行位于 `%APPDATA%\PokeClockWidget\save.json`。升级时请保留该文件。

**这是官方神奇宝贝产品吗？**
不是。这是独立的粉丝学习项目，与 Nintendo、Game Freak、The Pokémon Company 无关。公开发布前请替换为原创形象与名称。

**为什么精灵显示成 Emoji？**
`assets/sprites/` 下对应编号的 GIF 缺失。运行 `python download_sprites.py` 重新下载 37 个 Gen‑V 动画 GIF（约 1.5 MB）。缺失时程序自动回退，不会崩溃。

**可以换外观吗？**
打开面板 →「时钟」页 →「外观主题」，选择跟随系统、浅色或深色；挂件、菜单和托盘同步变化。同页还可调节字体、颜色、透明度和大小。

**杀毒软件报毒怎么办？**
PyInstaller 单文件程序偶有误报。可改用 onedir 模式打包，或对程序进行代码签名。

## 从源码运行

```bat
git clone https://github.com/fl0wGG/PokeClock-Study-Pet.git
cd PokeClock-Study-Pet
python -m pip install -r requirements.txt
python download_sprites.py
python main.py
```

打包请先退出开发版程序，再运行 `build.bat`。快速语法检查：`python -m compileall -q app main.py`。

## 项目结构

```
PokeClock-Study-Pet/
├── main.py                   # 程序入口：挂件 / 面板 / 托盘 / 定时器
├── app/
│   ├── widget.py             # 透明悬浮挂件：拖拽、互动、气泡
│   ├── panel.py              # 七个功能页面
│   ├── theme.py              # iOS 风格设计令牌与明暗主题
│   ├── game.py               # 经验、金币、进化、打卡、成就
│   ├── storage.py            # JSON 存档
│   ├── creatures.py          # 23 只精灵数据与台词
│   ├── tray.py               # 系统托盘
│   └── utils.py              # 路径、图标、开机自启
├── assets/sprites/           # 37 个动画 GIF
├── docs/                     # 截图与校验文件
├── download_sprites.py       # 素材下载脚本
├── build.spec / build.bat    # PyInstaller 打包
├── install.bat / run.bat     # 安装与源码启动
└── requirements.txt
```

## 后续计划

1. 用原创精灵形象替换版权素材，并重命名全部角色。
2. 接入 Open-Meteo 天气、皮肤包和随机事件。
3. 完善多段进化与每只精灵的专属动作。
4. 支持多精灵同屏和可选云同步。
5. 提供带卸载程序的签名安装包。

## 版权与素材来源

- 本项目源代码采用 [MIT License](LICENSE)。
- `assets/sprites/` 中的 GIF 来自公开仓库 [PokeAPI/sprites](https://github.com/PokeAPI/sprites) 的 Generation V black-white animated 版本，版权归原权利人所有，仅用于个人学习与本地欣赏。
- 界面依赖 PySide6（LGPLv3）与 PyInstaller。素材清单见 [CREDITS.md](CREDITS.md)。
- 若需公开发布或商业使用：请将全部精灵名称与形象替换为原创角色，或取得权利方书面授权，并同步修改 README、界面文案与图鉴。
