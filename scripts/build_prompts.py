#!/usr/bin/env python3
"""重建 awesome 案例提示词全文索引。

事实源（随仓库分发的上游原文）：
  - prompts/awesome/*_zh-CN.md        EvoLinkAI 七类中文案例
  - prompts/freestylefly/cases.json   freestylefly 案例提示词
  - catalog/awesome_cases.csv         仅提供编号 / 类别 / 标题 / 来源映射

生成物：references/awesome_prompts.json（不要手改）

用法：
    python scripts/build_prompts.py           # 重建
    python scripts/build_prompts.py --check  # 只校验，不写文件
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "awesome_cases.csv"
FS_JSON = ROOT / "prompts" / "freestylefly" / "cases.json"
OUT = ROOT / "references" / "awesome_prompts.json"

FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
HEAD = re.compile(r"^### Case (\d+):", re.M)
SPLIT = re.compile(r"(?=^### Case \d+)", re.M)


def parse_md(path: Path) -> dict[str, str]:
    """按 ### Case N 切块，取块内第一个围栏代码块作为提示词全文。

    上游同时存在 `**提示词：**` 与 `**提示词:**` 两种标记，直接按围栏提取
    可避免半角冒号导致的漏解析；少数案例上游代码块本身为空，如实留空。
    """
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for block in SPLIT.split(text):
        m = HEAD.match(block)
        if not m:
            continue
        fenced = FENCE.search(block)
        out[m.group(1)] = fenced.group(1).strip() if fenced else ""
    return out


def parse_fs(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(c["id"]): (c.get("prompt") or "").strip() for c in data["cases"]}


def build() -> list[dict]:
    with CATALOG.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    md_cache: dict[str, dict[str, str]] = {}
    fs_prompts = parse_fs(FS_JSON)
    items: list[dict] = []
    for r in rows:
        pf = (r.get("prompt_file") or "").strip()
        case_no = (r.get("case_no") or "").strip()
        prompt = ""
        if pf.startswith("prompts/awesome/") and pf.endswith(".md"):
            if pf not in md_cache:
                md_cache[pf] = parse_md(ROOT / pf)
            prompt = md_cache[pf].get(case_no, "")
        elif pf == "prompts/freestylefly/cases.json":
            prompt = fs_prompts.get(case_no, "")
        items.append({
            "id": r["id"],
            "category": r["category"],
            "title": r["title"],
            "source_repo": r["source_repo"],
            "prompt": prompt,
        })
    return items


def validate(items: list[dict]) -> list[str]:
    errors: list[str] = []
    ids = [x["id"] for x in items]
    if len(set(ids)) != len(ids):
        errors.append("编号重复")
    for x in items:
        p = x["prompt"]
        if "### Case" in p or "<!-- Case" in p:
            errors.append(f"{x['id']}: 提示词疑似混入其他案例段落")
        if not x["id"] or not x["title"]:
            errors.append(f"{x['id']}: 编号或标题为空")
    return errors


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    try:
        items = build()
    except (OSError, ValueError, KeyError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    errors = validate(items)
    if errors:
        print(f"[FAIL] 校验未通过，共 {len(errors)} 个问题：", file=sys.stderr)
        for e in errors[:20]:
            print(f"  - {e}", file=sys.stderr)
        return 1
    filled = sum(1 for x in items if x["prompt"].strip())
    print(f"[OK] {len(items)} 条，含提示词 {filled} 条，空 {len(items) - filled} 条")
    if check_only:
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] 已生成 {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
