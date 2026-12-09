#!/usr/bin/env python3
"""校验 catalog/awesome_cases.csv，并重建 awesome 案例图鉴与检索页。

用法：
    python scripts/build_awesome.py          # 校验 + 生成
    python scripts/build_awesome.py --check  # 只校验

事实源：
  - catalog/awesome_cases.csv              案例编号与元数据（唯一可写）
  - references/awesome_prompts.json        提示词全文（由 build_prompts.py 生成）

生成物：
  - AWESOME_GALLERY.md
  - references/awesome_cases.json
  - gallery/awesome.html                    可点开、可复制提示词的卡片检索页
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
PROMPTS = ROOT / "references" / "awesome_prompts.json"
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
<title>Awesome 案例资产 · 提示词卡片</title>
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
  .toggle { display:flex; align-items:center; gap:6px; font-size:12.5px; color:var(--muted); cursor:pointer; }
  main { padding:0 32px 40px; }
  #count { color:var(--muted); margin:4px 0 14px; }
  .grid { display:grid; gap:12px; grid-template-columns:repeat(auto-fill,minmax(210px,1fr)); }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:10px;
    overflow:hidden; cursor:pointer; outline:none; }
  .card:hover, .card:focus { border-color:var(--accent); }
  .card img { width:100%; height:170px; object-fit:cover; background:#eee; display:block; }
  .noimg { height:170px; background:#eee; display:grid; place-items:center;
    color:var(--muted); font-size:12px; }
  .card .body { padding:10px 12px 12px; }
  .card h3 { margin:0 0 4px; font-size:12.5px; line-height:1.4; }
  .meta { color:var(--muted); font-size:11.5px; }
  .snippet { margin-top:7px; font-size:11.5px; color:#55554f; line-height:1.5;
    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
  .foot { margin-top:9px; display:flex; justify-content:space-between; align-items:center; gap:6px; }
  .tag { font-size:11px; padding:2px 7px; border-radius:999px; white-space:nowrap; }
  .tag.yes { background:var(--accent-soft); color:var(--accent); }
  .tag.no { background:#f0efec; color:var(--muted); }
  .open { font-size:11px; color:var(--accent); white-space:nowrap; }
  .more { display:block; margin:22px auto; padding:10px 26px; border:1px solid var(--line);
    border-radius:8px; background:var(--panel); color:var(--accent); cursor:pointer; font:inherit; }
  .more[hidden] { display:none; }
  .overlay { position:fixed; inset:0; background:rgba(20,20,18,.55); z-index:50;
    display:flex; align-items:center; justify-content:center; padding:24px; }
  .overlay[hidden] { display:none; }
  .sheet { background:var(--panel); border-radius:12px; width:min(980px,100%); max-height:88vh;
    overflow:auto; box-shadow:0 18px 60px rgba(0,0,0,.22); }
  .sheet-top { display:flex; justify-content:space-between; align-items:flex-start; gap:16px;
    padding:18px 22px 14px; border-bottom:1px solid var(--line); }
  .sheet-top h2 { margin:0 0 4px; font-size:17px; }
  .close { border:0; background:transparent; font-size:26px; line-height:1;
    cursor:pointer; color:var(--muted); padding:0 4px; }
  .sheet-grid { display:grid; grid-template-columns:300px 1fr; }
  .sheet-img { padding:22px; border-right:1px solid var(--line); }
  .sheet-img img { width:100%; border-radius:8px; display:block; }
  .sheet-img img[hidden] { display:none; }
  .sheet-img .hint { margin-top:8px; font-size:11.5px; color:var(--muted); text-align:center; }
  .sheet-body { padding:18px 22px 26px; min-width:0; }
  .prompt-head { display:flex; justify-content:space-between; align-items:center; margin:18px 0 8px; gap:12px; }
  .prompt-head span { font-weight:500; }
  .copy { padding:7px 15px; border:1px solid var(--accent); background:var(--accent-soft);
    color:var(--accent); border-radius:7px; cursor:pointer; font:inherit; font-size:12.5px; }
  .copy.ok { background:var(--accent); color:#fff; }
  .copy[hidden] { display:none; }
  .prompt-box { margin:0; padding:14px 16px; background:#fafaf8; border:1px solid var(--line);
    border-radius:8px; font:12.5px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace;
    white-space:pre-wrap; word-break:break-word; max-height:46vh; overflow:auto; user-select:text; }
  .empty { color:var(--muted); font-size:13px; padding:16px; background:#fafaf8;
    border:1px dashed var(--line); border-radius:8px; }
  .src { margin-top:14px; font-size:12px; color:var(--muted); }
  .src a { color:var(--accent); text-decoration:none; }
  @media (max-width:720px) {
    .sheet-grid { grid-template-columns:1fr; }
    .sheet-img { border-right:0; border-bottom:1px solid var(--line); }
  }
  code { background:var(--accent-soft); color:var(--accent); padding:1px 5px; border-radius:4px; }
</style>
</head>
<body>
<header>
  <h1>Awesome 案例资产</h1>
  <div class="sub">__COUNT__ 条 · EvoLinkAI / freestylefly / buluslan · 点击卡片查看提示词全文并复制 · <a href="index.html">返回融合检索页</a> · <a href="upstream/index.html">上游原版画廊</a></div>
</header>
<div class="toolbar">
  <input id="q" type="search" placeholder="搜编号 / 标题 / 类别 / 提示词关键词，例如 cinematic、EV-0001、poster">
  <label class="toggle"><input type="checkbox" id="onlyp"> 只看有提示词</label>
  <div id="chips"></div>
</div>
<main>
  <div id="count"></div>
  <div class="grid" id="grid"></div>
  <button class="more" id="more" hidden></button>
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
        <div class="prompt-head"><span>提示词全文</span><button class="copy" id="d-copy">复制提示词</button></div>
        <pre class="prompt-box" id="d-prompt"></pre>
        <div class="empty" id="d-empty" hidden>上游原文未提供该案例的提示词，无法复制。可点左侧图片查看效果。</div>
        <div class="src" id="d-src"></div>
      </div>
    </div>
  </div>
</div>
<script>
const ENTRIES = __DATA__;
const CATS = __CATS__;
const PAGE = 60;
let active = "ALL", onlyp = false, shown = 0, current = [];
const q = document.getElementById("q"), grid = document.getElementById("grid"),
      count = document.getElementById("count"), chips = document.getElementById("chips"),
      more = document.getElementById("more"), ov = document.getElementById("ov");
function esc(s){ return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function has(e){ return !!(e.prompt && e.prompt.trim()); }
function renderChips(){
  chips.innerHTML = "";
  [["ALL","全部"],...CATS].forEach(([key,label])=>{
    const b = document.createElement("span");
    b.className = "chip" + (key === active ? " on" : ""); b.textContent = label;
    b.onclick = () => { active = key; renderChips(); render(true); };
    chips.appendChild(b);
  });
}
function cardHtml(e){
  const img = e.image
    ? '<img src="../' + esc(e.image) + '" loading="lazy" alt="">'
    : '<div class="noimg">暂无参考图</div>';
  const preview = has(e)
    ? e.prompt.replace(/\\s+/g," ").slice(0,72) + "…"
    : "（上游未提供提示词）";
  const tag = has(e)
    ? '<span class="tag yes">提示词 ' + e.prompt.length + ' 字</span>'
    : '<span class="tag no">无提示词</span>';
  return '<article class="card" data-id="' + esc(e.id) + '" tabindex="0">' + img +
    '<div class="body"><h3>' + esc(e.title) + '</h3>' +
    '<div class="meta"><code>' + esc(e.id) + '</code> ' + esc(e.category) + ' · 案例 ' + esc(e.case_no) + '</div>' +
    '<div class="snippet">' + esc(preview) + '</div>' +
    '<div class="foot">' + tag + '<span class="open">点开复制 →</span></div></div></article>';
}
function render(reset){
  if (reset) { shown = 0; grid.innerHTML = ""; }
  const term = q.value.trim().toLowerCase();
  current = ENTRIES.filter(e => {
    if (active !== "ALL" && e.category !== active) return false;
    if (onlyp && !has(e)) return false;
    if (!term) return true;
    return [e.id, e.title, e.category, e.case_no, e.source_repo, e.prompt]
      .join(" ").toLowerCase().includes(term);
  });
  const batch = current.slice(shown, shown + PAGE);
  grid.insertAdjacentHTML("beforeend", batch.map(cardHtml).join(""));
  shown += batch.length;
  count.textContent = "匹配 " + current.length + " / " + ENTRIES.length + " 条 · 已显示 " + shown + " 条";
  more.hidden = shown >= current.length;
  more.textContent = "加载更多（剩余 " + (current.length - shown) + " 条）";
}
function openDetail(id){
  const e = ENTRIES.find(x => x.id === id);
  if (!e) return;
  document.getElementById("d-title").textContent = e.title;
  document.getElementById("d-meta").textContent =
    e.id + " · " + e.category + " · 案例 " + e.case_no + " · " + e.source_repo;
  const img = document.getElementById("d-img"), link = document.getElementById("d-img-link");
  if (e.image) { img.src = "../" + e.image; img.hidden = false; link.href = "../" + e.image; }
  else { img.hidden = true; link.removeAttribute("href"); }
  const box = document.getElementById("d-prompt"), empty = document.getElementById("d-empty"),
        copy = document.getElementById("d-copy");
  if (has(e)) {
    box.textContent = e.prompt; box.hidden = false; empty.hidden = true;
    copy.hidden = false; copy.dataset.id = e.id; copy.textContent = "复制提示词";
    copy.classList.remove("ok");
  } else {
    box.hidden = true; empty.hidden = false; copy.hidden = true;
  }
  const src = document.getElementById("d-src");
  src.innerHTML = e.source_url
    ? '<a href="' + esc(e.source_url) + '" target="_blank" rel="noopener">查看上游原帖 ↗</a> · 提示词来源：' + esc(e.prompt_file || "—")
    : "提示词来源：" + esc(e.prompt_file || "—");
  ov.hidden = false; document.body.style.overflow = "hidden";
  document.getElementById("d-close").focus();
}
function closeDetail(){ ov.hidden = true; document.body.style.overflow = ""; }
function fallbackCopy(text, ok, fail){
  const ta = document.createElement("textarea");
  ta.value = text; ta.setAttribute("readonly", "");
  ta.style.position = "fixed"; ta.style.top = "-1000px"; ta.style.opacity = "0";
  document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, ta.value.length);
  let done = false;
  try { done = document.execCommand("copy"); } catch (err) { done = false; }
  document.body.removeChild(ta);
  done ? ok() : fail();
}
function copyPrompt(btn){
  const e = ENTRIES.find(x => x.id === btn.dataset.id);
  if (!e || !has(e)) return;
  const ok = () => { btn.textContent = "已复制 ✓"; btn.classList.add("ok");
    setTimeout(() => { btn.textContent = "复制提示词"; btn.classList.remove("ok"); }, 1600); };
  const fail = () => {
    const box = document.getElementById("d-prompt");
    try {
      const sel = window.getSelection(), range = document.createRange();
      range.selectNodeContents(box); sel.removeAllRanges(); sel.addRange(range);
    } catch (err) {}
    btn.textContent = "已选中，按 Ctrl+C";
    setTimeout(() => { btn.textContent = "复制提示词"; }, 2600);
  };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(e.prompt).then(ok).catch(() => fallbackCopy(e.prompt, ok, fail));
  } else fallbackCopy(e.prompt, ok, fail);
}
grid.addEventListener("click", ev => { const c = ev.target.closest(".card"); if (c) openDetail(c.dataset.id); });
grid.addEventListener("keydown", ev => {
  if (ev.key === "Enter" || ev.key === " ") {
    const c = ev.target.closest(".card");
    if (c) { ev.preventDefault(); openDetail(c.dataset.id); }
  }
});
q.addEventListener("input", () => render(true));
document.getElementById("onlyp").addEventListener("change", ev => { onlyp = ev.target.checked; render(true); });
more.addEventListener("click", () => render(false));
ov.addEventListener("click", ev => { if (ev.target === ov) closeDetail(); });
document.getElementById("d-close").addEventListener("click", closeDetail);
document.getElementById("d-copy").addEventListener("click", function(){ copyPrompt(this); });
document.addEventListener("keydown", ev => { if (ev.key === "Escape" && !ov.hidden) closeDetail(); });
renderChips(); render(true);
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


def load_prompts() -> dict[str, str]:
    if not PROMPTS.is_file():
        raise ValueError("缺少 references/awesome_prompts.json，请先运行 python scripts/build_prompts.py")
    data = json.loads(PROMPTS.read_text(encoding="utf-8"))
    return {x["id"]: (x.get("prompt") or "").strip() for x in data}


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
    try:
        prompts = load_prompts()
    except ValueError as exc:
        errors.append(str(exc))
        return errors
    missing = [r["id"] for r in rows if r["id"] not in prompts]
    if missing:
        errors.append(f"提示词索引缺少 {len(missing)} 条：{', '.join(missing[:8])}")
    return errors


def build_markdown(rows: list[dict], prompts: dict[str, str]) -> str:
    groups = OrderedDict()
    for r in rows:
        repo = r["source_repo"].split("/")[0]
        groups.setdefault((repo, r["category"]), []).append(r)
    filled = sum(1 for r in rows if prompts.get(r["id"], "").strip())
    lines = ["<!-- 自动生成，请勿手改。数据源：catalog/awesome_cases.csv + references/awesome_prompts.json -->", "",
             "# Awesome 案例资产图鉴", "",
             f"共 **{len(rows)}** 条，来自 EvoLinkAI / freestylefly / buluslan，按来源与类别分组。", "",
             f"其中 **{filled}** 条含提示词全文，可在 [`gallery/awesome.html`](gallery/awesome.html) 点开卡片查看并一键复制。", "",
             "图片统一 512px WebP；提示词全文见 `references/awesome_prompts.json`。", ""]
    for (repo, category), items in groups.items():
        lines.extend([f"## {repo} · {category}（{len(items)}）", "",
                      "| 编号 | 标题 | 案例号 | 参考图 | 提示词 |", "| :--- | :--- | :--- | :--- | :--- |"])
        for r in items:
            img = f"[查看]({r['image']})" if r["image"] else "—"
            p = prompts.get(r["id"], "").strip()
            pcell = f"有（{len(p)} 字）" if p else "—"
            lines.append(f"| {r['id']} | {r['title'].replace('|', '\\|')} | {r['case_no']} | {img} | {pcell} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_browser(rows: list[dict], prompts: dict[str, str]) -> str:
    cats = list(OrderedDict.fromkeys(r["category"] for r in rows))
    data = json.dumps(
        [{"id": r["id"], "title": r["title"], "category": r["category"],
          "case_no": r["case_no"], "source_repo": r["source_repo"], "image": r["image"],
          "source_url": r["source_url"], "prompt_file": r["prompt_file"],
          "status": r["status"], "prompt": prompts.get(r["id"], "")}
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
    prompts = load_prompts()
    filled = sum(1 for r in rows if prompts.get(r["id"], "").strip())
    if check_only:
        print(f"[OK] {len(rows)} 条校验通过，其中 {filled} 条含提示词全文")
        return 0
    for path, content in (
        (GALLERY_MD, build_markdown(rows, prompts)),
        (INDEX_JSON, json.dumps(rows, ensure_ascii=False, indent=2) + "\n"),
        (BROWSER, build_browser(rows, prompts)),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"[OK] 已生成 {path.relative_to(ROOT)}")
    by_repo = Counter(r["source_repo"].split("/")[0] for r in rows)
    print(f"[OK] 校验通过：{len(rows)} 条（{dict(by_repo)}），{filled} 条含提示词")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
