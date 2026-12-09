#!/usr/bin/env python3
"""校验 catalog/entries.csv，并重建 GALLERY.md 与 references/entries.json。

用法：
    python scripts/build.py          # 校验 + 生成
    python scripts/build.py --check  # 只校验，不写文件

唯一数据源是 catalog/entries.csv。GALLERY.md 和 entries.json 都是生成物，
不要手工修改它们。
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "entries.csv"
GALLERY = ROOT / "GALLERY.md"
INDEX = ROOT / "references" / "entries.json"
BROWSER = ROOT / "gallery" / "index.html"
ASSETS = ROOT / "images"

FIELDS = [
    "id", "fused_category", "category_name", "source_type", "origin_id",
    "name", "prompt_cn", "prompt_en", "style_family", "layout_family",
    "scenario_family", "original_id", "source", "reference_image",
]

CATEGORIES = OrderedDict([
    ("A", "社论幽默与讽刺"),
    ("B", "绘本叙事与故事"),
    ("C", "平面海报与传播"),
    ("D", "动漫角色与 IP"),
    ("E", "国潮文化与传统"),
    ("F", "手工材质与立体"),
    ("G", "写实商业摄影"),
    ("H", "信息图与版式"),
    ("I", "色彩基调与配色"),
])

SOURCE_TYPES = {"styles", "layouts", "colors", "templates"}
ID_RE = re.compile(r"^V-\d{3}$")


def read_entries() -> list[dict]:
    with CATALOG.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"entries.csv 缺少字段：{', '.join(missing)}")
        return [{field: (row.get(field) or "").strip() for field in FIELDS} for row in reader]


def validate(rows: list[dict]) -> list[str]:
    errors: list[str] = []

    ids = [row["id"] for row in rows]
    duplicates = sorted(key for key, count in Counter(ids).items() if count > 1)
    if duplicates:
        errors.append(f"编号重复：{', '.join(duplicates)}")

    for row in rows:
        entry_id = row["id"]
        if not ID_RE.match(entry_id):
            errors.append(f"{entry_id}: 编号格式应为 V-001 形式")
            continue
        if row["fused_category"] not in CATEGORIES:
            errors.append(f"{entry_id}: 未知类目 {row['fused_category']!r}")
        elif row["category_name"] != CATEGORIES[row["fused_category"]]:
            errors.append(f"{entry_id}: 类目名与 TAXONOMY 不一致（{row['category_name']!r}）")
        if row["source_type"] not in SOURCE_TYPES:
            errors.append(f"{entry_id}: 未知来源类型 {row['source_type']!r}")
        if not row["name"]:
            errors.append(f"{entry_id}: 名称为空")
        if not row["prompt_cn"] and not row["prompt_en"]:
            errors.append(f"{entry_id}: 中英提示词均为空")
        if not row["original_id"]:
            errors.append(f"{entry_id}: 缺少上游原编号")
        if not row["source"]:
            errors.append(f"{entry_id}: 缺少来源")
        declared_image = row.get("reference_image", "").strip()
        if declared_image and not (ROOT / declared_image).is_file():
            errors.append(f"{entry_id}: 参考图不存在 {declared_image}")

    expected = [f"V-{number:03d}" for number in range(1, len(rows) + 1)]
    if sorted(ids) != expected:
        missing = sorted(set(expected) - set(ids))[:5]
        extra = sorted(set(ids) - set(expected))[:5]
        errors.append(
            f"编号不连续：应为 V-001～V-{len(rows):03d}；"
            f"缺失 {missing or '无'}；多余 {extra or '无'}"
        )

    return errors


def reference_for(entry_id: str, row: dict | None = None) -> str:
    declared = (row or {}).get("reference_image", "").strip()
    if declared and (ROOT / declared).is_file():
        return declared
    for suffix in (".png", ".webp", ".jpg", ".jpeg"):
        path = ASSETS / f"{entry_id}{suffix}"
        if path.is_file():
            return f"images/{path.name}"
    return ""


def build_gallery(rows: list[dict]) -> str:
    lines = [
        "<!-- 自动生成，请勿手改。数据源：catalog/entries.csv；规则见 references/TAXONOMY.md -->",
        "",
        "# 我的视觉参考库 · 完整目录",
        "",
        "小林的视觉风格族 × awesome 的任务场景族，重切成 9 类。",
        "",
        f"共 **{len(rows)}** 条，编号 `V-001`～`V-{len(rows):03d}`。",
        "",
    ]

    for code, name in CATEGORIES.items():
        group = sorted((row for row in rows if row["fused_category"] == code), key=lambda row: row["id"])
        if not group:
            continue
        lines.extend([
            f"## {code} · {name}（{len(group)}）",
            "",
            "| 新编号 | 名称 | 风格族 | 版式族 | 场景族 | 原编号 | 来源类型 | 参考图 |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ])
        for row in group:
            cells = [
                row["id"],
                row["name"].replace("|", "\\|"),
                row["style_family"] or "—",
                row["layout_family"] or "—",
                row["scenario_family"] or "—",
                row["original_id"].replace("|", "\\|"),
                row["source_type"],
                f"[有]({reference_for(row['id'], row)})" if reference_for(row["id"], row) else "—",
            ]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_index(rows: list[dict]) -> str:
    payload = []
    for row in rows:
        item = dict(row)
        item["reference_image"] = reference_for(row["id"], row)
        payload.append(item)
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>我的视觉参考库</title>
<style>
  :root {
    --bg: #f7f7f5; --panel: #ffffff; --ink: #1b1b1a; --muted: #6b6b66;
    --line: #e3e3de; --accent: #2f5d50; --accent-soft: #e7f0ec;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink);
    font: 14px/1.6 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; }
  header { padding: 28px 32px 18px; border-bottom: 1px solid var(--line); background: var(--panel); }
  h1 { margin: 0 0 6px; font-size: 22px; letter-spacing: .02em; }
  .sub { color: var(--muted); }
  .sub a { color: var(--accent); text-decoration: none; }
  .toolbar { padding: 16px 32px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  input { flex: 1 1 320px; padding: 10px 14px; border: 1px solid var(--line); border-radius: 8px;
    background: var(--panel); color: var(--ink); font: inherit; outline: none; }
  input:focus { border-color: var(--accent); }
  .chip { padding: 7px 12px; border: 1px solid var(--line); border-radius: 999px; cursor: pointer;
    background: var(--panel); color: var(--muted); user-select: none; }
  .chip.on { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
  main { padding: 0 32px 40px; }
  #count { color: var(--muted); margin: 4px 0 14px; }
  .grid { display: grid; gap: 14px; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
    overflow: hidden; cursor: pointer; outline: none; }
  .card:hover, .card:focus { border-color: var(--accent); }
  .thumb-wrap { display: block; background: #efefec; aspect-ratio: 1 / 1; overflow: hidden; }
  .thumb { display: block; width: 100%; height: 100%; object-fit: cover; }
  .card:hover .thumb { opacity: .9; }
  .nothumb { display: flex; height: 100%; align-items: center; justify-content: center;
    color: var(--muted); font-size: 12px; }
  .body { padding: 12px 14px 14px; }
  .card h3 { margin: 0 0 4px; font-size: 14px; }
  .meta { color: var(--muted); font-size: 12px; margin-bottom: 8px; }
  .prompt { color: #44443f; font-size: 13px; line-height: 1.5;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .foot { margin-top: 9px; display: flex; justify-content: space-between; align-items: center; }
  .open { color: var(--accent); font-size: 12px; }
  .tagline { color: var(--muted); font-size: 11.5px; }
  .ref { color: var(--accent); text-decoration: none; font-size: 12px; }
  code { background: var(--accent-soft); color: var(--accent); padding: 1px 6px; border-radius: 4px; }
  .overlay { position: fixed; inset: 0; background: rgba(20,20,18,.55); z-index: 50;
    display: flex; align-items: center; justify-content: center; padding: 24px; }
  .overlay[hidden] { display: none; }
  .sheet { background: var(--panel); border-radius: 12px; width: min(940px,100%); max-height: 88vh;
    overflow: auto; box-shadow: 0 18px 60px rgba(0,0,0,.22); }
  .sheet-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;
    padding: 18px 22px 14px; border-bottom: 1px solid var(--line); }
  .sheet-top h2 { margin: 0 0 4px; font-size: 17px; }
  .close { border: 0; background: transparent; font-size: 26px; line-height: 1;
    cursor: pointer; color: var(--muted); padding: 0 4px; }
  .sheet-grid { display: grid; grid-template-columns: 260px 1fr; }
  .sheet-img { padding: 22px; border-right: 1px solid var(--line); }
  .sheet-img img { width: 100%; border-radius: 8px; display: block; }
  .sheet-img img[hidden] { display: none; }
  .sheet-img .hint { margin-top: 8px; font-size: 11.5px; color: var(--muted); text-align: center; }
  .sheet-body { padding: 18px 22px 26px; min-width: 0; }
  .phead { display: flex; justify-content: space-between; align-items: center; margin: 16px 0 8px; gap: 10px; }
  .phead span { font-weight: 500; }
  .copy { padding: 6px 13px; border: 1px solid var(--accent); background: var(--accent-soft);
    color: var(--accent); border-radius: 7px; cursor: pointer; font: inherit; font-size: 12px; }
  .copy.ok { background: var(--accent); color: #fff; }
  .copy[hidden] { display: none; }
  .pbox { margin: 0; padding: 13px 15px; background: #fafaf8; border: 1px solid var(--line);
    border-radius: 8px; font: 12.5px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace;
    white-space: pre-wrap; word-break: break-word; max-height: 26vh; overflow: auto; user-select: text; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; }
  .src { margin-top: 14px; font-size: 12px; color: var(--muted); }
  @media (max-width:720px) {
    .sheet-grid { grid-template-columns: 1fr; }
    .sheet-img { border-right: 0; border-bottom: 1px solid var(--line); }
  }
</style>
</head>
<body>
<header>
  <h1>我的视觉参考库</h1>
  <div class="sub">__COUNT__ 条 · 编号 V-001～V-__LAST__ · 小林审美 × awesome 场景融合分类 · 生成物，请勿手改</div>
  <div class="sub"><a href="awesome.html">Awesome 案例资产（1431 条，按类别归档）</a> · <a href="upstream/index.html">上游原版画廊（6 页：风格 / 版式 / 色彩 / 资产 / 教程 / 角色）</a></div>
  <div class="sub">点击任意卡片查看中英提示词全文并一键复制</div>
</header>
<div class="toolbar">
  <input id="q" type="search" placeholder="搜编号 / 名称 / 提示词 / 上游原编号，例如 V-373、胶片、hero">
  <div id="chips"></div>
</div>
<main>
  <div id="count"></div>
  <div class="grid" id="grid"></div>
</main>
<div class="overlay" id="ov" hidden>
  <div class="sheet" role="dialog" aria-modal="true" aria-labelledby="d-title">
    <div class="sheet-top">
      <div><h2 id="d-title"></h2><div class="meta" id="d-meta"></div></div>
      <button class="close" id="d-close" aria-label="关闭">&times;</button>
    </div>
    <div class="sheet-grid">
      <div class="sheet-img">
        <a id="d-img-link" href="#" target="_blank" rel="noopener"><img id="d-img" alt=""></a>
        <div class="hint">点击图片查看原图</div>
      </div>
      <div class="sheet-body">
        <div class="phead"><span>中文提示词</span>
          <button class="copy" id="copy-cn" data-kind="cn" data-label="复制中文">复制中文</button></div>
        <pre class="pbox" id="d-cn"></pre>
        <div class="phead"><span>English prompt</span>
          <button class="copy" id="copy-en" data-kind="en" data-label="复制英文">复制英文</button></div>
        <pre class="pbox" id="d-en"></pre>
        <div class="actions">
          <button class="copy" id="copy-both" data-kind="both" data-label="复制中英双语">复制中英双语</button>
        </div>
        <div class="src" id="d-src"></div>
      </div>
    </div>
  </div>
</div>
<script>
const ENTRIES = __DATA__;
const CATS = __CATS__;
let active = "ALL";
const q = document.getElementById("q");
const grid = document.getElementById("grid");
const count = document.getElementById("count");
const chips = document.getElementById("chips");

function esc(s) { return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }

function renderChips() {
  chips.innerHTML = "";
  [["ALL", "全部"], ...Object.entries(CATS)].forEach(([code, name]) => {
    const b = document.createElement("span");
    b.className = "chip" + (code === active ? " on" : "");
    b.textContent = code === "ALL" ? name : code + " · " + name;
    b.onclick = () => { active = code; renderChips(); render(); };
    chips.appendChild(b);
  });
}

function render() {
  const term = q.value.trim().toLowerCase();
  const list = ENTRIES.filter(e => {
    if (active !== "ALL" && e.fused_category !== active) return false;
    if (!term) return true;
    return [e.id, e.name, e.prompt_cn, e.prompt_en, e.original_id, e.style_family,
            e.layout_family, e.scenario_family, e.source].join(" ").toLowerCase().includes(term);
  });
  count.textContent = "显示 " + list.length + " / " + ENTRIES.length + " 条";
  grid.innerHTML = list.map(e => {
    const tags = [e.style_family, e.layout_family, e.scenario_family].filter(Boolean).map(t => "<code>" + esc(t) + "</code>").join(" ");
    const p = e.reference_image;
    const thumb = p
      ? '<div class="thumb-wrap"><img class="thumb" src="../' + esc(p) + '" loading="lazy" alt="' + esc(e.id) + ' 参考图"></div>'
      : '<div class="thumb-wrap"><div class="nothumb">暂无参考图</div></div>';
    const ref = p ? '<a class="ref" href="../' + esc(p) + '" target="_blank">原图 ↗</a>' : "";
    return '<article class="card" data-id="' + esc(e.id) + '" tabindex="0">' + thumb + '<div class="body">' +
      '<h3><code>' + esc(e.id) + '</code> ' + esc(e.name) + '</h3>' +
      '<div class="meta">' + esc(e.fused_category + " · " + e.category_name) + " · 原编号 " + esc(e.original_id) + " · " + tags + " " + ref + '</div>' +
      '<div class="prompt">' + esc(e.prompt_cn || e.prompt_en || "") + '</div>' +
      '<div class="foot"><span class="tagline">中英双提示词</span><span class="open">点开复制 →</span></div>' +
      '</div></article>';
  }).join("");
}

const ov = document.getElementById("ov");

function openDetail(id) {
  const e = ENTRIES.find(x => x.id === id);
  if (!e) return;
  document.getElementById("d-title").textContent = e.id + " · " + e.name;
  document.getElementById("d-meta").textContent =
    e.fused_category + " · " + e.category_name + " · 原编号 " + e.original_id +
    " · " + [e.style_family, e.layout_family, e.scenario_family].filter(Boolean).join(" / ");
  const img = document.getElementById("d-img"), link = document.getElementById("d-img-link");
  if (e.reference_image) {
    img.src = "../" + e.reference_image; img.hidden = false; link.href = "../" + e.reference_image;
  } else { img.hidden = true; link.removeAttribute("href"); }
  document.getElementById("d-cn").textContent = e.prompt_cn || "（无中文提示词）";
  document.getElementById("d-en").textContent = e.prompt_en || "（无英文提示词）";
  document.getElementById("d-src").textContent = "来源：" + (e.source || "—");
  ["copy-cn", "copy-en", "copy-both"].forEach(k => {
    const b = document.getElementById(k);
    b.dataset.id = e.id; b.textContent = b.dataset.label; b.classList.remove("ok");
  });
  ov.hidden = false; document.body.style.overflow = "hidden";
  document.getElementById("d-close").focus();
}
function closeDetail() { ov.hidden = true; document.body.style.overflow = ""; }
function fallbackCopy(text, ok, fail) {
  const ta = document.createElement("textarea");
  ta.value = text; ta.setAttribute("readonly", "");
  ta.style.position = "fixed"; ta.style.top = "-1000px"; ta.style.opacity = "0";
  document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, ta.value.length);
  let done = false;
  try { done = document.execCommand("copy"); } catch (err) { done = false; }
  document.body.removeChild(ta);
  done ? ok() : fail();
}
function copyText(btn) {
  const e = ENTRIES.find(x => x.id === btn.dataset.id);
  if (!e) return;
  const kind = btn.dataset.kind;
  const text = kind === "cn" ? e.prompt_cn
    : kind === "en" ? e.prompt_en
    : ["【中文】", e.prompt_cn, "", "【English】", e.prompt_en].join(String.fromCharCode(10));
  const label = btn.dataset.label;
  const ok = () => { btn.textContent = "已复制 ✓"; btn.classList.add("ok");
    setTimeout(() => { btn.textContent = label; btn.classList.remove("ok"); }, 1600); };
  const fail = () => {
    const box = document.getElementById(kind === "en" ? "d-en" : "d-cn");
    try {
      const sel = window.getSelection(), range = document.createRange();
      range.selectNodeContents(box); sel.removeAllRanges(); sel.addRange(range);
    } catch (err) {}
    btn.textContent = "已选中，按 Ctrl+C";
    setTimeout(() => { btn.textContent = label; }, 2600);
  };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(ok).catch(() => fallbackCopy(text, ok, fail));
  } else fallbackCopy(text, ok, fail);
}
grid.addEventListener("click", ev => {
  if (ev.target.closest("a")) return;
  const c = ev.target.closest(".card"); if (c) openDetail(c.dataset.id);
});
grid.addEventListener("keydown", ev => {
  if (ev.key === "Enter" || ev.key === " ") {
    const c = ev.target.closest(".card");
    if (c) { ev.preventDefault(); openDetail(c.dataset.id); }
  }
});
ov.addEventListener("click", ev => { if (ev.target === ov) closeDetail(); });
document.getElementById("d-close").addEventListener("click", closeDetail);
document.addEventListener("keydown", ev => { if (ev.key === "Escape" && !ov.hidden) closeDetail(); });
["copy-cn", "copy-en", "copy-both"].forEach(k => {
  document.getElementById(k).addEventListener("click", function(){ copyText(this); });
});
q.addEventListener("input", render);
renderChips();
render();
</script>
</body>
</html>
"""


