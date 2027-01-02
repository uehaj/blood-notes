#!/usr/bin/env python3
"""複数のHTML/Markdown文書を、1枚の自己完結HTMLにバンドルする単独スクリプト。

    python3 build_bundle.py manifest.json -o out.html

- 各文書は iframe srcdoc として埋め込む（CSSが文書ごとに完全隔離される）
- ページ切替はハッシュ（#<id>）。ファイル名がランダムに変わっても壊れない
- 文書間リンク（マニフェスト記載ファイルのbasenameへのリンク）はクリック横取りで
  ページ切替に変換。外部URLは新タブ。その他のローカルリンクは無効化
- 目次ページはマニフェストから自動生成される
- .md はこのスクリプト内でHTML化する（要: pip install markdown）
- 文書内の <img src="..."> がローカル画像を指す場合、data:URL（base64）に
  インライン化する（元ファイルの場所を基準に解決。見つからなければ警告して残す）

manifest.json の形式:
{
  "title": "バンドル全体のタイトル",
  "subtitle": "目次ページに出す説明（省略可）",
  "initial": "home",                     // 初期表示ページid（省略時 home）
  "quick": ["home", "easy", "plan"],     // 上部バーのクイックリンク（省略可）
  "pages": [
    {"id": "easy", "group": "計画", "label": "やさしい解説",
     "desc": "目次カードに出す説明", "file": "相対または絶対パス(.html/.md)"}
  ]
}
ファイルの相対パスはマニフェストのある場所を基準に解決する。
"""
import argparse
import base64
import html as H
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

IMG_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml",
            ".bmp": "image/bmp", ".ico": "image/x-icon", ".avif": "image/avif"}


def inline_images(doc: str, base_dir: Path) -> str:
    """<img src="..."> のローカル参照を data:URL に置換する。"""
    def repl(m: re.Match) -> str:
        src = m.group(2)
        if re.match(r"^(https?:|data:|//)", src):
            return m.group(0)
        path = (base_dir / unquote(src.split("#")[0].split("?")[0])).resolve()
        mime = IMG_MIME.get(path.suffix.lower())
        if not path.is_file() or not mime:
            print(f"warning: 画像をインライン化できません: {src} (基準: {base_dir})",
                  file=sys.stderr)
            return m.group(0)
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"{m.group(1)}data:{mime};base64,{b64}{m.group(3)}"

    return re.sub(r'(<img\b[^>]*?\bsrc\s*=\s*["\'])([^"\']+)(["\'])',
                  repl, doc, flags=re.IGNORECASE)

DOC_CSS = """
:root { --fg:#1c1718; --bg:#fdfbfa; --accent:#b5152f; --border:#e0d3d2; --code-bg:#f6f0ef; }
@media (prefers-color-scheme: dark) {
  :root { --fg:#f1ecea; --bg:#0b0b0b; --accent:#ff5c70; --border:#3a3130; --code-bg:#1a1716; }
}
* { box-sizing: border-box; }
body { margin:0; padding:2rem 1rem; background:var(--bg); color:var(--fg);
  font-family:"Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic",sans-serif;
  line-height:1.85; font-size:15.5px; }
main { max-width: 860px; margin: 0 auto; }
h1,h2,h3,h4 { line-height:1.4; color:var(--accent); }
h1 { font-size:1.7rem; border-bottom:3px solid var(--accent); padding-bottom:.4rem; }
h2 { font-size:1.35rem; border-bottom:1px solid var(--border); padding-bottom:.25rem; margin-top:2.5rem; }
h3 { font-size:1.12rem; margin-top:2rem; }
a { color:var(--accent); }
code { background:var(--code-bg); padding:.15em .4em; border-radius:4px;
  font-family:"SF Mono",Menlo,monospace; font-size:.88em; }
pre { background:var(--code-bg); padding:1rem; border-radius:8px; overflow-x:auto; }
pre code { background:none; padding:0; }
table { border-collapse:collapse; margin:1rem 0; display:block; overflow-x:auto; max-width:100%; }
th,td { border:1px solid var(--border); padding:.45rem .7rem; text-align:left; vertical-align:top; }
th { background:var(--code-bg); }
blockquote { border-left:4px solid var(--accent); margin:1rem 0; padding:.2rem 1rem; opacity:.9; }
.card { border:1px solid var(--border); border-radius:10px; padding:1rem 1.3rem; margin:.8rem 0; }
.card a { font-size:1.05rem; font-weight:600; text-decoration:none; }
.card p { margin:.3rem 0 0; font-size:.88rem; opacity:.85; }
.sec { margin-top:2rem; font-size:.95rem; font-weight:700; color:var(--accent); letter-spacing:.05em; }
"""

