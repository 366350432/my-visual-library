<p align="center">
  <strong>中文</strong> | <a href="README_en.md">English</a>
</p>

# 我的视觉参考库（My Visual Library）

> **不会描述画风？排不好构图？不知道怎么把母婴快消产品拍得像大牌？报个编号，或让我出三套方案给你选。**

这是一个**从零新建**的个人库：把 `yang0/handraw-style`（小林漫画那套）和 awesome 开源仓库的内容拉进来，重新编号、重新分类，再接上你自己的模式 A / B+C 工作流，揉成一套能真正出图的库。

不是原库的副本，也不是在旧骨架上打补丁。上游原始文件在 `_vendor/`（本地只读，已 gitignore）；筛出来的提示词原文放进 `prompts/`（随仓库走），参考图按你的编号放进 `images/`（随仓库走）。

## 核心解决的问题

| 创作痛点 | 本库的解决方案 |
| :--- | :--- |
| 画风描述模糊，每次生成都漂移 | **376 个风格编号 + 9 个融合类目**：从 FA～FI 到 A～I，告别"可爱一点、高级一点"的玄学描述。 |
| 版式构图单调，排不好社媒长图 | **151 个版式编号**：社媒卡、信息图、漫画分镜、IP 设计、电商图，先定骨架再画。 |
| 产品画错、人物脸崩、配色跑偏 | **品牌资产库 + 582 张参考图**：真实素材垫图优先，品牌色按硬约束处理。 |
| 套模板还得从零构思 | **21 套运营模板**：白底合规基线、电商主图、广告创意，换产品换文案就能用。 |
| 看到好图不知道怎么拆成提示词 | **模式 A 专业反推**：九维拆解，支持只反推光影/构图/质感。 |
| 一站式出图不知道选什么 | **模式 B+C**：六项采集 → 三套差异化方案 → 你只回序号 → 说"生成"才出图。 |
| 想抄现成好案例，还得翻三个 GitHub 仓库 | **1431 条 awesome 案例**：EvoLinkAI 七类 + freestylefly 14 类，图与配套提示词按类别码好，报类别就行。 |
| 改图牵一发动全身 | **七分区评审表**：改动按"分区 + 要求"定位，不破坏已通过的部分。 |

## 效果预览

| 松弛钢笔速写 `V-373` | 彩色蜡笔 `V-374` | 克莱因蓝海报 `V-375` | 胶片人像 `V-376` |
| :---: | :---: | :---: | :---: |
| <img src="images/V-373.png" width="180" alt="V-373"> | <img src="images/V-374.png" width="180" alt="V-374"> | <img src="images/V-375.png" width="180" alt="V-375"> | <img src="images/V-376.png" width="180" alt="V-376"> |

| 风格 `FG-001` Gemma Correll | 模板 `YM-018` Pastel Jellyfish Poster |
| :---: | :---: |
| <img src="images/styles/FG-001.webp" width="220" alt="FG-001"> | <img src="images/templates/YM-018.jpg" width="220" alt="YM-018"> |

以上图片都在仓库 `images/` 目录里，GitHub 上可直接点开。全库共 **2123 张图**（小林系 693 + awesome 案例 1430），路径规则见 [`MANIFEST.md`](MANIFEST.md)。

## 三层结构

| 层 | 分类 | 库码 | 数据源 | 条目 | 参考图 |
| :--- | :--- | :--- | :--- | ---: | ---: |
| 调用层 | 版式结构库 | `BS` | `catalog/layouts.csv` | 151 | 150 |
| 调用层 | 风格质感库 | `FG` | `catalog/styles.csv` | 376 | 376 |
| 调用层 | 品牌资产库 | `PP` | `catalog/colors.csv` | 40 | 36 |
| 调用层 | 运营场景模板库 | `YM` | `catalog/templates.csv` | 21 | 20 |
| 检索层 | 融合目录 A～I | `V` | `catalog/entries.csv` | 588 | 582 |
| 案例层 | awesome 案例（7 类 + 14 类） | `EV` / `FS` / `BL` | `catalog/awesome_cases.csv` | 1431 | 1430 |

品牌资产库目前只有 36 个标准色 + 4 条 draft 占位（产品多角度、人物形象、品牌字体、卖点图标）。真实产品精修图、LOGO、固定人物形象需要你提供后归档进去——Skill 会明确提示"需用真实素材垫图"，不会假装库里有。

## 安装

把仓库地址发给 AI：

```text
帮我安装这个 Skill：https://github.com/366350432/my-visual-library
```

安装后**根目录必须保持完整**：`images/`、`prompts/`、`catalog/` 要和 `SKILL.md` 待在一起，不要只拷贝单个 Markdown 文件。

## 怎么用

**模式 A · 专业反推**（给懂设计的人）

```text
反推这张图，只反推光影和产品质感
```

输出九维反推表 + 完整中英双语提示词，满意的可以说"更新参考库"归档。

**模式 B+C · 一站式**（全角色可用）

```text
一站式做一张母婴洗衣液平销主图，走参考库出 3 套方案
```

先采集六项信息（产品 / 品牌 / 目标人群 / 投放场景 / 卖点文案 / 视觉方向），并确认是否垫图；再从四库里出 3 套差异化策划，你只回复序号。定稿后必须你说"生成"才出图，交付时附七分区评审表。

**检索层 · 找灵感**

```text
V-185，主题：一只猫在窗台晒太阳
从 E 类国潮文化与传统里挑一个风格，主题：中秋礼盒
```

**案例层 · 抄现成好案例**

