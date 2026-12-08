<!-- 自动生成，请勿手改。 -->

# 设计库总索引

| 图鉴 | 数据源 | 条目数 | active | draft | deprecated |
| :--- | :--- | ---: | ---: | ---: | ---: |
| [风格图鉴](STYLES.md) | `catalog/styles.csv` | 376 | 376 | 0 | 0 |
| [版式图鉴](LAYOUTS.md) | `catalog/layouts.csv` | 151 | 151 | 0 | 0 |
| [色彩图鉴](COLORS.md) | `catalog/colors.csv` | 40 | 36 | 4 | 0 |
| [运营模板图鉴](TEMPLATES.md) | `catalog/templates.csv` | 21 | 21 | 0 | 0 |

## 维护命令

```bash
python scripts/build_catalog.py --check   # 只校验
python scripts/build_catalog.py           # 校验并重新生成
```

## 约定

- 数据只在 `catalog/*.csv` 里改，图鉴是生成物。
- 编号发布后不复用、不重排；废弃条目标 `deprecated`。
- 字段规范见 [catalog/schema.md](catalog/schema.md)，扩展方法见 [METHOD.md](METHOD.md)。
- AI 调用规则见 [SKILL.md](SKILL.md)。