CHILD_SCRIPT_TPL = """
<script>
(function(){
  var MAP = %s;
  document.addEventListener('click', function(e){
    var a = e.target && e.target.closest ? e.target.closest('a') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    if (a.className === 'perma') { if (e.metaKey || e.ctrlKey || e.shiftKey) return; href = '#' + a.dataset.id; }  // 題の前の「#」。ふつうに押したら、この画面の中で移る
    if (href.charAt(0) === '#') { e.preventDefault(); parent.postMessage({fnNav: href}, '*'); return; }
    var base = href.split('#')[0].split('?')[0].split('/').pop(), sec = href.split('#')[1];
    if (MAP[base]) { e.preventDefault(); parent.postMessage({fnNav: MAP[base] + (sec ? '/' + sec : '')}, '*'); }  // 節の id も渡す
    else if (/^https?:/.test(href)) { a.target = '_blank'; }
    else { e.preventDefault(); }
  }, true);
})();
</script>
"""


def doc_page(title: str, body: str) -> str:
    return (f'<!DOCTYPE html>\n<html lang="ja"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{H.escape(title)}</title><style>{DOC_CSS}</style></head>\n'
            f'<body><main>{body}</main></body></html>')


def md_to_html(path: Path, title: str) -> str:
    try:
        import markdown
    except ImportError:
        sys.exit(f"error: {path} は .md ですが markdown モジュールがありません。"
                 " `pip install markdown` を実行してください。")
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "attr_list"])
    return doc_page(title, md.convert(path.read_text(encoding="utf-8")))


def build_home(manifest: dict) -> str:
    parts = [f'<h1>{H.escape(manifest["title"])}</h1>']
    if manifest.get("subtitle"):
        parts.append(f'<p>{H.escape(manifest["subtitle"])}</p>')
    group = None
    for pg in manifest["pages"]:
        if pg.get("group") != group:
            group = pg.get("group")
            if group:
                parts.append(f'<div class="sec">{H.escape(group)}</div>')
        desc = H.escape(pg.get("desc", ""))
        fname = H.escape(Path(pg["file"]).name)
        parts.append(f'<div class="card"><a href="{H.escape(Path(pg["file"]).name)}">'
                     f'{H.escape(pg["label"])}</a><p>{desc}　<code>{fname}</code></p></div>')
    return doc_page(manifest["title"], "".join(parts))


