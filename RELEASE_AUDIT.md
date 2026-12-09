# 发布自检 · 2026-12-08

## 数据校验

- `python scripts/build.py --check`：检索层 588 条通过，编号 V-001～V-588 连续且唯一，类目 A～I 与名称一致，582 条参考图路径存在。
- `python scripts/build_catalog.py --check`：调用层 588 条通过，0 警告；FG/BS/PP/YM 编号格式正确，无重复，参考图路径全部存在。
- `python scripts/build_prompts.py --check`：提示词索引 1431 条通过，1425 条含全文，6 条上游本身为空，无误吞其他案例段落。
- `python scripts/build_awesome.py --check`：案例层 1431 条通过，EV/FS/BL 编号格式正确无重复，1430 条 active 参考图全部存在；1 条上游原图损坏的条目明确标为 `draft` 且无图；1425 条提示词全文已内嵌进卡片检索页。
- 六个无图条目已明确标注：BS-151、YM-000、PP-037～040。

## 资产核对

- `images/styles/` 372 张、`images/layouts/` 150 张、`images/brand/` 36 张、`images/templates/` 20 张、`images/grids/` 66 张、`images/extra/` 17 张、自有 PNG 4 张。
- `images/awesome/` 1430 张 512px WebP（EvoLinkAI 883 张成功转码 + freestylefly 546 张 + buluslan 横幅 1 张）；原图共 346.9MB，转码后 49.1MB。EvoLinkAI 有 1 张上游原图损坏，对应条目 `status=draft` 且无图。
- `prompts/` 70 个文件，覆盖四个上游来源的提示词原文。
- `gallery/` 含本库检索页与上游 6 页画廊；上游页面中 587 处 `../../images/...` 引用逐条校验存在，缩略图内嵌 base64，离线可打开。
- `_vendor/` 已 gitignore，`images/*/raw/` 已 gitignore，未进入跟踪文件。

## 依赖与边界

- 两个构建脚本只用 Python 标准库；仓库不含模型、账号、密钥。
- `README.md` 与 `DEPENDENCIES.md` 明确写出"本库不生成图片"和品牌资产需用户提供的边界。

## 未覆盖的检查

- 未运行上游 `audit_release.py`：那是针对上游仓库结构的检查，不适用于本库目录。
- 未做生成平台的出图实测：本轮只完成库与工作流交付。
- 未验证历史 Git 提交或远端状态；自检只针对当前工作区与最新提交。
