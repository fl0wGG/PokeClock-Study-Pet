# 原创版精灵 GIF 素材说明 / Original Sprite Guide

> 适用版本：PokeClock Study Pet v1.0.0+
> 目标：用**完全原创**的 2D 动画精灵替换当前内置的第三方版权 GIF，使项目可以合法公开分发或商用。
> 渲染代码无需改动——只要把文件按既定编号放回 `assets/sprites/`，应用会自动加载。

---

## 1. 为什么需要原创版

当前 `assets/sprites/` 中的 37 个 GIF 来自公开仓库 [PokeAPI/sprites](https://github.com/PokeAPI/sprites) 的 Generation V black-white animated 版本，版权归 Nintendo / Game Freak / Creatures Inc. 等权利人所有。它们在本地学习、个人欣赏场景下可以使用，但**不能随公开仓库或商业产品分发**。

原创版需要同时替换两样东西：

1. **图像**：37 个 GIF 全部换成自己绘制（或获得授权）的原创角色动画；
2. **文字**：`app/creatures.py`、`README.md`、`README.zh-CN.md`、`llms.txt` 以及应用内台词中的官方角色名，换成原创名称。

只换图不换名，或只换名不换图，都仍然存在侵权风险。

---

## 2. 原创设计原则（合规红线）

| 原则 | 说明 |
| --- | --- |
| 不临摹 | 不要照着官方精灵的造型描线、填色或做"换个颜色"的改色版。 |
| 不用标志性特征组合 | 避免同时使用多官角色的专属识别点（如"黄色鼠形 + 脸颊电囊 + 闪电尾"、"棕色大耳 + 毛茸茸尾巴"等）。单个通用特征（耳朵、尾巴、翅膀）本身不侵权，组合方式才重要。 |
| 独立设定 | 每只原创角色应有自己的名称、属性、性格、台词和进化链，能自圆其说。 |
| 原创配色 | 配色可参考 `creatures.py` 里已有的 `c1`/`c2`（挂件渐变色），但整体观感应与官方角色明显不同。 |
| 保留玩法 | 等级、经验、亲密度、进化阶段、奖励数值等逻辑不用改，只换"皮"。 |
| 保留署名 | 原创素材也要写清楚作者与授权方式，见第 7 节。 |

**建议做法**：先写角色设定（名字 / 属性 / 性格 / 一句台词），再按设定画造型。这样产出的角色天然与官方形象拉开距离。

---

## 3. 技术规格（必须满足，否则显示异常）

这些数值是根据代码中实际渲染尺寸反推的：

| 项目 | 规格 | 原因 |
| --- | --- | --- |
| 格式 | GIF，动画，无限循环 | `QMovie` 播放，`widget.py` 与 `panel.py` 均按 GIF 处理 |
| 画布 | **96 × 96 px** 起步，最大 128 × 128 | 挂件绘制区 76 × 80 逻辑像素，面板缩放至 140 × 140；小于 96 在面板中会模糊 |
| 背景 | **透明**（单色透明索引） | 挂件用渐变卡片做底，白底会出现方块 |
| 构图 | 角色居中，占画布 70%–80%，底部留 4–8 px 安全边距 | 避免浮动动画时贴边、被裁切 |
| 帧数 | 8–16 帧 | 现有素材 12–64 帧；帧数过多会增加体积和 CPU 占用 |
| 帧延迟 | 80–120 ms / 帧（约 8–12 FPS） | 当前为 50–100 ms，动画看起来轻快；不要低于 50 ms |
| 调色板 | ≤ 64 色 | GIF 上限 256 色，少色更接近像素风且体积更小 |
| 文件大小 | 单文件 ≤ 200 KB，37 个合计 ≤ 6 MB | 当前共 37 个文件约 1.5 MB，打包后 exe 约 46 MB |
| 命名 | 沿用下方编号文件名，如 `25.gif` | **零代码改动**，最省事；改语义名需同步改 `sprite_id()` 与 `sprite_path()` |

---

## 4. 槽位对照表（文件名 → 精灵 → 进化阶段）

每只精灵有 3 个阶段槽位；编号重复表示多个阶段共用同一形象。表中"第三行"即终极形态。

| 原创角色（原代号） | 阶段 1 | 阶段 2 | 阶段 3 |
| --- | --- | --- | --- |
| 皮卡丘 pikachu | `25.gif` | `26.gif` | `26.gif` |
| 雷丘 raichu | `26.gif` | `26.gif` | `26.gif` |
| 伊布 eevee | `133.gif` | `196.gif` | `700.gif` |
| 杰尼龟 squirtle | `7.gif` | `8.gif` | `9.gif` |
| 妙蛙种子 bulbasaur | `1.gif` | `2.gif` | `3.gif` |
| 小火龙 charmander | `4.gif` | `5.gif` | `6.gif` |
| 胖丁 jigglypuff | `39.gif` | `40.gif` | `40.gif` |
| 可达鸭 psyduck | `54.gif` | `55.gif` | `55.gif` |
| 喵喵 meowth | `52.gif` | `53.gif` | `53.gif` |
| 波克比 togepi | `175.gif` | `176.gif` | `176.gif` |
| 路卡利欧 lucario | `448.gif` | `448.gif` | `448.gif` |
| 甲贺忍蛙 greninja | `656.gif` | `657.gif` | `658.gif` |
| 仙子伊布 sylveon | `700.gif` | `700.gif` | `700.gif` |
| 卡比兽 snorlax | `143.gif` | `143.gif` | `143.gif` |
| 耿鬼 gengar | `92.gif` | `93.gif` | `94.gif` |
| 快龙 dragonite | `147.gif` | `148.gif` | `149.gif` |
| 梦幻 mew | `151.gif` | `151.gif` | `151.gif` |
| 超梦 mewtwo | `150.gif` | `150.gif` | `150.gif` |
| 烈空坐 rayquaza | `384.gif` | `384.gif` | `384.gif` |
| 谜拟丘 mimikyu | `778.gif` | `778.gif` | `778.gif` |
| 喷火龙 charizard | `4.gif` | `5.gif` | `6.gif` |
| 水箭龟 blastoise | `7.gif` | `8.gif` | `9.gif` |
| 妙蛙花 venusaur | `1.gif` | `2.gif` | `3.gif` |

**去重后共 37 个文件**：

```
1 2 3 4 5 6 7 8 9 25 26 39 40 52 53 54 55 92 93 94
133 143 147 148 149 150 151 175 176 196 384 448
656 657 658 700 778
```

注意：喷火龙 / 小火龙共用 `4/5/6`，水箭龟 / 杰尼龟共用 `7/8/9`，妙蛙花 / 妙蛙种子共用 `1/2/3`。原创版若要让"进化终点"与"初始形态"看起来不同，需要拆成不同编号并修改 `SPRITE_IDS`（见第 5.3 节）。

---

## 5. 制作与替换流程

### 5.1 制作工具

| 工具 | 特点 | 适合 |
| --- | --- | --- |
| [Aseprite](https://www.aseprite.org/) | 专业像素动画，洋葱皮、时间轴、导出 GIF | 认真做原创素材 |
| [Piskel](https://www.piskelapp.com/) | 免费网页版，无需安装 | 快速上手 |
| [Photopea](https://www.photopea.com/) | 免费网页版 Photoshop 替代 | 矢量/手绘风格 |
| [Krita](https://krita.org/) | 免费开源，动画工作区 | 手绘动画 |
| [Pillow](https://python-pillow.org/) | Python 库，可脚本化批量导出 | 批量生成/校验 |

### 5.2 制作步骤

1. **写设定**：给每只角色起原创名，定属性、性格、台词（不要沿用官方名字和台词）。
2. **画三阶段**：幼年期圆润简单 → 成长期增加特征 → 终极期体型更大、细节更多。同一进化链保留 1–2 个"家族母题"（如耳形、花纹），但不要照搬官方。
3. **做动画**：8–16 帧循环动作，如眨眼、摆尾、上下浮动、发光。保持帧间位移平滑。
4. **导出透明 GIF**：把背景设为透明索引色，关闭白色/棋盘格背景。
5. **按编号命名**：覆盖到 `assets/sprites/<编号>.gif`（编号见表）。
6. **本地验证**：`python main.py` 启动后查看挂件与「养成」页，确认动画与透明背景正常。
7. **重新打包**：关闭正在运行的应用，执行 `build.bat`，生成新的 `dist/PokeClock.exe`。

### 5.3 可选：改文件名与角色名

若想用语义化文件名（如 `sparkmouse_1.gif`）：

- 修改 `app/creatures.py` 的 `SPRITE_IDS`，把编号改成字符串名；
- 修改 `app/utils.py` 的 `sprite_path()`，把 `"%d.gif" % pid` 改为 `"%s.gif" % pid`；
- 同步修改 `download_sprites.py`（或删除它，原创版不再需要下载脚本）。

改角色名则涉及：

- `app/creatures.py` 中的 `name`、`en`、`emojis`、`quirk`、`clicks`、`stage_name()`；
- `README.md`、`README.zh-CN.md`、`llms.txt` 中的角色列表与 FAQ；
- `download_sprites.py` 的 `SPRITE_IDS` 引用（如保留该脚本）。

> 最省事的路径：**保留编号文件名 + 只改角色显示名**。渲染代码和存档结构都不用动，老存档中的 `selected` 字段仍指向原 `id`。

---

## 6. 验收清单

替换完成后逐项检查：

- [ ] 37 个 GIF 全部到位，无遗漏（用第 6.1 节脚本校验）
- [ ] 透明背景正确，浅色/深色主题下均无白底方块
- [ ] 动画循环流畅，无跳帧、无残影
- [ ] 挂件与养成页显示清晰，无裁切
- [ ] 三阶段进化时形象确实变化（至少在阶段 1 与阶段 3 之间有明显差异）
- [ ] 所有官方角色名、台词、属性组合已从代码与文档中清除
- [ ] `CREDITS.md` 已改写为原创素材署名
- [ ] 重新打包的 exe 启动正常，归档内含新 GIF
- [ ] 全文搜索 `Pikachu` / `皮卡丘` / `Pokemon` / `Pokémon` / `PokeAPI` 确认无遗漏

### 6.1 一键校验脚本（可选）

把下面代码保存为 `tools/check_sprites.py`，在 `poke_clock/` 目录运行：

```python
import os
from PIL import Image, ImageSequence
from app.creatures import SPRITE_IDS

ids = sorted({i for group in SPRITE_IDS.values() for i in group})
missing, bad = [], []
for pid in ids:
    path = os.path.join("assets", "sprites", "%d.gif" % pid)
    if not os.path.exists(path):
        missing.append(pid)
        continue
    with Image.open(path) as im:
        frames = len(list(ImageSequence.Iterator(im)))
        if im.width < 96 or im.height < 96 or frames < 8:
            bad.append((pid, im.size, frames))
print("missing:", missing)
print("undersized or too-few-frames:", bad)
print("OK" if not missing and not bad else "FIX ABOVE ISSUES")
```

---

## 7. 授权与署名模板

原创素材完成后，把 `CREDITS.md` 的 Artwork 段落替换为（二选一）：

**完全开放（CC0）**

```markdown
## Artwork

- `assets/sprites/*.gif` — 37 original animated sprites created for this project by
  <作者名>, released under CC0 1.0 Universal (public domain dedication).
  No third-party character artwork is bundled.
- Emoji fallback — rendered by the Windows system font "Segoe UI Emoji".
```

**保留署名（CC BY 4.0）**

```markdown
## Artwork

- `assets/sprites/*.gif` — 37 original animated sprites by <作者名> (<年份>),
  licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  You may reuse them with attribution to <作者名> and a link to this repository.
- Emoji fallback — rendered by the Windows system font "Segoe UI Emoji".
```

同时更新：

- `README.md` 首屏 Legal note 与末尾 Copyright and credits；
- `README.zh-CN.md` 开头提示与末尾版权段落；
- `llms.txt` 中的素材来源条目；
- GitHub 仓库描述和 topics（如去掉 `pokemon`，改用 `original-character`、`desktop-pet` 等）。

> 使用 AI 生成工具绘制时，先确认工具的服务条款允许商用，并人工检查生成结果没有过度接近官方形象。

---

## 8. FAQ

**Q：能不能只换图，保留"皮卡丘"等名字？**
A：不建议。角色名是商标，保留仍有风险。要一次换干净。

**Q：能不能用官方角色的配色？**
A：单一颜色不侵权，但"配色 + 造型 + 名字"的整体识别性才是关键。建议整体观感明显不同。

**Q：为什么文件名还是数字？看起来很奇怪。**
A：数字是内部槽位 ID，用户看不到。保留它可以做到零代码改动、老存档兼容。想要语义名见第 5.3 节。

**Q：能不能只替换部分 GIF？**
A：技术上可以，未替换的槽位会回退到原素材。但只要有一个官方形象残留，就不算合规的原创版。

**Q：原创版还需要 `download_sprites.py` 吗？**
A：不需要。可以从仓库删除它，避免用户误以为还要下载第三方素材。

**Q：素材我自己画，代码还需要改吗？**
A：不需要。只要按编号放好文件、重新打包即可。改角色名才需要动 `creatures.py` 与文档。
