#!/usr/bin/env python3
"""校验 catalog/awesome_cases.csv，并重建 awesome 案例图鉴与检索页。

用法：
    python scripts/build_awesome.py          # 校验 + 生成
    python scripts/build_awesome.py --check  # 只校验

唯一事实源是 catalog/awesome_cases.csv；提示词全文在 references/awesome_prompts.json。
AWESOME_GALLERY.md、references/awesome_cases.json、gallery/awesome.html 都是生成物。
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "awesome_cases.csv"
GALLERY_MD = ROOT / "AWESOME_GALLERY.md"
INDEX_JSON = ROOT / "references" / "awesome_cases.json"
BROWSER = ROOT / "gallery" / "awesome.html"

FIELDS = ["id", "source_repo", "category", "category_slug", "case_no", "title",
          "image", "source_url", "prompt_file", "status", "styles", "scenes"]
ID_RE = re.compile(r"^(EV|FS|BL)-\d{4}$")
VALID_STATUS = {"active", "draft", "deprecated"}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Awesome 案例资产</title>
<style>
  :root { --bg:#f7f7f5; --panel:#fff; --ink:#1b1b1a; --muted:#6b6b66;
    --line:#e3e3de; --accent:#2f5d50; --accent-soft:#e7f0ec; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
    font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif; }
  header { padding:26px 32px 16px; border-bottom:1px solid var(--line); background:var(--panel); }
  h1 { margin:0 0 6px; font-size:22px; }
  .sub { color:var(--muted); } .sub a { color:var(--accent); text-decoration:none; }
  .toolbar { padding:16px 32px; display:flex; flex-wrap:wrap; gap:10px; align-items:center; }
  input { flex:1 1 300px; padding:10px 14px; border:1px solid var(--line); border-radius:8px;
    background:var(--panel); color:var(--ink); font:inherit; outline:none; }
  input:focus { border-color:var(--accent); }
  .chip { padding:7px 12px; border:1px solid var(--line); border-radius:999px; cursor:pointer;
    background:var(--panel); color:var(--muted); user-select:none; font-size:12.5px; }
  .chip.on { background:var(--accent-soft); border-color:var(--accent); color:var(--accent); }
  main { padding:0 32px 40px; }
  #count { color:var(--muted); margin:4px 0 14px; }
  .grid { display:grid; gap:12px; grid-template-columns:repeat(auto-fill,minmax(190px,1fr)); }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:10px; overflow:hidden; }
  .card img { width:100%; height:180px; object-fit:cover; background:#eee; display:block; }
  .card .body { padding:10px 12px; }
  .card h3 { margin:0 0 4px; font-size:12.5px; line-height:1.4; }
  .meta { color:var(--muted); font-size:11.5px; }
  code { background:var(--accent-soft); color:var(--accent); padding:1px 5px; border-radius:4px; }
</style>
</head>
<body>
<header>
  <h1>Awesome 案例资产</h1>
  <div class="sub">__COUNT__ 条 · EvoLinkAI / freestylefly / buluslan · 按类别归档 · <a href="index.html">返回融合检索页</a> · <a href="upstream/index.html">上游原版画廊</a></div>
</header>
<div class="toolbar">
  <input id="q" type="search" placeholder="搜编号 / 标题 / 类别 / 案例号，例如 poster、EV-0001">
  <div id="chips"></div>
</div>
<main>
  <div id="count"></div>
  <div class="grid" id="grid"></div>
</main>
<script>
const ENTRIES = __DATA__;
const CATS = __CATS__;
let active = "ALL";
const q = document.getElementById("q"), grid = document.getElementById("grid"),
      count = document.getElementById("count"), chips = document.getElementById("chips");
function esc(s){ return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function renderChips(){
  chips.innerHTML="";
  [["ALL","全部"],...CATS].forEach(([key,label])=>{
    const b=document.createElement("span");
    b.className="chip"+(key===active?" on":""); b.textContent=label;
    b.onclick=()=>{active=key;renderChips();render();}; chips.appendChild(b);
  });
}
function render(){
  const term=q.value.trim().toLowerCase();
  const list=ENTRIES.filter(e=>{
    if(active!=="ALL" && e.category!==active) return false;
    if(!term) return true;
    return [e.id,e.title,e.category,e.case_no,e.source_repo].join(" ").toLowerCase().includes(term);
  });
  count.textContent="显示 "+list.length+" / "+ENTRIES.length+" 条";
  grid.innerHTML=list.map(e=>{
    const img=e.image?'<img src="../'+esc(e.image)+'" loading="lazy" alt="">':'<div style="height:180px;background:#eee"></div>';
    return '<article class="card">'+img+'<div class="body"><h3>'+esc(e.title)+'</h3>'+
      '<div class="meta"><code>'+esc(e.id)+'</code> '+esc(e.category)+' · 案例 '+esc(e.case_no)+'</div></div></article>';
  }).join("");
}
q.addEventListener("input",render); renderChips(); render();
</script>
</body>
</html>
"""


