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


def releases():
    out = ['<path d="M8 74H332" style="fill:none;stroke:var(--sub);stroke-width:1.6"/>']
    vers = ((23, 12, 25), (24, 12, 26), (25, 12, 27), (26, 12, 28), (27, 12, 30), (28, 12, 30), (29, 12, 31), (30, 1, 1))
    for i, (ver, mo, day) in enumerate(vers):   # 版の順に等間隔。日付の間隔ではない
        x, up = 30 + i * 40, i % 2 == 0
        out += [box(x - 27, 26 if up else 96, 54, 28, f"0.0.{ver}", "ok" if ver in (23, 28, 30) else "", mono=True, size=11.5), f'<path d="M{x} {54 if up else 96}V74" style="fill:none;stroke:var(--sub);stroke-width:1.6"/>',
                f'<circle cx="{x}" cy="74" r="4" style="fill:var(--sub)"/>', text(x, 16 if up else 140, (f"{mo}/{day}", f"{'Dec' if mo == 12 else 'Jan'} {day}"), 12, "sub")]
    out.append(text(170, 162, ("緑の3つを、並べて試した", "The three in green are compared here"), 12, "sub"))
    return fig(170, ("12月25日の 0.0.23 の後、1月1日の 0.0.30 までに7つの版が出た", "Seven releases followed 0.0.23 on December 25, ending with 0.0.30 on January 1"), *out)


def sealed():
    out = [text(84, 14, ("外のコード", "code outside"), 12, "sub"), text(278, 14, ("gate の中", "inside gate"), 12, "sub"), box(218, 24, 118, 170, "", "", dash=True),
           box(228, 34, 98, 40, "issue()", "ok", mono=True), box(228, 108, 98, 76, ["Ticket", "@sealed"], "run", mono=True), arrow([(277, 76), (277, 104)], "ok"), text(284, 95, ("作る", "builds"), 11.5, "sub", "start")]
    for y, code, ok in ((34, "gate.issue(7)", 1), (92, "t.id", 1), (150, "gate.Ticket { id: 7 }", 0)):
        out += [box(2, y, 164, 36, code, "ok" if ok else "ng", mono=True, size=11.5), arrow([(170, y + 18), (224 if ok else 212, y + 18)], "ok" if ok else "ng", dash=not ok)]
        if not ok:
            out.append(text(84, y + 52, ("直接は作れない", "can't build it directly"), 11.5, "sub"))
    return fig(208, ("外のコードは、入口の関数 issue を呼ぶことと、公開フィールドを使うことはできるが、Ticket を直接作ることはできない", "Code outside can call the issue function and use public fields, but can't build a Ticket directly"), *out)


def unsafe_reach():
    out = []
    for i, (name, rows) in enumerate((("Rust", (("main", ""), ("show", ""), ("first", "unsafe { … }"))), ("Blood", (("main", "provide { Unsafe }"), ("show", "needs { Unsafe }"), ("first", "needs { Unsafe }"))))):
        x = 2 + i * 174
        out.append(text(x + 80, 14, name, 12.5, "ink", bold=True))
        for j, (f, mark) in enumerate(rows):
            y = 26 + j * 68
            out.append(box(x, y, 160, 46, [f, mark] if mark else f, "run" if mark else "", mono=True, size=11.5))
            if j < 2:
                out.append(arrow([(x + 80, y + 50), (x + 80, y + 64)]))
    out += [text(82, 228, ("安全な関数で包んだ場合", "wrapped in a safe function"), 11.5, "sub"), text(256, 228, ("main まで表に出る", "it shows all the way to main"), 11.5, "sub")]
    return fig(236, ("main が show を呼び、show が first を呼ぶ。Rust では first の中だけに unsafe があり、呼ぶ側には出ない。Blood では first と show に needs、main に provide が要る", "main calls show and show calls first. In Rust, unsafe appears only inside first and callers don't show it. In Blood, first and show need needs, and main needs provide"), *out)