```text
从 awesome 的「海报与传播」里挑 3 个案例，主题：母婴新品
EV-0001，把它的提示词改成我的产品
给我 freestylefly 里 Products & E-commerce 的案例
```

1431 条按来源 + 类别归档，其中 **1425 条含提示词全文**（6 条上游本身未提供）。打开 `gallery/awesome.html` 点开任意卡片即可查看全文并**一键复制**，卡片上也直接显示提示词摘要。详见 [`AWESOME_GALLERY.md`](AWESOME_GALLERY.md)。

## 本地画廊怎么看

先说明一件事：**GitHub 网页不会执行 `gallery/*.html`**。你点开只会看到 HTML 源码，图片也不会渲染——这不是图没上传，是 GitHub 的 blob 页面本来就不跑网页。

仓库里实际有 **2123 张图**，都在 `images/`，在 GitHub 上直接点文件就能看。要看完整画廊，三种方式：

1. **克隆到本地，双击** `gallery/index.html`、`gallery/awesome.html` 或 `gallery/upstream/index.html`，不需要起服务。
2. **开启 GitHub Pages**：仓库 `Settings → Pages → Source: Deploy from a branch → main / (root) → Save`。根目录的 `index.html` 会自动跳到检索页，之后访问 `https://366350432.github.io/my-visual-library/` 即可在线看。
3. 直接在 GitHub 上浏览 `images/` 目录，按编号找图。

三个画廊的分工：

- `gallery/index.html`：本库融合检索页，按 A～I 类目切换、搜编号/名称/提示词/上游原编号。
- `gallery/awesome.html`：awesome 案例库，1431 条按来源 + 类别筛选，带缩略图。
- `gallery/upstream/index.html`：上游小林原版画廊，6 页——风格总览、版式、色彩、资产、教程、角色。图片路径已改指本库 `images/`，587 处引用全部校验存在；缩略图内嵌 base64，离线可刷。

四库图鉴入口在 [`INDEX.md`](INDEX.md)，案例图鉴在 [`AWESOME_GALLERY.md`](AWESOME_GALLERY.md)。

## 仓库结构

```text
my-visual-library/
├─ README.md / README_en.md      # 人读门面
├─ SKILL.md                      # 给 AI 的调用规则：模式 A / B+C + 四库调用
├─ METHOD.md                     # 方法论
├─ MANIFEST.md                   # 覆盖率账本
├─ DEPENDENCIES.md               # 包内资源与外部依赖边界
├─ RELEASE_AUDIT.md / version.json
├─ GALLERY.md / INDEX.md / AWESOME_GALLERY.md
├─ STYLES.md / LAYOUTS.md / COLORS.md / TEMPLATES.md
├─ catalog/
│  ├─ entries.csv                # 检索层唯一数据源
│  ├─ awesome_cases.csv          # 案例层唯一数据源
│  ├─ styles.csv / layouts.csv / colors.csv / templates.csv
│  └─ schema.md
├─ references/
│  ├─ TAXONOMY.md
│  ├─ awesome_prompts.json       # 1431 条案例提示词全文（1425 条有内容）
│  └─ entries.json + {styles,layouts,colors,templates,awesome_cases}.json
├─ scripts/
│  ├─ build.py / build_catalog.py / build_awesome.py / build_prompts.py
├─ gallery/
│  ├─ index.html / awesome.html / upstream/
├─ images/                       # 2123 张图
│  ├─ styles/ layouts/ brand/ templates/ grids/ extra/
│  └─ awesome/                   # 1430 张案例图，按来源 + 类别分目录
│     ├─ evolink/{7 类}/  freestylefly/{14 类}/  buluslan/
├─ prompts/                      # 上游提示词原文，随仓库走
│  ├─ handraw-style/ awesome/ buluslan/ freestylefly/
├─ _vendor/                      # 上游完整只读副本，gitignore
└─ LICENSE.md                    # 署名与协议
```

## 怎么改

1. 判断归档到哪层：四库走 `catalog/{styles,layouts,colors,templates}.csv`，检索层走 `catalog/entries.csv`，案例层走 `catalog/awesome_cases.csv`；
2. 新编号取该类最大值 +1：`BS-152`、`FG-377`、`PP-041`、`YM-021`、`V-589`、`EV-0885`、`FS-0547`；已发布编号不复用；
3. 参考图放进 `images/` 对应子目录，文件名用编号，如 `images/styles/FG-377.webp` 或 `images/awesome/evolink/poster/EV-0885.webp`；案例图统一转 512px WebP；
4. 四个脚本都跑一遍：`python scripts/build_prompts.py`、`python scripts/build.py`、`python scripts/build_catalog.py`、`python scripts/build_awesome.py`，加 `--check` 可只校验；
5. 确认无误后提交 Git。

校验会检查编号格式与重复、类目 A～I 一致性、必填字段、状态值、色值、画幅比例、参考图是否存在、中英提示词不双空。

## 来源与署名

- `yang0/handraw-style`（MIT + 署名要求）— 风格、版式、色彩、参考图与图鉴文档
- `EvoLinkAI/awesome-gpt-image-2-API-and-Prompts`（CC0）— 七类提示词 + 884 张案例图
- `buluslan/gpt-image2-ecommerce`（MIT）— 平台合规、主图场景与项目横幅
- `freestylefly/awesome-gpt-image-2`（MIT）— 546 个案例的提示词与图片、14 类场景

仓库自身许可证是 `LICENSE`（MIT）；`LICENSE.md` 记录上游署名，两者不冲突。详见 [`LICENSE.md`](LICENSE.md)、[`DEPENDENCIES.md`](DEPENDENCIES.md)、[`MANIFEST.md`](MANIFEST.md)。
