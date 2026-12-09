# 参考库覆盖清单

基准文件：`catalog/entries.csv`、`catalog/awesome_cases.csv`、`catalog/{styles,layouts,colors,templates}.csv`。

原则：**编号稳定、图随编号走、缺失就写缺失**。本文件由人工核对生成，数据变动后需同步更新。

## 条目覆盖

| 层 | 库 | 编号范围 | 条目 | 有参考图 | 说明 |
| :--- | :--- | :--- | ---: | ---: | :--- |
| 调用层 | 风格质感 FG | FG-001～FG-376 | 376 | 376 | 含 FG-901～904 四条自有风格，参考图为本地生成 |
| 调用层 | 版式结构 BS | BS-001～BS-151 | 151 | 150 | BS-151 为平台白底合规骨架，上游无对应图片 |
| 调用层 | 品牌资产 PP | PP-001～PP-040 | 40 | 36 | PP-037～040 为自有 draft 占位，等真实素材 |
| 调用层 | 运营模板 YM | YM-000～YM-020 | 21 | 20 | YM-000 为合规基线，上游无对应图片 |
| 检索层 | 融合目录 V | V-001～V-588 | 588 | 582 | 6 条无图：4 条品牌占位 + 2 条合规基线 |
| 案例层 | awesome 案例 | EV-0001～EV-0884 / FS-0001～FS-0546 / BL-0001 | 1431 | 1430 | 1 条上游原图损坏，标 draft 无图 |

融合类目分布：A 41 / B 137 / C 64 / D 82 / E 68 / F 64 / G 52 / H 40 / I 40。

案例层类别分布：

- EvoLinkAI 七类：海报与传播 328 / 人像摄影 229 / UI 与界面 124 / 对比与信息图 81 / 广告创意 54 / 电商主图 35 / 角色与 IP 33。
- freestylefly 14 类：Posters & Typography 91 / Photography & Realism 78 / UI & Interfaces 66 / Illustration & Art 65 / Charts & Infographics 57 / Products & E-commerce 43 / Characters & People 33 / Brand & Logos 26 / Other Use Cases 24 / Scenes & Storytelling 22 / History & Classical Themes 16 / Architecture & Spaces 13 / Documents & Publishing 12。
- buluslan：品牌与横幅 1。

## 图片资产

| 目录 | 内容 | 数量 |
| :--- | :--- | ---: |
| `images/styles/` | 风格单图，按 FG 编号命名 | 372 |
| `images/grids/` | 四宫格 + 分类拼图 | 66 |
| `images/layouts/` | 版式图，按 BS 编号命名 | 150 |
| `images/brand/` | 色彩图，按 PP 编号命名 | 36 |
| `images/templates/` | 案例图，按 YM 编号命名 | 20 |
| `images/extra/` | 角色与影调补充图 | 17 |
| `images/V-373.png`～`V-376.png` | 自有风格参考图 | 4 |
| `images/awesome/` | awesome 案例图，统一 512px WebP，按来源 + 类别分目录 | 1430 |

`images/*/raw/` 为原始生成图，已 gitignore，不进入仓库。

## 提示词原文

| 来源 | 文件 | 数量 |
| :--- | :--- | ---: |
| `yang0/handraw-style` | 中英图鉴、DEPENDENCIES、MANIFEST、RELEASE_AUDIT、version、SKILL、AGENTS | 12 |
| `EvoLinkAI/awesome-...` | 七类中文案例（电商/广告/角色/对比/人像/海报/UI） | 7 |
| `buluslan/gpt-image2-ecommerce` | SKILL、README、CHANGELOG 与 references 场景 JSON | 40+ |
| `freestylefly/awesome-gpt-image-2` | cases.json、style-library.json | 2 |
| 案例层（生成物） | `references/awesome_prompts.json`，1431 条案例提示词全文，1425 条有内容 | 1 |

`_vendor/` 保存完整上游副本，只读且 gitignore；`prompts/` 是筛选后随仓库发布的原文。

## 本地画廊

| 页面 | 内容 |
| :--- | :--- |
| `gallery/index.html` | 本库融合检索页，卡片可点开查看中英提示词全文并分别复制，由 `scripts/build.py` 生成 |
| `gallery/awesome.html` | 案例库检索页，1431 条按来源 + 类别筛选，点开卡片可查看提示词全文并一键复制，由 `scripts/build_awesome.py` 生成 |
| `gallery/upstream/index.html` 等 6 页 | 小林原版画廊（风格 / 版式 / 色彩 / 资产 / 教程 / 角色），图片路径已重指向本库 `images/`，587 处引用校验通过 |

## 校验

```bash
python scripts/build_prompts.py --check
python scripts/build.py --check
python scripts/build_catalog.py --check
python scripts/build_awesome.py --check
```

最近一次：提示词索引 1431 条（1425 条有内容）通过；检索层 588 条通过；调用层 588 条、0 警告；案例层 1431 条通过。详见 [`RELEASE_AUDIT.md`](RELEASE_AUDIT.md)。