def fork_tree():
    out = [box(110, 22, 120, 32, "36", "", size=13)]
    for i, (s, ps) in enumerate((("10", ("1+2", "3+4")), ("26", ("5+6", "7+8")))):
        x = 42 + i * 170
        out += [arrow([(140 + i * 60, 58), (140 + i * 60, 68), (x + 43, 68), (x + 43, 80)]), box(x, 84, 86, 32, s, "" if i else "ok", size=13)]
        for j, p in enumerate(ps):
            px = 6 + (i * 2 + j) * 84
            out += [arrow([(x + 25 + j * 36, 120), (x + 25 + j * 36, 130), (px + 38, 130), (px + 38, 142)]), box(px, 146, 76, 32, p, "" if j else "ok", size=13)]
    out += [text(170, 14, ("1 から 8 までの合計", "the sum of 1 to 8"), 12, "sub"), text(170, 198, ("緑は fork で別のタスクへ。白は自分で続ける", "green: forked to another task; white: done in place"), 12, "sub")]
    return fig(206, ("1から8までの数の並びを、半分ずつ2回に分けて足す。前半は別のタスクに渡し、後半は自分で続ける", "The numbers 1 to 8 are split in half twice and added up; the first half goes to another task and the second half continues in place"), *out)


def box_kinds():
    out = [text(60, 14, ("手元", "You hold"), 12, "sub"), text(250, 14, ("ヒープ", "Heap"), 12, "sub")]
    for y, name, size, n, note in ((24, "Box", 8, 1, ("単要素", "single element")), (94, "Vec", 24, 3, ("何個でも", "any number"))):
        out += [box(4, y, 112, 40, [name, (f"{size}バイト", f"{size} bytes")], "run", mono={0}, size=12), arrow([(120, y + 20), (166, y + 20)])]
        out += [box(170 + i * 54, y + 4, 50, 32, ("値", "value"), "ok") for i in range(n)]
        out.append(text(170, y + 54, note, 12, "sub", "start"))
    out += [box(4, 164, 112, 34, "Shared", "run", mono=True, size=12), box(4, 208, 112, 34, "Shared", "run", mono=True, size=12), arrow([(120, 181), (166, 181)]), arrow([(120, 225), (166, 225)]),
            box(170, 170, 104, 66, ("値", "value"), "ok"), text(170, 254, ("持ち主が何人もいる", "several owners"), 12, "sub", "start")]
    return fig(262, ("Box は 8 バイトで値を1つ、Vec は 24 バイトで値をいくつでも指す。Shared は何人もで1つの値を持つ", "A Box is 8 bytes and points to one value; a Vec is 24 bytes and points to any number; several Shared handles own one value"), *out)


def box_inner():
    out = []
    for y, name, left, kind in ((8, "into_inner", ("箱は無くなる", "the box is gone"), None), (112, "take", ("空の箱が残る", "an empty box stays"), "none")):
        out += [box(4, y, 104, 70, ""), text(56, y + 18, "Box", 12, mono=True, bold=True), box(16, y + 26, 80, 34, ("中身", "value"), "ok"),
                arrow([(114, y + 35), (200, y + 35)]), text(156, y + 26, name, 12, mono=True), box(206, y + 2, 84, 30, ("中身", "value"), "ok")]
        if kind:
            out.append(box(206, y + 40, 84, 30, "Box", kind, mono=True, size=12, dash=True))
        out.append(text(248, y + (86 if kind else 54), left, 12, "ng" if kind else "sub", bold=bool(kind)))
    return fig(206, ("into_inner は箱が無くなって中身だけが残り、take は中身のほかに空の箱が残る", "into_inner leaves only the value and the box is gone; take leaves the value and an empty box"), *out)


