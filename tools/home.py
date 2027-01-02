"""目次ページの中身を作る。build.py から呼ぶ。
ART は記事ごとの小さな絵（128×64 の SVG）。新しい記事には絵を1つ足す。無ければ題の頭文字を出す。"""
import html
import json
import pathlib

import en
from deco import DROP
from share import share

# クラス: l=線 f=塗り(薄い) s=塗り(濃い) d=点線 t=文字 w=濃い塗りの上の文字
def box(x, y, w, h, c="f", r=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{c}"/>'


def txt(x, y, s, size=13, c="t"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{c}">{html.escape(s)}</text>'


def line(d, c="l"):
    return f'<path d="{d}" class="{c}"/>'


def arrow(x1, y1, x2, y2, c="l"):
    return f'<path d="M{x1} {y1}L{x2} {y2}" class="{c}" marker-end="url(#a)"/>'


def dot(x, y, r=5, c="s"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" class="{c}"/>'


OK = "l3 4 6-8"
NG = "l7 7m0-7l-7 7"
ART = {
    "tutorial": box(20, 6, 88, 52) + line("M20 18H108") + txt(42, 38, "$ _") + box(58, 28, 40, 6, "s", 2) + box(58, 40, 26, 6, "s", 2),
    "shapes": dot(26, 32, 14, "d") + box(50, 18, 28, 28, "s", 2) + box(88, 22, 34, 20, "f", 2),
    "text": txt(26, 42, "あ", 32) + arrow(46, 32, 58, 32) + "".join(box(62 + i * 21, 21, 19, 22) + txt(71.5 + i * 21, 36, s, 10) for i, s in enumerate(["E3", "81", "82"])),
    "containers": "".join(box(8 + i * 18, 8, 18, 20, "f", 1) + txt(17 + i * 18, 23, str(i + 1), 12) for i in range(6)) + box(20, 38, 30, 20, "s") + arrow(52, 48, 72, 48) + box(77, 38, 30, 20),
    "closures": txt(64, 40, "{ x => x+1 }", 14),
    "traits": box(14, 10, 26, 18, "s") + dot(27, 47, 10, "s") + line("M42 19H64V47H40M64 32H78") + box(80, 18, 36, 28) + txt(98, 37, "T", 15),
    "codegen": box(8, 14, 34, 36, "f") + line("M15 24H35M15 32H35M15 40H28") + arrow(46, 32, 70, 32) + txt(58, 22, "@", 15) + "".join(box(76 + i * 6, 10 + i * 8, 34, 28, "s" if i == 2 else "f", 2) for i in range(3)),
    "borrow": box(10, 18, 32, 28, "s") + arrow(46, 25, 82, 25) + arrow(82, 41, 48, 41, "l d") + box(87, 18, 32, 28, "d"),
    "cleanup": "".join(line(f"M{18 + i * 14} 56V{12 + i * 13}H{110 - i * 14}V56") for i in range(3)) + "".join(txt(25 + i * 14, 56, str(i + 1), 9) + txt(103 - i * 14, 56, str(i + 1), 9) for i in range(3)),
    "box": box(10, 23, 24, 18, "s", 4) + dot(22, 32, 3, "f") + arrow(38, 32, 60, 32) + line("M68 22L94 10L120 22V46L94 58L68 46Z", "f") + line("M68 22L94 34L120 22M94 34V58"),
    "failures": dot(16, 32) + line("M21 32H50C66 32 62 16 80 16H92") + line("M50 32C66 32 62 48 80 48H92") + dot(104, 16, 11, "f") + line("M100 16" + OK) + dot(104, 48, 11, "s") + line("M100.500 44.500" + NG, "w"),
    "effects": box(46, 14, 36, 36, "s") + txt(64, 37, "f", 17, "w") + arrow(82, 24, 98, 24) + arrow(82, 40, 98, 40) + box(103, 14, 18, 16) + box(103, 34, 18, 16, "d") + arrow(12, 32, 40, 32),
    "files": line("M42 6H76L90 20V58H42Z", "f") + line("M76 6V20H90") + txt(66, 45, "{ }", 18),
    "packages": line("M64 6L94 18V44L64 58L34 44V18Z", "f") + line("M34 18L64 31L94 18M64 31V58"),
    "concurrency": dot(14, 32) + "".join(line(f"M19 32C36 32 34 {y} 48 {y}H80C94 {y} 92 32 108 32") + box(52, y - 6, 24, 12, "s", 3) for y in (12, 32, 52)) + dot(112, 32),
    "refinement": line("M10 34H118", "l d") + line("M24 34H86", "thick") + dot(24, 34) + dot(86, 34) + txt(24, 56, "0", 11) + txt(86, 56, "100", 11) + line("M103 17" + NG),
    "contracts": box(46, 16, 36, 32, "s") + txt(64, 37, "f", 16, "w") + arrow(26, 32, 41, 32) + arrow(82, 32, 97, 32) + line("M12 32" + OK) + line("M106 32" + OK),
    "const": txt(32, 38, "60*60", 14) + arrow(57, 33, 74, 33) + box(80, 18, 42, 28, "s") + txt(101, 37, "3600", 14, "w"),
    "testing": "".join(box(32, y, 13, 13, "f", 3) + box(53, y + 3, w, 6, "s", 2) for y, w in ((6, 44), (25, 32), (44, 40))) + line("M34.500 12" + OK) + line("M34.500 31" + OK) + line("M35 47" + NG),
    "perf": line("M28 50A36 36 0 1 1 100 50", "f") + line("M64 46L86 24", "thick") + dot(64, 46, 5) + line("M36 36L41 39M64 14V20M92 36L87 39"),
    "chart": dot(64, 6, 4) + line("M64 10V18") + box(48, 18, 32, 13, "s", 4) + arrow(56, 31, 36, 45) + arrow(72, 31, 92, 45) + box(14, 47, 34, 13, "f", 4) + box(80, 47, 34, 13, "f", 4),
    "statechart": line("M54 28V20a10 10 0 0 1 20 0V28") + box(47, 28, 34, 26, "s") + dot(64, 41, 4, "f") + '<path d="M38 50A28 28 0 0 1 36 18" class="l" marker-end="url(#a)"/><path d="M90 18A28 28 0 0 1 92 50" class="l" marker-end="url(#a)"/>',
    "ui": box(22, 6, 84, 52) + line("M22 18H106") + dot(29, 12, 2) + dot(36, 12, 2) + box(44, 30, 40, 16, "s", 8) + line("M76 40L90 46L84 48L81 55Z", "f"),
    "cui": box(22, 6, 84, 52, "s") + txt(38, 24, "$ _", 12, "w") + box(32, 34, 28, 14, "f", 2) + box(68, 34, 28, 14, "f", 2),
    "args": box(8, 16, 46, 32) + txt(31, 37, "Rust", 14) + line("M60 28H68M60 36H68M67 22L61 42") + box(74, 16, 46, 32, "s") + txt(97, 37, "Blood", 14, "w"),
    "missing": box(22, 14, 84, 36, "d") + txt(64, 37, "import", 15) + line("M30 44L98 20"),
    "attributes": txt(64, 47, "@", 42),
    "clauses": txt(28, 38, "fn f()", 14) + box(56, 8, 62, 14, "f", 7) + txt(87, 19, "needs", 10) + box(56, 26, 62, 14, "s", 7) + txt(87, 37, "fails", 10, "w") + box(56, 44, 62, 14, "f", 7) + txt(87, 55, "requires", 10),
    "symbols": txt(26, 42, "?", 28) + txt(62, 42, "??", 28) + txt(102, 41, "=>", 24),
    "errors": line("M64 6L96 58H32Z", "f") + line("M64 24V40", "thick") + dot(64, 49, 3),
    "when": line("M14 28H114") + "".join(dot(x, 28, 7, c) + txt(x, 54, s, 10) for x, c, s in ((24, "s", "check"), (64, "f", "test"), (104, "f", "run"))),
    "changes": box(6, 20, 44, 24, "f", 4) + txt(28, 36, ".23", 13) + arrow(55, 32, 73, 32) + box(78, 20, 44, 24, "s", 4) + txt(100, 36, ".30", 13, "w"),
    "impression": line("M30 8H98V40H62L50 52V40H30Z", "f") + line("M42 20H86M42 29H74"),
    "uncovered": box(14, 12, 28, 40, "s") + box(50, 12, 28, 40, "f") + box(86, 12, 28, 40, "d") + txt(100, 39, "?", 20),
    "library": "".join(box(x, y, w, 56 - y, c, 2) for x, y, w, c in ((30, 12, 13, "s"), (45, 8, 10, "f"), (57, 16, 15, "s"), (74, 10, 11, "f"), (87, 14, 12, "s"))) + line("M22 58H108"),
}

# 部の番号の横に出す一言。
LEAD = {
    "まず動かす": "小さなコマンドを1つ作る",
    "値と型を作る": "データをどう表すか",
    "持ち主と借用": "値は誰のものか",
    "失敗と外の世界": "思いどおりにいかないとき",
    "間違いを見つける": "動かす前に、どこまで分かるか",
    "画面を作る": "窓、ブラウザ、ターミナル",
    "ほかの言語から来た人へ": "知っている言葉との違い",
    "早見表": "困ったときに引く",
    "まとめ": "使ってみた感想と、まだのこと",
}
HUES = [350, 12, 332, 22, 0, 342, 16, 326]  # 赤系統

ROUTES = [  # (あなたが, 読む順番)
    ("初めて触る", ["tutorial", "shapes", "borrow"]),
    ("Rust を知っている", ["args", "missing", "effects"]),
    ("間違いを減らしたい", ["refinement", "contracts", "testing"]),
    ("エラーで止まっている", ["errors"]),
]

# 目次の先頭に出す、言語の説明と来歴。事実は公式の README、変更履歴、GitHub の記録（2026-12-28 時点）による。
INTRO = """<section class="intro">
<p><b>Blood は、ネイティブコードと WebAssembly にコンパイルする、汎用のプログラミング言語です。</b>公式の説明によると、ガベージコレクタを使わず、値の持ち主をコンパイル時に調べて、メモリの安全を守ることを目指しています（0.0.30 の検査にもまだ漏れがあると、開発元が書いています）。文法は Rust によく似ていますが、より平明に書けるように、改良が施されています。たとえば、読むだけの引数を渡すときに <code>&amp;</code> は要りません。型付きエフェクト、refinement 型、時相論理を使ったモデル検査（公式パッケージ）などの、さまざまな工夫が取り入れられています。</p>
<p class="past"><b>来歴：</b><a href="https://github.com/anomalyco/opencode">OpenCode</a> の開発元 Anomaly が、2026年12月に<a href="https://github.com/anomalyco/blood">公開</a>しました。まだ 1.0 より前で、書き方は変わることがあります。</p>
<p class="past"><b>兄弟サイト：</b><a href="https://uehaj.github.io/rattle-notes/">Rattle ノート</a></p>
</section>"""

CSS = """<style>
main{max-width:1060px}
.top{display:flex;align-items:baseline;gap:1rem;flex-wrap:wrap;margin:.4rem 0 1rem}
.top h1{font-size:2.3rem;border:0;margin:0;padding:0;letter-spacing:-.01em}.top p{margin:0;opacity:.8}
.intro{margin:0 0 1.2rem;max-width:52rem;line-height:1.85}.intro p{margin:0 0 .7rem}.intro .past{font-size:.88rem}
.intro>p:first-child>b:first-child{display:block;margin-bottom:.4rem;font-size:clamp(1.2rem,.95rem + 1.1vw,1.5rem);line-height:1.5;text-wrap:balance;word-break:auto-phrase}
.note{border-left:5px solid #d08700;background:color-mix(in srgb,#d08700 11%,var(--bg));border-radius:6px;padding:.7rem 1.1rem;font-size:.88rem;line-height:1.7}
.note p{margin:.3rem 0}.note ul{margin:.5rem 0;padding-left:1.3em}.note summary{cursor:pointer}
.go{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:.8rem;margin:1.4rem 0 2.6rem}
.go section{border:1px solid var(--border);border-radius:12px;padding:.9rem 1.1rem}
.go h2{font-size:.98rem;border:0;margin:0 0 .5rem;padding:0;color:var(--fg)}
.go ol{list-style:none;margin:0;padding:0}.go li{position:relative;padding:.2rem 0 .2rem 1.5rem;font-size:.92rem;line-height:1.5}
.go li:before{content:"";z-index:1;position:absolute;left:.25rem;top:.62rem;width:.6rem;height:.6rem;border-radius:50%;background:var(--accent)}
.go li:not(:last-child):after{content:"";position:absolute;left:.5rem;top:1.1rem;bottom:-.7rem;width:2px;background:var(--border)}
.part{--c:hsl(var(--h) 62% 38%);display:grid;grid-template-columns:172px 1fr;gap:1.2rem;padding:1.5rem 0;border-top:1px solid var(--border)}
.part>header{color:var(--c)}.part .n{font-size:3.1rem;font-weight:800;line-height:1;display:block;letter-spacing:-.04em}
.part h2{color:inherit;font-size:1.12rem;border:0;margin:.45rem 0 .2rem;padding:0}.part header p{margin:0;font-size:.84rem;line-height:1.6;color:var(--fg);opacity:.8}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:.8rem}
.tile{display:block;border:1px solid var(--border);border-radius:12px;overflow:hidden;text-decoration:none;color:var(--fg);transition:border-color .15s,transform .15s}
.tile:hover,.tile:focus-visible{border-color:var(--c);transform:translateY(-2px)}
.tile .pic{display:block;background:color-mix(in srgb,var(--c) 9%,var(--bg));color:var(--c);padding:.7rem 0}
.tile svg{display:block;width:150px;height:75px;margin:0 auto}
.tile .pic.no{font-size:2rem;font-weight:800;text-align:center;height:calc(75px + 1.4rem)}
.tile b{display:block;padding:.65rem .9rem 0;line-height:1.4}.tile small{display:block;padding:.2rem .9rem .8rem;font-size:.8rem;line-height:1.6;opacity:.82}
.new{display:inline-block;margin-left:.3rem;padding:.1rem .45rem;border-radius:999px;background:#15803d;color:#fff;font-size:.68rem;font-weight:700;line-height:1.4;letter-spacing:.04em;vertical-align:.12em}
.l,.d,.f,.thick,path.w{stroke:var(--c);stroke-width:2;fill:none;stroke-linecap:round;stroke-linejoin:round}
.f{fill:color-mix(in srgb,var(--c) 16%,var(--bg))}.d{stroke-dasharray:4 4}.s{fill:var(--c)}.thick{stroke-width:5}path.w{stroke:var(--bg)}
svg text{font-family:"SF Mono",Menlo,"Hiragino Sans",monospace;font-weight:700;text-anchor:middle;fill:var(--c)}svg text.w{fill:var(--bg)}
@media(prefers-color-scheme:dark){.part{--c:hsl(var(--h) 65% 70%)}}
@media(max-width:700px){.part{grid-template-columns:1fr;gap:.8rem}.part>header{display:grid;grid-template-columns:auto 1fr;column-gap:.8rem;align-items:center}.part .n{font-size:2.3rem;grid-row:1/3}.part h2{margin:0}.tiles{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.tile svg{width:120px;height:60px}}
@media(prefers-reduced-motion:reduce){.tile{transition:none}.tile:hover{transform:none}}
</style>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><marker id="a" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="context-stroke"/></marker></defs></svg>"""


NEW = ' <span class="new">NEW</span>'  # bundle.json の章に "new": true を書くと付く。古くなったら消す


STAR = {"shapes", "borrow", "box", "testing", "statechart", "args"}  # おすすめの章の id。形は Rattle ノートと同じで、色はレモンイエロー
STAR_CSS = ".rec{display:inline-block;margin-left:.45rem;padding:.1rem .5rem;border-radius:999px;background:#fff44f;color:#3d3500;font-size:.68rem;font-weight:700;font-style:normal;line-height:1.5;white-space:nowrap;vertical-align:.12em}"


def star(pid, lang):
    return f'<em class="rec">{"Recommended" if lang == "en" else "おすすめ"}</em>' if pid in STAR else ""


def parts(pages):
    """部の名前 → (番号か記号, 短い名前, 色相)。目次とサイドバーで同じものを使う。"""
    out = {}
    for g in dict.fromkeys(p["group"] for p in pages):
        num, _, rest = g.partition("　")
        n, label = ("".join(filter(str.isdigit, num)), rest) if rest else ({"早見表": "≡", "Quick reference": "≡", "まとめ": "✓", "Summary": "✓"}.get(g, "⇄"), g)
        out[g] = (n, label, HUES[len(out) % len(HUES)])
    return out


def views(lang):
    """「いいね」と、各ページの訪問数の合計。題のすぐ下に出す。views.json は tools/views.py が作る。"""
    v = json.loads((pathlib.Path(__file__).resolve().parent / "views.json").read_text(encoding="utf-8"))
    like, n = f'{v["likes"]:,}', f'{v["total"]:,}'
    if lang == "en":
        a, b = f'👍 <b>Likes: {like}</b>　<b>Sum of visits to each page: {n}</b>', f'Retrieved on {v["when"]}. A person who visits several pages is counted on each page, so it is not the number of readers.'
    else:
        a, b = f'👍 <b>いいね {like}</b>　<b>各ページの訪問数の合計 {n}</b>', f'{v["when"]} に取得。1人が複数のページを開くと、ページごとに数えます。読んだ人の数ではありません。'
    return f'<p style="margin:0 0 1.1rem;font-size:.9rem;line-height:1.7">{a}<br><small>{b}</small></p>'


def home(title, sub, pages, note, lang="ja"):
    e = html.escape
    intro, lead, routes = (en.INTRO, en.LEAD, en.ROUTES) if lang == "en" else (INTRO, LEAD, ROUTES)
    href = {p["id"]: pathlib.Path(p["file"]).name for p in pages}
    name = {p["id"]: p["label"] for p in pages}
    out = [CSS, f"<style>{STAR_CSS}</style>", share(title, "", lang, mini=True), f'<div class="top"><h1>{DROP}{e(title)}</h1><p>{e(sub)}</p></div>', views(lang), intro, note, '<div class="go">']
    for who, ids in routes:
        steps = "".join(f'<li><a href="{href[i]}">{e(name[i])}</a></li>' for i in ids)
        out.append(f"<section><h2>{e(who)}</h2><ol>{steps}</ol></section>")
    out.append("</div>")
    for g, (n, label, hue) in parts(pages).items():
        ps = [p for p in pages if p["group"] == g]
        out.append(f'<section class="part" style="--h:{hue}"><header><span class="n">{n}</span><h2>{e(label)}</h2><p>{e(lead.get(label, ""))}</p></header><div class="tiles">')
        for p in ps:
            art = ART.get(p["id"])
            pic = f'<span class="pic"><svg viewBox="0 0 128 64" aria-hidden="true">{art}</svg></span>' if art else f'<span class="pic no">{e(p["label"][0])}</span>'
            out.append(f'<a class="tile" href="{href[p["id"]]}">{pic}<b>{e(p["label"])}{star(p["id"], lang)}{NEW if p.get("new") else ""}</b><small>{e(p["desc"])}</small></a>')
        out.append("</div></section>")
    return "".join(out)
