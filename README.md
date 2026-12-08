# 我的视觉参考库

一个**从零新建**的库：把 `yang0/handraw-style`（小林漫画那套）和 awesome 开源仓库的内容拉进来，重新编号、重新分类，揉成一套自己的库。

不是原库的副本，也不是在旧骨架上打补丁。上游文件只放在 `_vendor/` 本地只读，已 gitignore，不会进你的仓库。

库分两层：**调用层**是你的四分类（BS/FG/PP/YM），负责真正出图；**检索层**是融合目录 `V-001`～`V-588`，负责找灵感。两层互不改写，详细规则见 [`SKILL.md`](SKILL.md)。

## 两层结构

| 层 | 分类 | 库码 | 数据源 | 现存条目 |
| :--- | :--- | :--- | :--- | ---: |
| 调用层 | 版式结构库 | `BS` | `catalog/layouts.csv` | 151 |
| 调用层 | 风格质感库 | `FG` | `catalog/styles.csv` | 376 |
| 调用层 | 品牌资产库 | `PP` | `catalog/colors.csv` | 40 |
| 调用层 | 运营场景模板库 | `YM` | `catalog/templates.csv` | 21 |
| 检索层 | 融合目录 A～I | `V` | `catalog/entries.csv` | 588 |

品牌资产库目前只有 36 个标准色 + 4 条 draft 占位（产品多角度、人物形象、品牌字体、卖点图标）。真实产品精修图、LOGO、固定人物形象需要你提供后归档进去，Skill 会明确提示"需用真实素材垫图"，不会假装库里有。

## 数据规模（检索层）

| 类目 | 名称 | 条目 |
| :--- | :--- | ---: |
| A | 社论幽默与讽刺 | 41 |
| B | 绘本叙事与故事 | 137 |
| C | 平面海报与传播 | 64 |
| D | 动漫角色与 IP | 82 |
| E | 国潮文化与传统 | 68 |
| F | 手工材质与立体 | 64 |
| G | 写实商业摄影 | 52 |
| H | 信息图与版式 | 40 |
| I | 色彩基调与配色 | 40 |

共 **588** 条，编号 `V-001`～`V-588`。分类规则见 [`references/TAXONOMY.md`](references/TAXONOMY.md)，完整目录见 [`GALLERY.md`](GALLERY.md)。

## 一条记录长什么样

| 字段 | 作用 |
| :--- | :--- |
| `id` | 你的编号，稳定不复用 |
| `fused_category` | 融合类目 A～I |
| `style_family` | 小林风格族 FA～FI |
| `layout_family` | 小林版式族 SC/IG/SB/IP/EC |
| `scenario_family` | awesome 场景族 |
| `original_id` | 上游原编号，如 `FE-060`、`SC-008`、`C-15` |
| `source` | 来自哪份上游文件 |

三个来源维度都保留，所以既能按 A～I 找灵感，也能按上游分类交叉筛。

## 仓库结构

```text
my-visual-library/
├─ README.md
├─ SKILL.md                 # 给 AI 的调用规则：模式 A / B+C + 四库调用
├─ METHOD.md                # 库的设计方法
├─ GALLERY.md               # 检索层：588 条完整目录，按 A～I 分组
├─ INDEX.md                 # 调用层：四库总索引
├─ STYLES.md / LAYOUTS.md / COLORS.md / TEMPLATES.md   # 四库图鉴，生成物
├─ catalog/
│  ├─ entries.csv           # 检索层唯一数据源
│  ├─ styles.csv            # 风格质感库 FG
│  ├─ layouts.csv           # 版式结构库 BS
│  ├─ colors.csv            # 品牌资产库 PP
│  ├─ templates.csv         # 运营场景模板库 YM
│  └─ schema.md             # 字段规范
├─ references/
│  ├─ TAXONOMY.md           # 融合分类规则
│  ├─ entries.json          # 检索层机器索引
│  └─ {styles,layouts,colors,templates}.json
├─ scripts/
│  ├─ build.py              # 检索层校验 + 生成
│  └─ build_catalog.py      # 调用层校验 + 生成
├─ gallery/index.html       # 离线检索页，双击即可打开
├─ assets/                  # 参考图，按编号命名
├─ _vendor/                 # 上游只读，gitignore
└─ LICENSE.md               # 署名与协议
```

## 怎么用

装成 Skill 后，三条入口：

**模式 A · 专业反推**（给懂设计的人）

```text
反推这张图，只反推光影和产品质感
```

输出全维度或局部反推表 + 完整中英双语提示词，满意的可以说"更新参考库"归档。

**模式 B+C · 一站式**（全角色可用）

```text
一站式做一张母婴洗衣液平销主图，走参考库出 3 套方案
```

先采集六项信息（产品 / 品牌 / 目标人群 / 投放场景 / 卖点文案 / 视觉方向），并确认是否垫图；再从四库里出 3 套差异化策划，你只回复序号。定稿后必须你说"生成"才出图，交付时附七分区评审表，改动按"分区 + 要求"定位。

**检索层 · 找灵感**

```text
V-185，主题：一只猫在窗台晒太阳
从 E 类国潮文化与传统里挑一个风格，主题：中秋礼盒
```

AI 会按 `SKILL.md` 输出中英双语提示词，并给出上游原编号供你核对。

想自己翻库，直接双击 `gallery/index.html`：支持按 A～I 类目切换、搜编号/名称/提示词/上游原编号，离线可用。四库图鉴在 `INDEX.md` 里逐个链接。

## 参考图

目前 4 条有本地参考图，文件名即编号，可直接丢给支持参考图的模型锁画风：

| 编号 | 风格 | 文件 |
| :--- | :--- | :--- |
| V-373 | 松弛钢笔速写 | `assets/V-373.png` |
| V-374 | 彩色蜡笔涂鸦 | `assets/V-374.png` |
| V-375 | 克莱因蓝极简海报 | `assets/V-375.png` |
| V-376 | 自然光胶片人像 | `assets/V-376.png` |

其余条目暂无参考图，`GALLERY.md` 与检索页里都标成"—"，不会假装存在。

## 怎么改

1. 判断归档到哪层：四库走 `catalog/{styles,layouts,colors,templates}.csv`，检索层走 `catalog/entries.csv`；
2. 新编号取该类最大值 +1：`BS-152`、`FG-377`、`PP-041`、`YM-021`、`V-589`；已发布编号不复用；
3. 参考图放进 `assets/`，文件名用编号，如 `V-589.png`；
4. 两个脚本都跑一遍：`python scripts/build.py` 和 `python scripts/build_catalog.py`，加 `--check` 可只校验；
5. 确认无误后提交 Git。

校验会检查编号格式与重复、必填字段、状态值、色值、画幅比例、参考图是否存在；检索层还会检查编号连续、类目 A～I 与名称一致、来源与原编号齐全。

`_vendor/` 永远只读，不要手改，也不要提交。

## 来源与署名

仓库自身的许可证是 `LICENSE`（MIT）；`LICENSE.md` 只记录上游条目的署名与协议，两者不冲突。

- `yang0/handraw-style`（MIT + 署名要求）— 风格、版式、色彩
- `EvoLinkAI/awesome-gpt-image-2-API-and-Prompts`（CC0）— 电商与广告案例
- `buluslan/gpt-image2-ecommerce`（MIT）— 平台合规与主图场景
- `freestylefly/awesome-gpt-image-2`（MIT）— 分段写法参考

详见 [`LICENSE.md`](LICENSE.md)。
