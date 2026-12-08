---
name: my-visual-library
description: 按编号或融合类目调用个人视觉参考库，输出中英双语提示词，并保留上游原编号与来源。当用户给出 V-编号、A~I 类目，或要求从我的库里挑风格/版式时使用。
---

# 我的视觉参考库（调用规则）

给 AI 读的规则。人类入口见 `README.md`。

## 1. 数据源

唯一数据源是 `catalog/entries.csv`。`GALLERY.md` 与 `references/entries.json` 都是生成物。

- 588 条，编号 `V-001`～`V-588`
- 融合类目 A～I，规则见 `references/TAXONOMY.md`
- 上游原编号在 `original_id`，来源在 `source`

## 2. 输入解析

- 按编号：`V-185，主题：一只猫在窗台晒太阳`
- 按类目：`从 E 类国潮文化与传统里挑一个风格，主题：中秋礼盒`
- 按上游旧编号：`FE-060，主题：...` → 查 `original_id` 映射
- 只给主题：按主题情绪挑最契合的 3 个候选，说明理由，让用户选

编号不存在时：明确说库里没有，并列出同类目下最接近的 3 条，不要编造。

## 3. 提示词组装顺序

```text
版式骨架 → 主体与场景 → 风格特征 → 色彩基调 → 文字处理 → 负面约束
```

- `style_family` 决定线条、质感与氛围；`layout_family` 决定构图；`scenario_family` 决定用途。
- 用户指定多条时，先确认是否冲突，再组装。
- 输出必须中英双语；英文用可判定词（line weight、paper texture、negative space），避免 beautiful / high quality 这类空话。

## 4. 参考图

`assets/` 下若有与编号同名的图片（`V-xxx.png` / `.webp` / `.jpg`），提示用户作为风格参考上传，权重 0.6～0.8；没有就说明"该条目暂无参考图"，不要假装有。

当前有参考图的条目：`V-373`、`V-374`、`V-375`、`V-376`。其余 584 条均无参考图。
检查某条是否有图，以 `references/entries.json` 的 `reference_image` 字段为准，不要凭类目猜。

## 5. 输出格式

```text
【中文提示词】
一段完整描述。

【English Prompt】
Same structure, model-facing.

【调用信息】
编号 V-xxx / 类目 A～I / 上游原编号 original_id / 来源 source
```

## 6. 修改规则

只改 `catalog/entries.csv`，编号发布后不复用、不重排。改完跑 `python scripts/build.py` 重建目录与索引。
