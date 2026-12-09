# 包内资源与外部依赖

## 随仓库提供的内容

安装入口 `SKILL.md`、调用层/检索层/案例层 CSV、中英提示词原文、图鉴 Markdown、机器索引、离线检索页，以及按编号命名的参考图，全部随仓库提供。仅阅读提示词、图鉴，或直接双击 `gallery/index.html`、`gallery/awesome.html`、`gallery/upstream/index.html` 三个本地画廊时，不需要任何运行时或账号。上游画廊的图片路径已改到本库 `images/`，缩略图脚本内嵌 base64，不依赖网络。

重新生成图鉴与索引需要 Python 3.10+，三个脚本只用标准库，不安装第三方包：

```bash
python scripts/build_prompts.py
python scripts/build.py
python scripts/build_catalog.py
python scripts/build_awesome.py
```

只有**新增案例图**时才需要本地 Pillow 把原图转成 512px WebP；日常使用与重建索引不依赖它。

## 不属于本包能力的东西

- 本库**不生成图片**，也不包含模型、账号或密钥。出图由你选择的生成平台完成。
- 模式 A / B+C 只负责反推、选型、组装提示词与评审；只有你明确说"生成"才进入出图步骤。
- 品牌资产库当前没有你的真实产品精修图、LOGO、固定人物形象。这类素材必须由你提供并归档，Skill 不会假装库里有。
- `_vendor/` 里的上游完整副本仅作本地溯源，已 gitignore，不作为安装依赖。

## 上游来源

| 来源 | 协议 | 取用内容 |
| :--- | :--- | :--- |
| `yang0/handraw-style` | MIT + 署名要求 | 风格/版式/色彩条目、参考图、图鉴文档 |
| `EvoLinkAI/awesome-gpt-image-2-API-and-Prompts` | CC0 | 七类案例提示词与案例图 |
| `buluslan/gpt-image2-ecommerce` | MIT | 平台合规约束、场景 JSON |
| `freestylefly/awesome-gpt-image-2` | MIT | cases.json、style-library.json |

署名要求见 [`LICENSE.md`](LICENSE.md)。二次开发请保留作者与原仓库地址。