def read_rows() -> list[dict]:
    with CATALOG.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [x for x in FIELDS if x not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"awesome_cases.csv 缺少字段：{', '.join(missing)}")
        return [{k: (row.get(k) or "").strip() for k in FIELDS} for row in reader]


def validate(rows: list[dict]) -> list[str]:
    errors: list[str] = []
    ids = [r["id"] for r in rows]
    dup = sorted(k for k, v in Counter(ids).items() if v > 1)
    if dup:
        errors.append(f"编号重复：{', '.join(dup)}")
    for r in rows:
        eid = r["id"]
        if not ID_RE.match(eid):
            errors.append(f"{eid}: 编号格式应为 EV/FS/BL-0001")
        if not r["category"] or not r["category_slug"]:
            errors.append(f"{eid}: 缺少类别")
        if not r["title"]:
            errors.append(f"{eid}: 标题为空")
        if not r["source_repo"]:
            errors.append(f"{eid}: 缺少来源仓库")
        if r["status"] not in VALID_STATUS:
            errors.append(f"{eid}: status 非法 {r['status']!r}")
        if r["status"] == "active":
            if not r["image"]:
                errors.append(f"{eid}: active 但无参考图")
            elif not (ROOT / r["image"]).is_file():
                errors.append(f"{eid}: 参考图不存在 {r['image']}")
    return errors


def build_markdown(rows: list[dict]) -> str:
    groups = OrderedDict()
    for r in rows:
        repo = r["source_repo"].split("/")[0]
        groups.setdefault((repo, r["category"]), []).append(r)
    lines = ["<!-- 自动生成，请勿手改。数据源：catalog/awesome_cases.csv -->", "",
             "# Awesome 案例资产图鉴", "",
             f"共 **{len(rows)}** 条，来自 EvoLinkAI / freestylefly / buluslan，按来源与类别分组。", "",
             "图片统一 512px WebP；提示词全文见 `references/awesome_prompts.json`。", ""]
    for (repo, category), items in groups.items():
        lines.extend([f"## {repo} · {category}（{len(items)}）", "",
                      "| 编号 | 标题 | 案例号 | 参考图 |", "| :--- | :--- | :--- | :--- |"])
        for r in items:
            img = f"[查看]({r['image']})" if r["image"] else "—"
            lines.append(f"| {r['id']} | {r['title'].replace('|', '\\|')} | {r['case_no']} | {img} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_browser(rows: list[dict]) -> str:
    cats = list(OrderedDict.fromkeys(r["category"] for r in rows))
    data = json.dumps(
        [{"id": r["id"], "title": r["title"], "category": r["category"],
          "case_no": r["case_no"], "source_repo": r["source_repo"], "image": r["image"]}
         for r in rows], ensure_ascii=False, separators=(",", ":")
    ).replace("</", "<\\/")
    return (HTML_TEMPLATE
            .replace("__DATA__", data)
            .replace("__CATS__", json.dumps([[c, c] for c in cats], ensure_ascii=False, separators=(",", ":")))
            .replace("__COUNT__", str(len(rows))))


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    try:
        rows = read_rows()
        errors = validate(rows)
    except (OSError, ValueError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    if errors:
        print(f"[FAIL] 校验未通过，共 {len(errors)} 个问题：", file=sys.stderr)
        for e in errors[:30]:
            print(f"  - {e}", file=sys.stderr)
        if len(errors) > 30:
            print(f"  ... 另有 {len(errors) - 30} 个", file=sys.stderr)
        return 1
    if check_only:
        print(f"[OK] {len(rows)} 条校验通过")
        return 0
    for path, content in (
        (GALLERY_MD, build_markdown(rows)),
        (INDEX_JSON, json.dumps(rows, ensure_ascii=False, indent=2) + "\n"),
        (BROWSER, build_browser(rows)),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"[OK] 已生成 {path.relative_to(ROOT)}")
    by_repo = Counter(r["source_repo"].split("/")[0] for r in rows)
    print(f"[OK] 校验通过：{len(rows)} 条（{dict(by_repo)}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
