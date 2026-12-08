# 我的视觉参考库

一个**从零新建**的库：把 `yang0/handraw-style`（小林漫画那套）和 awesome 开源仓库的内容拉进来，重新编号、重新分类，揉成一套自己的库。

不是原库的副本，也不是在旧骨架上打补丁。上游文件只放在 `_vendor/` 本地只读，已 gitignore，不会进你的仓库；进入 `catalog/entries.csv` 的 588 条都是重新编号、重新分类后的版本。

## 数据规模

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
├─ SKILL.md                 # 给 AI 的调用规则
├─ GALLERY.md               # 588 条完整目录，按 A～I 分组
├─ catalog/
│  └─ entries.csv           # 唯一数据源
├─ references/
│  ├─ TAXONOMY.md           # 融合分类规则
│  └─ entries.json          # 机器索引
├─ scripts/build.py         # 校验 + 生成三个生成物
├─ gallery/index.html       # 离线检索页，双击即可打开
├─ assets/                  # 参考图，按编号命名
├─ _vendor/                 # 上游只读，gitignore
└─ LICENSE.md               # 署名与协议
```

## 怎么用

装成 Skill 后，报编号或类目即可：

```text
V-185，主题：一只猫在窗台晒太阳
```

或者按类目找：

```text
从 E 类国潮文化与传统里挑一个风格，主题：中秋礼盒
```

AI 会按 `SKILL.md` 输出中英双语提示词，并给出上游原编号供你核对。

想自己翻库，直接双击 `gallery/index.html`：支持按 A～I 类目切换、搜编号/名称/提示词/上游原编号，离线可用。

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

1. 编辑 `catalog/entries.csv`，新增行用 `V-589` 起；
2. 参考图放进 `assets/`，文件名用编号，如 `V-589.png`；
3. 跑 `python scripts/build.py --check` 只校验，或 `python scripts/build.py` 校验并重建 `GALLERY.md`、`entries.json`、`gallery/index.html`；
4. 提交 Git。

校验会检查编号连续且不重复、类目 A～I 与名称一致、来源与原编号齐全、中英提示词不双空。

`_vendor/` 永远只读，不要手改，也不要提交。

## 来源与署名

仓库自身的许可证是 `LICENSE`（MIT）；`LICENSE.md` 只记录上游条目的署名与协议，两者不冲突。

- `yang0/handraw-style`（MIT + 署名要求）— 风格、版式、色彩
- `EvoLinkAI/awesome-gpt-image-2-API-and-Prompts`（CC0）— 电商与广告案例
- `buluslan/gpt-image2-ecommerce`（MIT）— 平台合规与主图场景
- `freestylefly/awesome-gpt-image-2`（MIT）— 分段写法参考

详见 [`LICENSE.md`](LICENSE.md)。