def build_browser(rows: list[dict]) -> str:
    data = json.dumps([
        {
            "id": row["id"],
            "fused_category": row["fused_category"],
            "category_name": row["category_name"],
            "name": row["name"],
            "prompt_cn": row["prompt_cn"],
            "prompt_en": row["prompt_en"],
            "style_family": row["style_family"],
            "layout_family": row["layout_family"],
            "scenario_family": row["scenario_family"],
            "original_id": row["original_id"],
            "source": row["source"],
            "reference_image": reference_for(row["id"], row),
        }
        for row in rows
    ], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (HTML_TEMPLATE
            .replace("__DATA__", data)
            .replace("__CATS__", json.dumps(CATEGORIES, ensure_ascii=False, separators=(",", ":")))
            .replace("__COUNT__", str(len(rows)))
            .replace("__LAST__", f"{len(rows):03d}"))


def main() -> int:
    check_only = "--check" in sys.argv[1:]

    try:
        rows = read_entries()
        errors = validate(rows)
    except (OSError, ValueError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    counts = Counter(row["fused_category"] for row in rows)
    summary = "  ".join(f"{code}:{counts[code]}" for code in CATEGORIES)

    if errors:
        print(f"[FAIL] 校验未通过，共 {len(errors)} 个问题：", file=sys.stderr)
        for error in errors[:30]:
            print(f"  - {error}", file=sys.stderr)
        if len(errors) > 30:
            print(f"  ... 另有 {len(errors) - 30} 个", file=sys.stderr)
        return 1

    if check_only:
        print(f"[OK] {len(rows)} 条校验通过（{summary}）")
        return 0

    for path, content in (
        (GALLERY, build_gallery(rows)),
        (INDEX, build_index(rows)),
        (BROWSER, build_browser(rows)),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"[OK] 已生成 {path.relative_to(ROOT)}")
    print(f"[OK] 校验通过：{len(rows)} 条（{summary}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