def box_handle():
    # 動く図。素の状態は move が終わった所で、動きを減らす設定ではそのまま見せる。線は値の側を軸に skewY で振る（scaleY は途中でつぶれて消える）。
    css = (".bh-p{transform:translateY(74px)}.bh-l{transform:skewY(-35.4deg)}.bh-a{opacity:.45}"
           "@media(prefers-reduced-motion:no-preference){.bh-p,.bh-l,.bh-a,.bh-x{animation:bh-x 6s ease-in-out infinite}.bh-p{animation-name:bh-p}.bh-l{animation-name:bh-l}.bh-a{animation-name:bh-a}}"
           "@keyframes bh-p{0%{transform:none;opacity:0}6%,22%{transform:none;opacity:1}46%,92%{transform:translateY(74px);opacity:1}100%{transform:translateY(74px);opacity:0}}"
           "@keyframes bh-l{0%{transform:skewY(35.4deg);opacity:0}6%,22%{transform:skewY(35.4deg);opacity:1}46%,92%{transform:skewY(-35.4deg);opacity:1}100%{transform:skewY(-35.4deg);opacity:0}}"
           "@keyframes bh-a{0%,22%{opacity:1}46%,92%{opacity:.45}100%{opacity:1}}@keyframes bh-x{0%,40%{opacity:0}50%,92%{opacity:1}100%{opacity:0}}")
    slot = '<rect x="72" y="{}" width="68" height="24" rx="5" style="fill:none;stroke:var(--line);stroke-dasharray:4 3"/>'
    out = [f"<style>{css}</style>", text(77, 18, ("手元", "What you hold"), 12.5, bold=True), text(266, 18, ("ヒープ", "Heap"), 12.5, bold=True),
           '<g class="bh-a">', box(8, 30, 138, 34, ""), text(16, 51, ("持ち主 a", "owner a"), 12, anchor="start"), slot.format(35), "</g>",
           box(8, 104, 138, 34, ""), text(16, 125, ("持ち主 b", "owner b"), 12, anchor="start"), slot.format(109),
           '<g class="bh-x">', text(106, 51, ("使えない", "unusable"), 12, "ng", bold=True), "</g>", text(16, 88, "move", 12, anchor="start", mono=True),
           box(200, 52, 132, 64, ("大きな値", "a large value"), "ok"),
           '<g transform="translate(192 84)"><path class="bh-l" d="M-52 0L0 0" style="fill:none;stroke:var(--run);stroke-width:1.8;vector-effect:non-scaling-stroke"/></g>',
           '<path d="M198 84L190 80L190 88Z" style="fill:var(--run)"/>', '<g class="bh-p">', box(72, 35, 68, 24, ("ポインタ", "pointer"), "run", size=12), "</g>",
           text(170, 166, ("動くのはポインタだけ。値は動かない", "Only the pointer moves; the value stays put"), 12, bold=True)]
    return fig(178, ("箱を a から b へ move すると、ポインタだけが移り、ヒープの大きな値は動かない", "Moving a box from a to b moves only the pointer; the large value on the heap stays put"), *out)


def ui_mem():
    out = []
    for y, name, vals in ((14, ("3秒後", "After 3 s"), (37, 29)), (94, ("それまでの最大", "Peak so far"), (231, 143))):
        out.append(text(6, y + 4, name, 12.5, anchor="start", bold=True))
        for i, (ver, mb) in enumerate(zip(("0.0.23", "0.0.28"), vals)):
            top = y + 14 + i * 28
            w = max(4, round(mb * 0.88))
            out += [text(6, top + 15, ver, 12, anchor="start", mono=True), box(60, top, w, 22, "", "ok" if i else "")]
            out.append(text(60 + w + 6, top + 15, f"{mb} MB", 12, anchor="start"))
    return fig(170, ("pkg/ui のカウンターのメモリ。3秒後は 37 MB から 29 MB、最大は 231 MB から 143 MB に減った", "Memory of the pkg/ui counter: from 37 MB to 29 MB after 3 seconds, and from 231 MB to 143 MB at peak"), *out)


def ui_atlas():
    out = [text(80, 18, "0.0.23", 12.5, bold=True, mono=True), text(256, 18, "0.0.28", 12.5, bold=True, mono=True),
           box(20, 30, 120, 120, ["2048×2048", ("4 MB",) * 2], ""), box(241, 75, 30, 30, "", "ok"),
           text(256, 124, "512×512"), text(256, 142, ("0.25 MB。足りなければ広げる", "0.25 MB, grows if needed"), 11.5),
           text(80, 172, ("GPU 専用。GPU が写す", "GPU-only; GPU copies"), 12), text(256, 172, ("共有。CPU が直接書く", "shared; CPU writes"), 12)]
    return fig(184, ("文字のアトラス。0.0.23 は 2048×2048 で GPU 専用、0.0.28 は 512×512 から始めて CPU と共有する", "The text atlas: 2048×2048 in GPU-only memory in 0.0.23; starting at 512×512 and shared with the CPU in 0.0.28"), *out)


