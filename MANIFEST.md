# 参考库覆盖清单

基准文件：`catalog/entries.csv`、`catalog/{styles,layouts,colors,templates}.csv`。

原则：**编号稳定、图随编号走、缺失就写缺失**。本文件由人工核对生成，数据变动后需同步更新。

## 条目覆盖

| 层 | 库 | 编号范围 | 条目 | 有参考图 | 说明 |
| :--- | :--- | :--- | ---: | ---: | :--- |
| 调用层 | 风格质感 FG | FG-001～FG-376 | 376 | 376 | 含 FG-901～904 四条自有风格，参考图为本地生成 |
| 调用层 | 版式结构 BS | BS-001～BS-151 | 151 | 150 | BS-151 为平台白底合规骨架，上游无对应图片 |
| 调用层 | 品牌资产 PP | PP-001～PP-040 | 40 | 36 | PP-037～040 为自有 draft 占位，等真实素材 |
| 调用层 | 运营模板 YM | YM-000～YM-020 | 21 | 20 | YM-000 为合规基线，上游无对应图片 |
| 检索层 | 融合目录 V | V-001～V-588 | 588 | 582 | 6 条无图：4 条品牌占位 + 2 条合规基线 |

融合类目分布：A 41 / B 137 / C 64 / D 82 / E 68 / F 64 / G 52 / H 40 / I 40。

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

`images/*/raw/` 为原始生成图，已 gitignore，不进入仓库。

## 提示词原文

| 来源 | 文件 | 数量 |
| :--- | :--- | ---: |
| `yang0/handraw-style` | 中英图鉴、DEPENDENCIES、MANIFEST、RELEASE_AUDIT、version、SKILL、AGENTS | 12 |
| `EvoLinkAI/awesome-...` | 七类中文案例（电商/广告/角色/对比/人像/海报/UI） | 7 |
| `buluslan/gpt-image2-ecommerce` | SKILL、README、CHANGELOG 与 references 场景 JSON | 40+ |
| `freestylefly/awesome-gpt-image-2` | cases.json、style-library.json | 2 |

`_vendor/` 保存完整上游副本，只读且 gitignore；`prompts/` 是筛选后随仓库发布的原文。

## 本地画廊

| 页面 | 内容 |
| :--- | :--- |
| `gallery/index.html` | 本库融合检索页，由 `scripts/build.py` 生成 |
| `gallery/upstream/index.html` 等 6 页 | 小林原版画廊（风格 / 版式 / 色彩 / 资产 / 教程 / 角色），图片路径已重指向本库 `images/`，587 处引用校验通过 |

## 校验

```bash
python scripts/build.py --check
python scripts/build_catalog.py --check
```

最近一次：检索层 588 条通过；调用层 588 条、0 警告。详见 [`RELEASE_AUDIT.md`](RELEASE_AUDIT.md)。