def build(manifest_path: Path, out_path: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent
    pages = manifest["pages"]
    ids = ["home"] + [p["id"] for p in pages]
    if len(set(ids)) != len(ids):
        sys.exit("error: ページidが重複しています")

    linkmap = {"index.html": "home"}
    for pg in pages:
        name = Path(pg["file"]).name
        linkmap[name] = pg["id"]
        if name.endswith(".md"):
            linkmap[name[:-3] + ".html"] = pg["id"]  # md→html済みリンクにも対応
    child_script = CHILD_SCRIPT_TPL % json.dumps(linkmap, ensure_ascii=False)

    def embed(doc: str) -> str:
        if "</body>" in doc:
            doc = doc.replace("</body>", child_script + "</body>", 1)
        else:
            doc += child_script
        return H.escape(doc, quote=True)

    iframes = [f'<iframe id="pg-home" title="目次" srcdoc="{embed(build_home(manifest))}"></iframe>']
    options = ['<option value="home">目次</option>']
    group = None
    for pg in pages:
        src = (base / pg["file"]).resolve() if not Path(pg["file"]).is_absolute() else Path(pg["file"])
        if not src.exists():
            sys.exit(f"error: 入力ファイルがありません: {src}")
        doc = md_to_html(src, pg["label"]) if src.suffix == ".md" else src.read_text(encoding="utf-8")
        doc = inline_images(doc, src.parent)
        iframes.append(f'<iframe id="pg-{pg["id"]}" title="{H.escape(pg["label"])}" '
                       f'srcdoc="{embed(doc)}"></iframe>')
        if pg.get("group") != group:
            if group is not None:
                options.append("</optgroup>")
            group = pg.get("group")
            if group:
                options.append(f'<optgroup label="{H.escape(group)}">')
        options.append(f'<option value="{pg["id"]}">{H.escape(pg["label"])}</option>')
    if group:
        options.append("</optgroup>")

    quick = manifest.get("quick", ids[:3])
    labels = {"home": "目次", **{p["id"]: p["label"] for p in pages}}
    quick_html = "".join(f'<a href="#{q}" data-pid="{q}">{H.escape(labels[q])}</a>'
                         for q in quick if q in labels)
    initial = manifest.get("initial", "home")

    shell = f"""<!DOCTYPE html>
<html lang="{manifest.get("lang", "ja")}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(manifest["title"])}</title>
<style>
:root {{ --fg:#1c1718; --bg:#fdfbfa; --accent:#b5152f; --border:#e0d3d2; --bar:#f6f0ef; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --fg:#f1ecea; --bg:#0b0b0b; --accent:#ff5c70; --border:#3a3130; --bar:#141212; }}
}}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; height:100%; background:var(--bg); color:var(--fg);
  font-family:"Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic",sans-serif; }}
header {{ display:flex; align-items:center; gap:.8rem; flex-wrap:wrap;
  padding:.55rem .9rem; background:var(--bar); border-bottom:1px solid var(--border); }}
header .title {{ font-weight:700; font-size:.95rem; color:var(--accent); }}
header select {{ font-size:.9rem; padding:.3rem .4rem; max-width:60vw;
  background:var(--bg); color:var(--fg); border:1px solid var(--border); border-radius:6px; }}
header .quick {{ display:flex; gap:.4rem; }}
header .quick a {{ font-size:.8rem; text-decoration:none; color:var(--accent);
  border:1px solid var(--border); border-radius:999px; padding:.2rem .7rem; }}
header .quick a.on {{ background:var(--accent); color:var(--bg); border-color:var(--accent); }}
main {{ position:absolute; top:var(--hh,52px); bottom:0; left:0; right:0; }}
iframe {{ display:none; width:100%; height:100%; border:0; background:var(--bg); }}
iframe.show {{ display:block; }}
</style></head>
<body>
<header id="hd">
  <span class="title">{H.escape(manifest["title"])}</span>
  <select id="sel" aria-label="文書の選択">{''.join(options)}</select>
  <nav class="quick">{quick_html}</nav>
</header>
<main>{''.join(iframes)}</main>
<script>
(function(){{
  var ids = {json.dumps(ids)};
  var sel = document.getElementById('sel');
  function fit(){{ document.documentElement.style.setProperty('--hh',
    document.getElementById('hd').offsetHeight + 'px'); }}
  function show(id){{
    if (ids.indexOf(id) < 0) id = {json.dumps(initial)};
    ids.forEach(function(p){{
      document.getElementById('pg-' + p).classList.toggle('show', p === id); }});
    sel.value = id;
    document.querySelectorAll('.quick a').forEach(function(a){{
      a.classList.toggle('on', a.dataset.pid === id); }});
    if (location.hash.slice(1) !== id)
      history.replaceState(null, '', '#' + id);
  }}
  sel.addEventListener('change', function(){{ show(sel.value); }});
  window.addEventListener('hashchange', function(){{ show(location.hash.slice(1)); }});
  window.addEventListener('message', function(e){{
    if (e.data && e.data.fnNav) show(String(e.data.fnNav)); }});
  window.addEventListener('resize', fit);
  fit();
  show(location.hash.slice(1) || {json.dumps(initial)});
}})();
</script>
</body></html>"""

    out_path.write_text(shell, encoding="utf-8")
    print(f"wrote {out_path} ({out_path.stat().st_size/1024:.0f} KB, {len(ids)} pages)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="複数HTML/MDを1枚の自己完結HTMLへバンドルする")
    ap.add_argument("manifest", type=Path, help="manifest.json のパス")
    ap.add_argument("-o", "--out", type=Path, required=True, help="出力HTMLパス")
    args = ap.parse_args()
    build(args.manifest, args.out)