def linear_box():
    out = [box(4, 38, 84, 36, "Conn", "run", mono=True), arrow([(92, 56), (196, 56)]), text(144, 47, "Box.new", 12, mono=True),
           box(200, 6, 136, 82, ""), text(268, 25, "Box<Conn>", 12.5, mono=True, bold=True), box(228, 38, 80, 36, "Conn", "run", mono=True),
           arrow([(268, 92), (268, 126)]), text(258, 114, "into_inner", 12, anchor="end", mono=True), box(228, 130, 80, 36, "Conn", "run", mono=True),
           arrow([(224, 148), (122, 148)]), text(173, 139, "close", 12, mono=True), box(4, 130, 114, 36, ("手放した", "let go"), "ok"),
           text(170, 192, ("箱のまま放っておくと、エラー", "Leaving it in the box is an error"), 12, "ng", bold=True)]
    return fig(202, ("Conn を Box に入れ、into_inner で出し、close で手放す。箱のまま放っておくとエラー", "Conn goes into a Box, comes out with into_inner and is let go with close; leaving it in the box is an error"), *out)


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


def json_schema():
    return fig(246, ("コンパイル時に、Item の定義から、読む関数と書く関数が作られる。動かすと、JSON と値を行き来する", "At compile time a read function and a write function are made from the definition of Item; at run time they convert between JSON and values"),
               '<rect x="2" y="2" width="336" height="154" rx="10" style="fill:none;stroke:var(--line);stroke-dasharray:4 3"/>', text(12, 20, ("コンパイル時", "compile time"), 12, "sub", "start"),
               box(40, 28, 260, 46, [("設計図", "blueprint"), "Item { name: str, price: u64 }"], mono={1}, size=12),
               arrow([(88, 78), (88, 102)], "ok"), arrow([(252, 78), (252, 102)], "ok"), text(170, 94, "@derive(std.Json)", 11.5, "ok", mono=True),
               box(14, 106, 148, 42, [("読む関数", "read function"), ("JSON → 値", "JSON → value")], "ok", size=12), box(178, 106, 148, 42, [("書く関数", "write function"), ("値 → JSON", "value → JSON")], "ok", size=12),
               arrow([(88, 160), (88, 196)]), arrow([(252, 160), (252, 196)]), text(170, 182, ("動かしたとき", "run time"), 12, "sub"),
               box(14, 200, 148, 36, "std.json.decode", mono=True, size=12), box(178, 200, 148, 36, "std.json.encode", mono=True, size=12))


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


def enum_rec():
    node = lambda x, y, s, k: box(x, y, 76, 32, s, k, mono=True, size=12)
    return fig(190, ("1 + (2 + 3) の木。根は Add で、左の枝は Num(1)、右の枝はもう1つの Add。その下に Num(2) と Num(3)", "The tree of 1 + (2 + 3). The root is Add; its left branch is Num(1) and its right branch is another Add, which holds Num(2) and Num(3)"),
               text(170, 16, "1 + (2 + 3)", 14, "ink", bold=True),
               node(112, 28, ".Add", "run"), f'<path d="M138 61L90 89M162 61L210 89M204 123L162 151M228 123L270 151" style="fill:none;stroke:var(--sub);stroke-width:1.5"/>',
               node(46, 90, ".Num(1)", "ok"), node(178, 90, ".Add", "run"),
               node(118, 152, ".Num(2)", "ok"), node(238, 152, ".Num(3)", "ok"))


