"""章の中の図（SVG）を作り、日本語版と英語版に差し込む。
原稿の <figure class="fig" data-fig="名前"> の行を、ここの定義で置き換える。直したら python3 tools/figs.py → tools/build.py。
座標は日英で共通。文字は (日本語, English) の組で書く。色はページの CSS 変数を使う。"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = 340
LANG = 0
KIND = {"": ("panel", "line"), "ok": ("ok-b", "ok"), "ng": ("ng-b", "ng"), "run": ("run-b", "run"), "none": (None, "sub")}


def tr(s):
    return s if isinstance(s, str) else s[LANG]


def text(x, y, s, size=12.5, color="ink", anchor="middle", mono=False, bold=False):
    st = f"fill:var(--{color});font-size:{size}px;text-anchor:{anchor}" + (";font-family:ui-monospace,Menlo,monospace" if mono else "") + (";font-weight:700" if bold else "")
    return f'<text x="{x}" y="{y}" style="{st}">{html.escape(tr(s), quote=False)}</text>'


def box(x, y, w, h, lines, kind="", mono=False, size=12.5, dash=False):
    """lines は、文字か、(文字, mono) の並び。箱の中央に置く。"""
    fill, line = KIND[kind]
    rows = lines if isinstance(lines, list) else [lines]
    gap = size + 4.5
    y0 = y + h / 2 - gap * (len(rows) - 1) / 2 + size * .36
    st = f"fill:{'var(--' + fill + ')' if fill else 'none'};stroke:var(--{line})" + (";stroke-dasharray:4 3" if dash else "")
    body = "".join(text(x + w / 2, round(y0 + i * gap, 1), r, size, mono=mono if isinstance(mono, bool) else i in mono) for i, r in enumerate(rows))
    return f'<g class="b"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" style="{st}"/>{body}</g>'


def arrow(points, color="sub", dash=False):
    (x1, y1), (x2, y2) = points[-2:]
    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    head = f"M{x2} {y2}L{x2 - 7 * dx - 4 * dy} {y2 - 7 * dy - 4 * dx}L{x2 - 7 * dx + 4 * dy} {y2 - 7 * dy + 4 * dx}Z"
    d = "M" + "L".join(f"{x} {y}" for x, y in points)
    return f'<path d="{d}" style="fill:none;stroke:var(--{color});stroke-width:1.6{";stroke-dasharray:4 3" if dash else ""}"/><path d="{head}" style="fill:var(--{color})"/>'


def fig(h, label, *parts):
    return h, label, "".join(parts)


def pass_ways():
    rows = [(("借りる", "borrow"), "read(s)", ("見るだけ", "only looks"), "ok", ("使える", "usable"), False),
            (("書き換える", "mutate"), "edit(mut s)", ("中身を変える", "changes it"), "run", ("使える（変わる）", "usable (changed)"), False),
            (("あげる", "give"), "take(move s)", ("持ち主になる", "owns it now"), "ng", ("もう使えない", "no longer usable"), True)]
    out = [text(60, 14, ("呼ぶ側", "caller"), 12, "sub"), text(280, 14, ("関数", "function"), 12, "sub")]
    for i, (name, code, does, kind, after, gone) in enumerate(rows):
        y = 24 + i * 58
        out += [box(4, y, 112, 44, ["s", after], "none" if gone else "", mono={0}, size=12, dash=gone),
                arrow([(120, y + 26), (220, y + 26)], KIND[kind][1]), text(170, y + 16, name, 12, bold=True), text(170, y + 42, code, 11, "sub", mono=True),
                box(224, y, 112, 44, does, kind, size=12)]
    out.append(text(170, 208, ("数などの Copy の型は、あげても複製が渡るので使える", "Copy types (such as numbers) stay usable: a copy is passed"), 11, "sub"))
    return fig(214, ("値の渡し方3つ。借りると書き換えるは呼ぶ側に残り、あげると、Copy の型を除いて呼ぶ側では使えなくなる", "Three ways to pass a value: after a borrow or mut the caller keeps it; after a move the caller can no longer use it, except for Copy types"), *out)


def borrow_time():
    def panel(x, title, kind, lines, n, mark):
        out = [text(x + 80, 14, title, 12.5, KIND[kind][1], bold=True)]
        out.append(f'<rect x="{x}" y="24" width="10" height="{n * 34 - 6}" rx="5" style="fill:var(--{KIND[kind][1]})"/>')
        for i, c in enumerate(lines):
            out.append(box(x + 18, 24 + i * 34, 140, 28, c, kind if i == mark else "", mono=True, size=11.5))
        return "".join(out)
    return fig(150, ("w が借りている間に push するとエラー。最後に使った後なら push できる", "Pushing while w is borrowing is an error; pushing after the last use of w is fine"),
               panel(0, ("エラー", "Error"), "ng", ["let w = v[0]", 'v.push("c")', 'assert w == "a"'], 3, 1),
               panel(180, ("通る", "OK"), "ok", ["let w = v[0]", 'assert w == "a"', 'v.push("c")'], 2, 2),
               text(170, 144, ("太い縦線が、w が v を借りている間", "The thick bar shows how long w borrows v"), 12, "sub"))


def shared_mut():
    out = [text(152, 14, ("ほかに借用なし", "no other borrow"), 12, "sub"), text(272, 14, ("読む借用が残っている", "active read borrow"), 12, "sub")]
    rows = [(("読む", "read"), "OK", "ok", "OK", "ok"), (("書き換える", "change"), "OK", "ok", ("エラー", "error"), "ng")]
    for i, (head, one, k1, many, k2) in enumerate(rows):
        y = 24 + i * 58
        out += [text(4, y + 29, head, 12.5, anchor="start", bold=True), box(98, y, 108, 48, one, k1, size=12), box(212, y, 124, 48, many, k2, size=12)]
    return fig(134, ("読む借用は、いくつあってもよい。書き換えるには、ほかの借用がないことが必要", "Multiple read borrows are allowed; writing requires that there is no other borrow"), *out)


def defer_nest():
    return fig(206, ("接続1の中に接続2が入り、2、1の順に閉じる", "Connection 2 sits inside connection 1, and they close in the order 2, 1"),
               '<rect x="30" y="4" width="280" height="198" rx="10" style="fill:var(--panel);stroke:var(--line)"/>',
               text(170, 26, "a = open(1)", 12.5, mono=True),
               '<rect x="66" y="40" width="208" height="126" rx="10" style="fill:var(--ok-b);stroke:var(--ok)"/>',
               text(170, 62, "b = open(2)", 12.5, mono=True), box(100, 76, 140, 34, ("2つとも使える", "both are usable")),
               text(170, 134, "close(b)", 12.5, mono=True), text(170, 153, ("① 先に閉じる", "1. closes first"), 12, "sub"),
               text(170, 191, ("close(a)　② 後で閉じる", "close(a)   2. closes last"), 12.5))


def fail_up():
    return fig(214, ("parse_u64 の失敗が ? で parse_age の上へ伝わり、呼んだ側の ?? 0 で 0 に変わる", "The failure of parse_u64 passes up through ? in parse_age and becomes 0 at ?? 0 in the caller"),
               box(20, 4, 300, 46, ['parse_age("abc") ?? 0', ("受け止めて、0 にする", "handles it and uses 0")], "ok", mono={0}),
               arrow([(170, 80), (170, 54)], "ng"), text(182, 71, "std.Malformed", 11.5, "ng", "start", True),
               box(20, 84, 300, 46, ["std.num.parse_u64(s)?", ("? は、失敗をそのまま上へ渡す", "? passes the failure up as it is")], mono={0}),
               arrow([(170, 160), (170, 134)], "ng"), text(182, 151, "std.Malformed", 11.5, "ng", "start", True),
               box(20, 164, 300, 46, ['parse_u64("abc")', ("数字ではないので、失敗する", "fails: it is not a number")], "ng", mono={0}))


def containers():
    out = [text(4, 34, "Vec", 13, anchor="start", mono=True, bold=True)]
    for i, s in enumerate([("茶", "tea"), ("米", "rice"), ("塩", "salt")]):
        out += [box(62 + i * 60, 14, 56, 30, s), text(90 + i * 60, 58, f"[{i}]", 11, "sub", mono=True)]
    out += [text(336, 34, ("番号で", "by index"), 12, "sub", "end"), text(4, 104, "Map", 13, anchor="start", mono=True, bold=True)]
    for i, (k, v) in enumerate([(("茶", "tea"), "12"), (("米", "rice"), "3")]):
        y = 76 + i * 34
        out += [box(62, y, 62, 28, k, "run"), arrow([(128, y + 14), (170, y + 14)]), box(174, y, 62, 28, v)]
    out += [text(336, 104, ("名前で", "by key"), 12, "sub", "end"), text(4, 176, "Set", 13, anchor="start", mono=True, bold=True),
            '<rect x="62" y="150" width="176" height="44" rx="22" style="fill:none;stroke:var(--line);stroke-dasharray:4 3"/>',
            box(76, 158, 68, 28, ("東京", "Tokyo")), box(156, 158, 68, 28, ("大阪", "Osaka")), text(336, 176, ("あるか", "is it there?"), 12, "sub", "end")]
    return fig(200, ("Vec は番号で、Map は名前で取り出し、Set はあるかどうかを調べる", "Vec is read by index, Map by key, and Set tells you whether something is there"), *out)


def closure():
    out = []
    for i, (n, ok) in enumerate([("120", 0), ("80", 1), ("300", 0), ("50", 1)]):
        y = 6 + i * 34
        out += [box(4, y, 54, 28, n, "ok" if ok else "", mono=True), arrow([(62, y + 14), (98, y + 14)])]
        out += [arrow([(238, y + 14), (274, y + 14)], "ok"), box(278, y, 58, 28, n, "ok", mono=True)] if ok else [text(256, y + 19, "×", 15, "ng")]
    return fig(196, ("120、80、300、50 のうち、100以下の80と50だけが残る。limit は外の変数", "Of 120, 80, 300, and 50, only 80 and 50 pass the limit of 100, which is a variable outside"),
               *out, box(102, 6, 132, 130, ["p => p <= limit"], "run", mono=True, size=11.5),
               box(102, 162, 132, 28, "limit = 100", mono=True, dash=True), arrow([(168, 160), (168, 140)]), text(244, 180, ("外の変数", "outside variable"), 11.5, "sub", "start"))


def contract():
    return fig(272, ("呼ぶ側から requires を通って関数に入り、ensures を通って答えが返る", "The call passes requires on the way in, and the result passes ensures on the way out"),
               box(4, 4, 176, 34, "mid(2, 10)", mono=True), arrow([(92, 42), (92, 58)]),
               box(4, 62, 176, 46, ["requires", ("lo は hi 以下か", "is lo at most hi?")], "run", mono={0}, size=12), arrow([(92, 112), (92, 128)], "ok"),
               box(4, 132, 176, 34, "lo + (hi - lo) / 2", mono=True, size=12), arrow([(92, 170), (92, 186)]),
               box(4, 190, 176, 46, ["ensures", ("答えは lo と hi の間か", "is the result between?")], "run", mono={0}, size=12), arrow([(92, 240), (92, 254)], "ok"),
               text(92, 268, "6", 13, mono=True, bold=True),
               arrow([(184, 85), (212, 85)], "ng"), box(216, 62, 120, 46, ["blame: caller", ("呼ぶ側を直す", "fix the caller")], "ng", mono={0}, size=12),
               arrow([(184, 213), (212, 213)], "ng"), box(216, 190, 120, 46, ["blame: callee", ("関数を直す", "fix the function")], "ng", mono={0}, size=12))


def property_loop():
    return fig(234, ("入力を選び、関数を動かし、性質を調べる。成り立てば200回まで繰り返し、破れたら入力を小さくして見せる", "Pick an input, run the function, check the property; repeat up to 200 times, or shrink the input and report it"),
               box(20, 4, 190, 38, ("入力を自動で選ぶ", "pick an input")), arrow([(115, 46), (115, 62)]),
               box(20, 66, 190, 38, "split(total, people)", mono=True, size=12), arrow([(115, 108), (115, 124)]),
               box(20, 128, 190, 38, ("足すと、元の金額に戻る？", "does it add up to the total?"), "run", size=12),
               arrow([(214, 147), (270, 147), (270, 23), (214, 23)], "ok"), text(276, 80, ("はい", "yes"), 12, "ok", "start", bold=True), text(276, 97, ("200回まで", "up to 200"), 12, "sub", "start"),
               arrow([(115, 170), (115, 190)], "ng"), text(125, 185, ("いいえ", "no"), 12, "ng", "start", bold=True),
               box(20, 194, 300, 36, ("同じ失敗が起こる、小さな入力にして見せる", "shrink to a small input that still fails"), "ng", size=12))


def utf8():
    out = []
    for i, (c, bs) in enumerate([("日", "E6 97 A5"), ("本", "E6 9C AC"), ("語", "E8 AA 9E")]):
        out.append(box(8 + i * 108, 20, 108, 34, c, "ok" if i == 0 else "", size=16))
        for j, b in enumerate(bs.split()):
            out += [box(8 + i * 108 + j * 36, 58, 36, 28, b, "ok" if i == 0 else "", mono=True, size=11), text(26 + i * 108 + j * 36, 100, str(i * 3 + j), 11, "sub", mono=True)]
    return fig(172, ("日本語の3文字は9バイト。0..3 は「日」、0..1 は「日」の途中を切る", "The three characters take 9 bytes; 0..3 is the first character, and 0..1 cuts it in the middle"),
               text(8, 13, ("文字は3つ、バイトは9つ", "3 characters, 9 bytes"), 12, "sub", "start"), *out,
               '<path d="M8 110V116H116V110" style="fill:none;stroke:var(--ok);stroke-width:1.6"/>', text(8, 133, ("s[0..3]　「日」になる", "s[0..3]   gives 日"), 12.5, "ok", "start"),
               '<path d="M44 54V90" style="stroke:var(--ng);stroke-width:2.5"/>', text(8, 158, ("s[0..1]　赤い線で切るので、停止する", "s[0..1]   cuts at the red line, so it stops"), 12.5, "ng", "start"))


def grapheme():
    out, x = [], 62
    for c, n, w in [("👨", 4, 62), ("ZWJ", 3, 42), ("👩", 4, 62), ("ZWJ", 3, 42), ("👧", 4, 62)]:
        out += [box(x, 58, w, 38, c, "" if n == 4 else "none", size=18 if n == 4 else 11), text(x + w / 2, 124, str(n), 12.5, mono=True)]
        x += w
    return fig(158, ("家族の絵文字は、見た目は1つ、chars では5つ、バイトでは18", "The family emoji looks like one character, is 5 with chars, and takes 18 bytes"),
               text(4, 32, ("見た目", "seen"), 12, "sub", "start"), box(62, 6, 270, 42, "👨‍👩‍👧", "ok", size=22),
               text(4, 81, "chars()", 11, "sub", "start", True), *out, text(4, 124, "len()", 11, "sub", "start", True),
               text(197, 150, ("1つに見える（対応した環境）。18バイト", "one to the eye, if supported; 18 bytes"), 12, "sub"))


def trait():
    return fig(212, ("Square と Rect がそれぞれ Area の約束を守り、cost は Area だけを見る", "Square and Rect each keep the promise of Area, and cost only looks at Area"),
               box(4, 4, 160, 48, ["Square", "side * side"], mono=True, size=12), box(176, 4, 160, 48, ["Rect", "w * h"], mono=True, size=12),
               arrow([(84, 56), (84, 82)]), arrow([(256, 56), (256, 82)]), text(170, 73, ("約束を守る（impl）", "keeps it (impl)"), 12, "sub"),
               box(4, 86, 332, 46, ["trait Area", ("約束：面積を答えられる", "the promise: it can tell its area")], "run", mono={0}),
               arrow([(170, 136), (170, 158)], "ok"), text(180, 152, ("約束だけを見る", "only looks at the promise"), 12, "sub", "start"),
               box(4, 162, 332, 46, ["cost(x) = x.area() * 100", ("値段の計算は1つで済む", "one function for every shape")], "ok", mono={0}))


def json_trip():
    return fig(150, ("ファイルを文字列、値の順に変え、値を直してから、文字列、ファイルの順に戻す", "File to text to values, change the values, then back to text and to the file"),
               box(2, 34, 70, 56, [("ファイル", "file"), "a.json"], size=11.5), box(135, 34, 70, 56, ("文字列", "text")), box(268, 34, 70, 56, ["Vec<Item>"], "ok", mono=True, size=11),
               arrow([(75, 48), (131, 48)]), arrow([(208, 48), (264, 48)]), text(104, 24, "read_text", 11, mono=True), text(236, 24, "decode", 11, mono=True),
               arrow([(132, 78), (76, 78)]), arrow([(265, 78), (209, 78)]), text(104, 106, "write_text", 11, mono=True), text(236, 106, "encode", 11, mono=True),
               arrow([(303, 116), (303, 94)], "ok"), text(336, 134, ("ここで price を10増やす", "add 10 to price here"), 12, "ok", "end"))


def caps():
    return fig(214, ("greet v0.1.0 は通る。v0.2.0 はファイルを読むので、caps に Fs を書くまで断られる", "greet v0.1.0 passes; v0.2.0 reads a file, so it is refused until caps lists Fs"),
               box(4, 24, 116, 46, ["v0.1.0", ("文字列を返すだけ", "returns a string")], mono={0}, size=12), arrow([(124, 47), (232, 47)], "ok"), box(236, 24, 100, 46, ("通る", "passes"), "ok"),
               box(4, 92, 116, 46, ["v0.2.0", ("ファイルを読む", "reads a file")], mono={0}, size=12), arrow([(124, 115), (232, 115)], "ng"), box(236, 92, 100, 46, ("エラー", "error"), "ng"),
               box(4, 160, 116, 46, ["v0.2.0", ("ファイルを読む", "reads a file")], mono={0}, size=12), arrow([(124, 183), (232, 183)], "ok"), box(236, 160, 100, 46, ("通る", "passes"), "ok"),
               text(178, 14, "blood check", 11.5, "sub", mono=True), text(178, 38, ("許可なし", "no caps"), 12, "sub"), text(178, 106, ("許可なし", "no caps"), 12, "sub"), text(178, 174, "caps: [.Fs]", 11.5, mono=True))


def when():
    cols = [(("動かす前", "Before running"), "ok", [("型、match", "types, match"), ("所有権、linear", "ownership, linear"), "needs、fails" if LANG == 0 else "needs, fails", "const"]),
            (("テスト時", "In tests"), "run", ["verify.property", ("モデル検査", "model checking"), "conform"]),
            (("動かしたとき", "While running"), "ng", ["requires", "ensures", "assert", "where"])]
    out = []
    for i, (head, kind, items) in enumerate(cols):
        x = 2 + i * 114
        out.append(text(x + 54, 40, head, 12.5, KIND[kind][1], bold=True))
        out += [box(x, 50 + j * 34, 108, 28, s, kind, size=11.5) for j, s in enumerate(items)]
    return fig(210, ("間違いが見つかる時期。型や所有権は動かす前、性質テストやモデル検査はテスト時、requires や assert は動かしたとき", "When mistakes are found: types and ownership before running, property tests and models in tests, requires and assert while running"),
               arrow([(70, 14), (270, 14)]), text(4, 18, ("早い", "early"), 12, "sub", "start"), text(336, 18, ("遅い", "late"), 12, "sub", "end"), *out,
               text(170, 204, ("主な時期。where と requires は、動かす前に分かることもある", "Usual time; where and requires may be caught earlier."), 11, "sub"))


def derive():
    return fig(224, ("コンパイル時に、Point の定義から to_json のコードが作られ、動かしたときに JSON を書き出す", "At compile time the code of to_json is made from the definition of Point; at run time it writes JSON"),
               '<rect x="2" y="2" width="336" height="150" rx="10" style="fill:none;stroke:var(--line);stroke-dasharray:4 3"/>', text(12, 20, ("コンパイル時", "compile time"), 12, "sub", "start"),
               box(14, 30, 312, 34, "struct Point { x: u64, y: u64 }", mono=True, size=12), arrow([(170, 68), (170, 92)], "ok"), text(182, 85, "@derive(std.Json)", 11.5, "ok", "start", True),
               box(14, 96, 312, 46, ["to_json", ("x を書く、y を書く（自動で作られる）", "write x, write y (generated)")], "ok", mono={0}),
               arrow([(170, 156), (170, 180)]), text(182, 173, ("動かしたとき", "run time"), 12, "sub", "start"),
               box(14, 184, 312, 34, '{"x":1,"y":2}', mono=True))


def deriver():
    return fig(270, ("Item の定義が Schema として derive_describe に渡り、返した DerivePlan から describe のコードが作られる。すべてコンパイル時", "The definition of Item goes to derive_describe as a Schema, and the DerivePlan it returns becomes the code of describe, all at compile time"),
               '<rect x="2" y="2" width="336" height="266" rx="10" style="fill:none;stroke:var(--line);stroke-dasharray:4 3"/>', text(12, 20, ("コンパイル時", "compile time"), 12, "sub", "start"),
               box(14, 30, 312, 46, ["struct Item", ("フィールドは name と price", "with the fields name and price")], mono={0}), arrow([(170, 80), (170, 108)]), text(182, 98, ("Schema（型の情報）", "Schema (about the type)"), 12, "sub", "start"),
               box(14, 112, 312, 46, ["derive_describe", ("自分で書く、コードを作る関数", "the function you write")], "run", mono={0}), arrow([(170, 162), (170, 190)]), text(182, 180, ("DerivePlan（作る計画）", "DerivePlan (the plan)"), 12, "sub", "start"),
               box(14, 194, 312, 46, ["impl Describe for Item", ("作られたコード", "the generated code")], "ok", mono={0}), text(170, 258, ("検査は、手で書いたコードと同じ", "checked like handwritten code"), 12, "sub"))


def visibility():
    rows = [(("別のパッケージ", "Another package"), ("pub のもの、何も付けないもの", "pub items, unmarked items")),
            (("同じパッケージの別の名前空間", "Another namespace, same package"), ("＋ priv のフィールドを読む", "+ read priv fields")),
            (("同じ名前空間の別ファイル", "Another file, same namespace"), ("＋ priv の関数と型、フィールドの書き換え", "+ priv functions, types; change fields")),
            (("同じファイル", "Same file"), ("＋ priv のメソッド", "+ priv methods"))]
    out = []
    for i, (where, what) in enumerate(rows):
        x, y = 4 + i * 10, 4 + i * 50
        out += [f'<rect x="{x}" y="{y}" width="{340 - 2 * x}" height="{222 - i * 60}" rx="8" style="fill:var(--{"ok-b" if i == 3 else "panel"});stroke:var(--{"ok" if i == 3 else "line"})"/>',
                text(x + 10, y + 18, where, 12, "sub", "start"), text(x + 10, y + 36, what, 12.5, "ink", "start")]
    return fig(230, ("外側から、別のパッケージ、同じパッケージ、同じ名前空間、同じファイルの順に、使えるものが増える", "From the outside in: another package, the same package, the same namespace, the same file. More can be used at each step"), *out)


def tui_loop():
    return fig(206, ("draw が State を画面にし、「増やす」で Enter を押すと Msg が送られ、update が State を変える", "draw turns State into the screen, pressing Enter on Add sends a Msg, and update changes State"),
               box(4, 6, 126, 46, ["State", "count: 5"], "ok", mono=True), arrow([(134, 29), (206, 29)]), text(170, 20, "draw", 12, mono=True),
               box(210, 6, 126, 46, [("画面", "screen"), ("5 回", "Count: 5")]), arrow([(273, 56), (273, 144)]), text(265, 96, ("「増やす」で Enter", "Enter on Add"), 12, "sub", "end"),
               box(210, 148, 126, 46, ["Msg", ".Add"], "run", mono=True), arrow([(206, 171), (134, 171)]), text(170, 162, "update", 12, mono=True),
               box(4, 148, 126, 46, ["count += 1", ".Redraw"], mono=True), arrow([(67, 144), (67, 56)], "ok"), text(75, 118, ("もう一度描く", "draw again"), 12, "sub", "start"))


def tui_grant():
    return fig(196, ("cui が tui を使い、tui が terminal を使う。deps は tui への許可、grants は terminal への許可", "cui uses tui, and tui uses terminal; deps allows tui, and grants allows terminal"),
               box(4, 4, 110, 40, "cui", mono=True), text(124, 28, ("自分のアプリ。ffi: Ffi {}", "your app, with ffi: Ffi {}"), 12, "sub", "start"),
               arrow([(59, 48), (59, 74)]), text(70, 66, ("deps で許可", "allowed in deps"), 12, "ok", "start", bold=True),
               box(4, 78, 110, 40, "tui", "ok", mono=True), text(124, 102, ("画面を描く", "draws the screen"), 12, "sub", "start"),
               arrow([(59, 122), (59, 148)]), text(70, 140, ("grants で許可", "allowed in grants"), 12, "ok", "start", bold=True),
               box(4, 152, 110, 40, "terminal", "ok", mono=True), text(124, 176, ("ターミナルを操作する", "controls the terminal"), 12, "sub", "start"))


def ui_uses():
    out = [box(80, 4, 180, 46, [("画面のコード", "screen code"), "draw, on"], "run", mono={1})]
    for i, (a, b) in enumerate([(("窓", "window"), ("macOS など", "macOS etc.")), (("ブラウザ", "browser"), "wasm + JS"), (("テスト", "test"), ("窓を開かない", "no window"))]):
        x = 2 + i * 114
        out += [arrow([(170, 54), (170, 70), (x + 54, 70), (x + 54, 90)] if i != 1 else [(170, 54), (170, 90)]), box(x, 94, 108, 46, [a, b], "ok", size=12)]
    return fig(146, ("同じ画面のコードを、窓、ブラウザ、窓を開かないテストで使う", "The same screen code runs in a window, in the browser, and in tests without a window"), *out)


def effect_slots():
    rows = [("-> str", "Success", ("結果", "result")), ("fails { E }", "Error", ("失敗", "failure")), ("needs { Fs }", "Requirements", ("要るもの", "needs"))]
    out = [text(62, 14, "Blood", 12.5, bold=True), text(278, 14, "Effect<…>", 12.5, mono=True, bold=True)]
    for i, (a, b, mid) in enumerate(rows):
        y, kind = 24 + i * 46, "ok" if i == 2 else ""
        out += [box(4, y, 116, 36, a, kind, mono=True, size=12), box(220, y, 116, 36, b, kind, mono=True, size=12),
                f'<path d="M124 {y + 25}L216 {y + 25}" style="fill:none;stroke:var(--sub);stroke-width:1.6"/>', text(170, y + 17, mid, 12, bold=i == 2)]
    return fig(158, ("Blood の戻り値、fails、needs が、Effect 型の Success、Error、Requirements にそれぞれ対応する", "Blood's return type, fails and needs line up with Success, Error and Requirements in the Effect type"), *out)


FIGS = {f.__name__.replace("_", "-"): f for f in (pass_ways, borrow_time, shared_mut, defer_nest, fail_up, containers, closure, contract, property_loop, utf8, grapheme, trait, json_trip, caps, when, derive, deriver, visibility, tui_loop, tui_grant, ui_uses, effect_slots)}


def line(name):
    h, label, body = FIGS[name]()
    return (f'<figure class="fig" data-fig="{name}" style="margin:1.2rem 0"><svg viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(tr(label))}" '
            f'style="display:block;width:100%;max-width:430px;height:auto;margin:0 auto">{body}</svg></figure>')


if __name__ == "__main__":
    for LANG, d in enumerate((ROOT, ROOT / "en")):
        used = []
        for p in sorted(d.glob("blood-*.html")):
            if p.name.startswith("blood-all"):
                continue
            old = p.read_text()
            new = re.sub(r'^<figure class="fig" data-fig="([\w-]+)".*$', lambda m: used.append(m[1]) or line(m[1]), old, flags=re.M)
            if new != old:
                p.write_text(new)
        assert sorted(used) == sorted(FIGS), (d, set(FIGS) ^ set(used))
        print(d.name, len(used), "figures")
