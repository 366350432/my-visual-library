#!/usr/bin/env python3
"""从 catalog/*.csv 生成可读图鉴，并校验数据一致性。

用法：
    python scripts/build_catalog.py            # 校验 + 生成
    python scripts/build_catalog.py --check    # 只校验，不写文件

只依赖 Python 标准库。
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_DIR = ROOT / "catalog"

ID_PATTERNS = {
    "styles": re.compile(r"^FG-\d{3}$"),
    "layouts": re.compile(r"^BS-\d{3}$"),
    "colors": re.compile(r"^PP-\d{3}$"),
    "templates": re.compile(r"^YM-\d{3}$"),
}
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
RATIO_RE = re.compile(r"^\d+\s*:\s*\d+$")
VALID_STATUS = {"active", "draft", "deprecated"}

SPECS = [
    {
        "key": "styles",
        "file": "styles.csv",
        "output": "STYLES.md",
        "title": "风格图鉴",
        "intro": "每个编号对应一套可复用的视觉语言。编号是调用协议，本文件由脚本生成，请勿手改。",
        "required": ["id", "name_cn", "name_en", "category", "status", "keywords", "prompt_cn", "prompt_en"],
        "columns": [
            ("编号", "id"), ("中文名", "name_cn"), ("English", "name_en"),
            ("分类", "category"), ("关键词", "keywords"),
            ("中文提示词", "prompt_cn"), ("English Prompt", "prompt_en"),
            ("参考图", "reference_image"), ("状态", "status"), ("别名", "aliases"),
        ],
    },
    {
        "key": "layouts",
        "file": "layouts.csv",
        "output": "LAYOUTS.md",
        "title": "版式图鉴",
        "intro": "版式决定画面骨架。先选版式，再叠加风格与色彩。本文件由脚本生成，请勿手改。",
        "required": ["id", "name_cn", "name_en", "category", "status", "aspect_ratio", "structure", "prompt_cn", "prompt_en"],
        "columns": [
            ("编号", "id"), ("中文名", "name_cn"), ("English", "name_en"),
            ("分类", "category"), ("比例", "aspect_ratio"), ("结构", "structure"),
            ("中文提示词", "prompt_cn"), ("English Prompt", "prompt_en"),
            ("参考图", "reference_image"), ("状态", "status"),
        ],
    },
    {
        "key": "colors",
        "file": "colors.csv",
        "output": "COLORS.md",
        "title": "色彩图鉴",
        "intro": "色彩用于统一整张画面的色调。指定编号即可覆盖风格里的默认配色。本文件由脚本生成，请勿手改。",
        "required": ["id", "category", "name_cn", "name_en", "prompt_cn", "prompt_en", "status"],
        "columns": [
            ("编号", "id"), ("分类", "category"), ("中文名", "name_cn"), ("English", "name_en"),
            ("主色", "hex"), ("点缀色", "accent_hex"),
            ("中文提示词", "prompt_cn"), ("English Prompt", "prompt_en"),
            ("参考图", "reference_image"), ("状态", "status"),
        ],
    },
    {
        "key": "templates",
        "file": "templates.csv",
        "output": "TEMPLATES.md",
        "title": "运营模板图鉴",
        "intro": "按运营目标成套的静态图模板：白底主图合规基线、电商主图、广告创意等。本文件由脚本生成，请勿手改。",
        "required": ["id", "name_cn", "name_en", "category", "status", "prompt_cn", "prompt_en"],
        "columns": [
            ("编号", "id"), ("中文名", "name_cn"), ("English", "name_en"),
            ("分类", "category"), ("比例", "aspect_ratio"), ("结构", "structure"),
            ("中文提示词", "prompt_cn"), ("English Prompt", "prompt_en"),
            ("参考图", "reference_image"), ("来源", "use_case"), ("状态", "status"), ("别名", "aliases"),
        ],
    },
]


def read_rows(spec, errors, warnings, seen_ids):
    path = CATALOG_DIR / spec["file"]
    if not path.exists():
        errors.append(f"{spec['file']}: 文件不存在")
        return []

    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        for field in spec["required"]:
            if field not in fieldnames:
                errors.append(f"{spec['file']}: 缺少列 `{field}`")
        if not fieldnames:
            return []

        rows = []
        for raw in reader:
            line = reader.line_num
            row = {key: (value or "").strip() for key, value in raw.items() if key is not None}
            label = f"{spec['file']}:{line}"

            for field in spec["required"]:
                if not row.get(field):
                    errors.append(f"{label}: 必填字段 `{field}` 为空")

            entry_id = row.get("id", "")
            if entry_id:
                pattern = ID_PATTERNS[spec["key"]]
                if not pattern.match(entry_id):
                    errors.append(f"{label}: 编号 `{entry_id}` 不符合 {pattern.pattern}")
                if entry_id in seen_ids:
                    errors.append(f"{label}: 编号 `{entry_id}` 重复（首次出现于 {seen_ids[entry_id]}）")
                else:
                    seen_ids[entry_id] = label

            if row.get("status") and row["status"] not in VALID_STATUS:
                errors.append(f"{label}: status 必须是 active / draft / deprecated，当前为 `{row['status']}`")

            for field in ("hex", "accent_hex"):
                value = row.get(field, "")
                if value and not HEX_RE.match(value):
                    errors.append(f"{label}: {field} 必须是 #RRGGBB，当前为 `{value}`")

            ratio = row.get("aspect_ratio", "")
            if ratio and not RATIO_RE.match(ratio):
                errors.append(f"{label}: aspect_ratio 必须形如 3:4，当前为 `{ratio}`")

            image = row.get("reference_image", "")
            if image:
                if Path(image).is_absolute() or image.startswith(".."):
                    warnings.append(f"{label}: reference_image 应为仓库相对路径，当前为 `{image}`")
                elif not (ROOT / image).exists():
                    warnings.append(f"{label}: 参考图不存在：{image}")

            rows.append(row)
        return rows


def escape_cell(value):
    if not value:
        return "—"
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("\r\n", "<br>")
        .replace("\n", "<br>")
        .strip()
    )


def render_cell(spec, row, field):
    value = row.get(field, "")
    if field == "reference_image":
        if not value:
            return "—"
        return f'<img src="{html.escape(value, quote=True)}" width="88" alt="{html.escape(row.get("id", ""), quote=True)}">'
    if field in ("hex", "accent_hex") and value:
        color = html.escape(value, quote=True)
        swatch = (
            f'<span style="display:inline-block;width:12px;height:12px;'
            f'background:{color};border:1px solid #999;vertical-align:middle"></span>'
        )
        return f"{swatch} <code>{color}</code>"
    return escape_cell(value)


def render_catalog(spec, rows):
    groups = OrderedDict()
    for row in rows:
        groups.setdefault(row.get("category") or "未分类", []).append(row)
    statuses = Counter(row.get("status") or "未设置" for row in rows)

    lines = [
        f"<!-- 自动生成，请勿手改。数据源：catalog/{spec['file']} -->",
        "",
        f"# {spec['title']}",
        "",
        f"> {spec['intro']}",
        "",
        f"共 **{len(rows)}** 条（active {statuses['active']} / draft {statuses['draft']} / deprecated {statuses['deprecated']}）。",
        "",
        "生成方式：`python scripts/build_catalog.py`",
        "",
    ]

    for category, items in groups.items():
        lines.extend([f"## {category}（{len(items)}）", ""])
        header = "| " + " | ".join(label for label, _ in spec["columns"]) + " |"
        divider = "| " + " | ".join(":---" for _ in spec["columns"]) + " |"
        lines.extend([header, divider])
        for row in items:
            cells = [render_cell(spec, row, field) for _, field in spec["columns"]]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")

    return "\n".join(lines) + "\n"


def render_index(all_rows):
    lines = [
        "<!-- 自动生成，请勿手改。 -->",
        "",
        "# 设计库总索引",
        "",
        "| 图鉴 | 数据源 | 条目数 | active | draft | deprecated |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for spec in SPECS:
        rows = all_rows[spec["key"]]
        statuses = Counter(row.get("status") or "未设置" for row in rows)
        lines.append(
            f"| [{spec['title']}]({spec['output']}) | `catalog/{spec['file']}` | {len(rows)} | "
            f"{statuses['active']} | {statuses['draft']} | {statuses['deprecated']} |"
        )

    lines.extend([
        "",
        "## 维护命令",
        "",
        "```bash",
        "python scripts/build_catalog.py --check   # 只校验",
        "python scripts/build_catalog.py           # 校验并重新生成",
        "```",
        "",
        "## 约定",
        "",
        "- 数据只在 `catalog/*.csv` 里改，图鉴是生成物。",
        "- 编号发布后不复用、不重排；废弃条目标 `deprecated`。",
        "- 字段规范见 [catalog/schema.md](catalog/schema.md)，扩展方法见 [METHOD.md](METHOD.md)。",
        "- AI 调用规则见 [SKILL.md](SKILL.md)。",
    ])
    return "\n".join(lines) + "\n"


def write_json_indexes(all_rows):
    ref_dir = ROOT / "references"
    ref_dir.mkdir(exist_ok=True)
    for spec in SPECS:
        target = ref_dir / f"{spec['key']}.json"
        payload = {
            "version": "1.0",
            "source": f"catalog/{spec['file']}",
            "items": all_rows[spec["key"]],
        }
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[write] references/{spec['key']}.json ({len(all_rows[spec['key']])} 条)")


def main():
    parser = argparse.ArgumentParser(description="从 CSV 生成设计库图鉴并校验")
    parser.add_argument("--check", action="store_true", help="只校验，不写文件")
    args = parser.parse_args()

    errors, warnings, seen_ids = [], [], {}
    all_rows = {}
    for spec in SPECS:
        all_rows[spec["key"]] = read_rows(spec, errors, warnings, seen_ids)

    for warning in warnings:
        print(f"[warn] {warning}")

    if errors:
        print(f"[fail] 发现 {len(errors)} 个错误：", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    if args.check:
        total = sum(len(rows) for rows in all_rows.values())
        print(f"[ok] 校验通过，共 {total} 条记录，{len(warnings)} 条警告。")
        return 0

    for spec in SPECS:
        target = ROOT / spec["output"]
        target.write_text(render_catalog(spec, all_rows[spec["key"]]), encoding="utf-8")
        print(f"[write] {spec['output']} ({len(all_rows[spec['key']])} 条)")

    index = ROOT / "INDEX.md"
    index.write_text(render_index(all_rows), encoding="utf-8")
    print("[write] INDEX.md")
    write_json_indexes(all_rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