def derive_two():
    rows = [("Eq", "ok", [("関数を作る", "makes a function"), "fn eq(…)"], ("== と != で比べられる", "== and != work")),
            ("Copy", "", [("関数は作らない", "makes no function"), ("型に印を付ける", "marks the type")], ("関数に渡した後も使える", "still usable after a call"))]
    out = []
    for i, (name, kind, makes, gives) in enumerate(rows):
        x = 4 + i * 172
        out += [box(x, 4, 160, 32, f"@derive({name})", mono=True), arrow([(x + 80, 40), (x + 80, 62)]),
                box(x, 66, 160, 50, makes, kind, mono={1} if i == 0 else False), arrow([(x + 80, 120), (x + 80, 142)]),
                box(x, 146, 160, 32, gives, "run", size=12)]
    return fig(182, ("Eq は比べる関数を作り、== と != が使えるようになる。Copy は関数を作らず型に印を付け、関数に渡した後も使えるようになる", "Eq makes a comparison function, so == and != work. Copy makes no function; it marks the type, so a value stays usable after it is passed to a function"), *out)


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
    out = [box(115, 4, 110, 40, "cui", mono=True), text(170, 62, ("直接使う3つを deps に書く", "list the three it uses directly in deps"), 12, "ok", bold=True), '<path d="M170 70V82" style="fill:none;stroke:var(--sub);stroke-width:1.6"/>']
    for i, (name, does) in enumerate((("tui", ("画面を描く", "draws")), ("terminal", ("端末を操作する", "terminal I/O")), ("ui.tokens", ("色の組を選ぶ", "color themes")))):
        x = 2 + i * 114
        out += [arrow([(170, 82), (x + 54, 82), (x + 54, 100)] if i != 1 else [(170, 82), (170, 100)]), box(x, 104, 108, 46, [name, does], "ok", mono={0}, size=12)]
    return fig(156, ("自分のアプリ cui が、tui、terminal、ui.tokens の3つを直接使う。3つとも deps に書く", "The app cui uses tui, terminal and ui.tokens directly, so all three are listed in deps"), *out)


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


def uncovered_map():
    out = ['<rect x="4" y="4" width="332" height="150" rx="10" style="fill:var(--panel);stroke:var(--line)"/>', text(16, 24, ("Blood にあるもの", "What Blood has"), 12.5, anchor="start", bold=True),
           box(16, 36, 140, 104, [("このノートの章", "chapters here"), ("試して書いた", "tried and written")], "ok", size=12), box(168, 36, 156, 48, ("次に書く候補", "next candidates"), "run", size=12), box(168, 92, 156, 48, ("調べていないこと", "not checked"), dash=True, size=12),
           box(4, 166, 332, 34, ("Blood にまだないもの →「まだないもの」の章", "What Blood lacks → see that chapter"), "ng", size=12)]
    return fig(206, ("Blood にあるもののうち、このノートの章、次に書く候補、調べていないこと。Blood にまだないものは別の章", "Within what Blood has: chapters here, next candidates, and things not checked. What Blood lacks is in another chapter"), *out)


def test_cache():
    out = [text(44, 14, ("変えた", "changed"), 11.5, "run", bold=True)]
    for y, names, kind, res in ((22, ("rate", "tax", ("税のテスト", "tax test")), "run", ("動かす", "run")), (82, ("greet", None, ("挨拶のテスト", "greet test")), "ok", ("前の結果を使う", "reuse the result"))):
        out.append(box(4, y, 80, 36, names[0], kind, mono=True, size=12))
        if names[1]:
            out += [arrow([(87, y + 18), (103, y + 18)]), box(106, y, 54, 36, names[1], kind, mono=True, size=12), arrow([(163, y + 18), (179, y + 18)])]
        else:
            out.append(arrow([(87, y + 18), (179, y + 18)]))
        out += [box(182, y, 84, 36, names[2], kind, size=11.5), text(224, y + 51, res, 11.5, kind, bold=True)]
    return fig(140, ("rate を変えると、tax を通してそれを使うテストだけが動く。greet のテストは前の結果を使う", "Changing rate reruns only the test that reaches it through tax. The greet test reuses its result"), *out)


