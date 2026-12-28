"""HTML の <pre> に色を付ける。Blood は Pygments の Rust 規則で代用する。
使い方: python3 highlight.py a.html b.html ...（上書き。何度実行しても同じ結果）"""
import html, re, sys
from pathlib import Path
from pygments.lexers import get_lexer_by_name
from pygments.token import Comment, Keyword, Name, Number, String

# Rust に無い Blood の語だけ、キーワードとして足す
BLOOD = set("needs fails provide test namespace is catch linear priv view fail layer service defer errdefer invariant requires ensures assert".split())
# Blood はフィールドをカンマで区切らないので、Rust 規則は次の行の語まで型と見なす。語そのもので判定し直す
RUST = set("pub fn let mut move struct enum trait impl type where match if else for in loop while return const".split())
PRIM = re.compile(r"(u|i)(8|16|32|64)|f(32|64)|bool|str")
CSS = """<style id="hl">.hl-k{color:#9a2458}.hl-s{color:#0a684b}.hl-n{color:#1a56c0}.hl-c{color:#5a687a}.hl-t{color:#7d4a00}.hl-f{color:#5b3fb5}
@media(prefers-color-scheme:dark){.hl-k{color:#ff93b8}.hl-s{color:#7fd6a8}.hl-n{color:#8ab4ff}.hl-c{color:#9caabc}.hl-t{color:#f0b860}.hl-f{color:#c3b0ff}}</style>"""


def lang(attrs, code):
    m = re.search(r"language-(\w+)", attrs)
    if m:
        return {"blood": "rust", "text": None}.get(m[1], m[1])
    if 'class="err"' in attrs or re.match(r"stateDiagram|MIT License|\$ ", code):
        return None
    for start, name in (("import SwiftUI", "swift"), ("import 'package:", "dart"), ("<!doctype", "html"),
                        ('{\n  "name"', "json"), ("const {", "js"), ("let count = 0;", "js"), ("# ", "bash")):
        if code.startswith(start):
            return name
    return "rust"


def cls(tok, val, rust):
    if rust and (tok in Name or tok in Keyword):
        if val in BLOOD | RUST:
            return "k"
        if PRIM.fullmatch(val):
            return "t"
        if tok in Name.Class and not val[:1].isupper():
            return None
    if tok in Keyword.Type or tok in Name.Class or (tok in Name and val[:1].isupper()):
        return "t"
    for t, c in ((Comment, "c"), (Keyword, "k"), (Name.Tag, "k"), (String, "s"), (Number, "n"), (Name.Function, "f")):
        if tok in t:
            return c


def paint(text, name):
    out = []
    toks = list(get_lexer_by_name(name, stripnl=False, ensurenl=False).get_tokens(html.unescape(text) + "\n"))
    toks[-1] = (toks[-1][0], toks[-1][1][:-1])  # 行コメントの判定用に足した改行を戻す
    for tok, val in toks:
        c = cls(tok, val, name == "rust")
        val = html.escape(val, quote=False)
        out.append(f'<span class="hl-{c}">{val}</span>' if c and val else val)
    return "".join(out)


def pre(m):
    body = re.sub(r'<span class="hl-\w">([^<]*)</span>', r"\1", m[2])
    plain = html.unescape(re.sub(r"<[^>]+>", "", body))
    name = lang(m[1] + "".join(re.findall(r"<code[^>]*>", body)), plain)
    if name:  # <del> などの既存タグは残し、文字の部分だけ塗る
        body = "".join(p if p.startswith("<") else paint(p, name) for p in re.split(r"(<[^>]+>)", body) if p)
        assert html.unescape(re.sub(r"<[^>]+>", "", body)) == plain, plain[:80]
    return f"<pre{m[1]}>{body}</pre>"


def page(doc):
    doc = doc.replace(CSS, "")
    new = re.sub(r"<pre([^>]*)>(.*?)</pre>", pre, doc, flags=re.S)
    return new.replace("</style>", "</style>" + CSS, 1) if 'class="hl-' in new else doc


for f in map(Path, sys.argv[1:]):
    t = f.read_text(encoding="utf-8")
    if 'srcdoc="' in t:  # まとめページは、中の各ページを塗る
        t = re.sub(r'srcdoc="([^"]*)"', lambda m: f'srcdoc="{html.escape(page(html.unescape(m[1])))}"', t)
    else:
        t = page(t)
    f.write_text(t, encoding="utf-8")