def shrink_steps():
    rows = (("1", ("性質を書く", "Write a property"), ("1000円以上なら、必ず安くなる", "cheaper at 1,000 yen or more"), ""),
            ("2", ("機械が入力を選んで試す", "The machine picks inputs and tries them"), ("8通り、200通り、…", "8 cases, 200 cases, …"), ""),
            ("3", ("性質を破る入力が見つかる", "An input breaks the property"), ("16個の買い物で失敗", "fails with 16 items"), "ng"),
            ("4", ("失敗した入力を小さくする", "Make that input smaller"), ("3個の買い物まで縮む", "down to 3 items"), "ok"))
    out = [text(4, 14, ("プロパティベーステスト", "Property-based testing"), 12, "sub", "start", bold=True)]
    for i, (n, head, sub, kind) in enumerate(rows):
        y = 22 + i * 58 + (24 if i == 3 else 0)
        out.append(box(4, y, 332, 44, "", kind))
        out += [text(20, y + 27, n, 14, "sub", bold=True), text(36, y + 18, head, 12, "ink", "start", bold=True), text(36, y + 35, sub, 11.5, "sub", "start")]
        if i < 2:
            out.append(arrow([(170, y + 46), (170, y + 57)]))
    out += [arrow([(310, 184), (310, 218)]), text(4, 212, ("シュリンキング（失敗が見つかった後）", "Shrinking (after a failure is found)"), 12, "ok", "start", bold=True)]
    return fig(268, ("性質を書き、機械が入力を選んで試し、性質を破る入力が見つかったら、シュリンキングがその入力を小さくする", "Write a property, let the machine try inputs, and when one breaks the property, shrinking makes it smaller"), *out)


def tape_shrink():
    out = [text(4, 14, ("初めに失敗した入力：16個、計40,892円", "First failing input: 16 prices, 40,892 yen in total"), 12, "ng", "start", bold=True)]
    for i, n in enumerate((700, 679, 2444, 4747, 2090, 1913, 1940, 3299, 390, 201, 4726, 1683, 3431, 3817, 4907, 3925)):
        out.append(box(4 + i % 8 * 42, 24 + i // 8 * 30, 38, 24, str(n), "ng", mono=True, size=10.5))
    out += [arrow([(170, 84), (170, 110)]), text(180, 101, ("品物を減らす、値段を下げる", "fewer items, lower prices"), 11.5, "sub", "start")]
    for i, n in enumerate((0, 0, 1000)):
        out.append(box(102 + i * 47, 116, 42, 28, str(n), "ok", mono=True, size=12))
    out.append(text(170, 162, ("縮めた入力：3個、計1,000円", "After shrinking: 3 prices, 1,000 yen in total"), 12, "ok", bold=True))
    return fig(170, ("16個の値段が、同じ失敗が起こる 0、0、1000 の3個まで縮む", "Sixteen prices shrink to three, 0, 0, and 1000, that still fail"), *out)


def perf_loop():
    steps = [(("測る", "measure"), "bench", "ok"), (("場所を探す", "find the spot"), "profile", "run"), (("直す", "fix it"), ("コード", "code"), ""), (("比べる", "compare"), "--compare", "ok"), (("見張る", "keep watch"), "@budget", "run")]
    pos = [(4, 8), (122, 8), (240, 8), (240, 92), (122, 92)]
    out = [box(x, y, 96, 46, [a, b], k, mono={1} if isinstance(b, str) else False, size=12) for (x, y), (a, b, k) in zip(pos, steps)]
    out += [arrow([(102, 31), (119, 31)]), arrow([(220, 31), (237, 31)]), arrow([(288, 56), (288, 89)]), arrow([(238, 115), (221, 115)]),
            arrow([(120, 115), (52, 115), (52, 57)], dash=True), text(4, 134, ("足りなければ、また", "repeat if needed"), 11.5, "sub", "start")]
    return fig(146, ("測る、場所を探す、直す、比べる、見張る、の順に進む", "Measure, find the spot, fix it, compare, then keep watch"), *out)


def perf_bench():
    out = []
    for g, (n, rows) in enumerate((("10", ((115, "115 ns"), (147, "147 ns"))), ("100", ((6527, "6,527 ns"), (1555, "1,555 ns"))), ("1,000", ((551831, "551,831 ns"), (8333, "8,333 ns"))))):
        y, top = 6 + g * 78, max(v for v, _ in rows)
        out.append(text(4, y + 12, (f"{n} 件", f"{n} names"), 12.5, anchor="start", bold=True))
        for i, (v, label) in enumerate(rows):
            w = max(3, round(v / top * 190))
            out += [text(4, y + 34 + i * 24, ("Vec", "Set")[i], 12, anchor="start", mono=True), box(38, y + 20 + i * 24, w, 20, "", ("run", "ok")[i]), text(44 + w, y + 34 + i * 24, label, 12, anchor="start")]
    return fig(238, ("1回の時間。10件では Vec が短く、100件と1,000件では Set が短い。棒の長さは件数ごとにそろえた", "Time per call. Vec is shorter at 10 names; Set is shorter at 100 and 1,000. Bars are scaled within each group"), *out)


def perf_scan():
    out = [text(4, 14, ("Vec：前から順に比べる", "Vec: compare from the front"), 12.5, "run", "start", bold=True), text(4, 122, ("Set：名前から計算した場所を見る", "Set: look where the name's hash points"), 12.5, "ok", "start", bold=True)]
    for i, s in enumerate("ABCDE"):
        x = 78 + i * 52
        out += [box(x, 62, 44, 28, s, "run"), box(x, 170, 44, 28, "DAEBC"[i], "ok" if i == 2 else "")]
    out += [box(4, 24, 56, 26, ("E は？", "E?")), arrow([(64, 37), (308, 37), (308, 59)], "run"), box(4, 132, 56, 26, ("E は？", "E?")), arrow([(64, 145), (204, 145), (204, 167)], "ok")]
    out += [text(100 + i * 52, 54, str(i + 1), 11, "run") for i in range(4)]
    return fig(204, ("Vec の contains は前から順に比べる。Set は、名前から計算した場所を見る", "contains on a Vec compares from the front; a Set looks at the place computed from the name"), *out)


def perf_copy():
    out = []
    for i, (code, note, kind, n) in enumerate((("notes.get(i)?", ("複製を作って返す", "returns a copy"), "ng", ("100回", "100")), ("notes[i]", ("借りるだけ", "only borrows"), "ok", ("0回", "0")))):
        y = 6 + i * 92
        out += [text(4, y + 12, code, 12.5, KIND[kind][1], "start", True, True), box(4, y + 24, 96, 40, ("長いメモ", "long note")),
                arrow([(104, y + 44), (146, y + 44)], KIND[kind][1]), box(150, y + 24, 96, 40, ("長いメモ", "long note") if i == 0 else ("見るだけ", "just looks"), kind, dash=i == 1),
                text(198, y + 80, note, 12, "sub"), text(298, y + 38, ("確保", "allocations"), 12, "sub"), text(298, y + 58, n, 15, KIND[kind][1], bold=True)]
    return fig(182, ("100件のメモを読むとき、get は100回メモリを確保し、角かっこは0回", "Reading 100 notes: get allocates 100 times, square brackets 0 times"), *out)


def perf_grow():
    out = [text(4, 14, ("[] から push", "start with [] and push"), 12.5, "run", "start", bold=True), text(4, 96, "Vec.with_capacity(n)", 12.5, "ok", "start", True, True)]
    x = 4
    for i, w in enumerate((12, 20, 34, 58, 104)):
        out.append(box(x, 26, w, 30, "", "run", dash=i < 4))
        x += w + 12
        if i < 4:
            out.append(text(x - 6, 46, "›", 14, "sub"))
    out += [text(4, 74, ("足りなくなるたびに、広い場所を取り直す（14回、計1.5 MiB）", "gets a bigger place each time it runs out (14×, 1.5 MiB)"), 11.5, "sub", "start"),
            box(4, 108, 104, 30, "", "ok"), text(4, 156, ("初めに1回だけ（1回、約0.46 MiB）", "once, at the start (1×, about 0.46 MiB)"), 11.5, "sub", "start")]
    return fig(162, ("空から足すと広い場所を何度も取り直す。with_capacity なら1回で済む", "Pushing onto an empty Vec moves to a bigger place again and again; with_capacity does it once"), *out)


FIGS = {f.__name__.replace("_", "-"): f for f in (test_cache, shrink_steps, tape_shrink, uncovered_map, perf_loop, perf_bench, perf_scan, perf_copy, perf_grow, pass_ways, borrow_time, shared_mut, releases, fork_tree, sealed, unsafe_reach, box_kinds, box_inner, box_handle, linear_box, ui_mem, ui_atlas, defer_nest, fail_up, containers, closure, contract, property_loop, utf8, grapheme, trait, json_trip, json_schema, caps, when, derive, enum_rec, derive_two, deriver, visibility, tui_loop, tui_grant, ui_uses, effect_slots)}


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
