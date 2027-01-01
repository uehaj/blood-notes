#!/usr/bin/env python3
"""記事に載せたコードを、まとめて動かす。使い方: python3 tools/check_code.py [blood の場所] [--update]
test のあるコードは blood test に、main だけのコードは blood check に1つずつかけ、前回の結果（check_code.json）と違うものだけを出す。違いがあれば終了コード1。
記事を直したときと、Blood の版を上げたときに使う。結果が正しければ --update で書き直す。
例: BLOOD_TOOLCHAIN=local python3 tools/check_code.py ~/.blood/toolchains/v0.0.30/blood"""
import hashlib, html, json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = HERE / "check_code.json"
args = [a for a in sys.argv[1:] if a != "--update"]
BLOOD = str(pathlib.Path(args[0]).expanduser().resolve()) if args else "blood"
DEF = re.compile(r"^(?:@.*\) )?(?:pub |priv |linear )*(?:fn|struct|enum|trait|service|layer|type|const) ([\w.]+)", re.M)
PKG = re.compile(r"\b(csv|verify|mermaid)\.\w")  # 足すだけで使える公式パッケージ。ほかは、記事に載せた package.blood を使う
# 記事で省いた定義。ここにあるものは、記事のコードだけでは動かない
EXTRA = {
    "blood-clauses.html": """pub struct TooMany {}
pub service Log { fn put(msg: str) -> (); }
pub layer Quiet: Log { fn put(msg: str) -> () {} }""",
    "lock-statechart.html": """pub struct Simple {}
impl verify.Model<State, Act> for Simple {
    fn init(m: Simple, mut out: Vec<State>) { verify.Model.init(Lock.Simple, mut out) }
    fn actions(m: Simple, s: State, mut out: Vec<Act>) { verify.Model.actions(Lock.Simple, s, mut out) }
    fn step(m: Simple, s: State, a: Act) -> Option<State> { verify.Model.step(Lock.Simple, s, a) }
    fn check(m: Simple, s: State, mut broken: Vec<verify.FailureId>) { verify.Model.check(Lock.Simple, s, mut broken) }
}
impl verify.Named<Act> for Simple { fn action_name(m: Simple, a: Act) -> str { "$a" } }""",
}
NG = re.compile(r"(?:rejected|unsupported) ([\w ]+):|fail cases=")


def blocks(path):
    """記事のコードを、順に返す。エラー文（class="err"）は除く。"""
    t = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        return re.findall(r"^```blood\n(.*?)^```", t, re.S | re.M)
    pres = re.findall(r"<pre(?![^>]*err)[^>]*>(.*?)</pre>", t, re.S)
    return [html.unescape(re.sub(r"<[^>]+>", "", p)) for p in pres]


def run(code, manifests):
    """1つのコードを動かし、ok か、エラーの名前を返す。"""
    m = re.search(r"^namespace (\w+)", code, re.M)
    ours = [p for p in manifests if re.search(r"\bt?ui\.", code) and (not m or f'name: "{m[1]}"' in p)]
    d = ROOT / "workdir/check" / hashlib.sha1((BLOOD + code + "".join(ours)).encode()).hexdigest()[:12]
    d.mkdir(parents=True, exist_ok=True)
    name = m[1] if m else re.search(r'name: "(\w+)"', ours[0])[1] if ours else "app" if "@derive(app." in code else "hello"
    deps = sorted(set(PKG.findall(code)))
    dep = "".join(f'Dep {{ name: "{p}", source: .Blood }}, ' for p in deps)
    ffi = "    ffi: Ffi {}\n" if "std.Unsafe" in code else ""
    (d / "package.blood").write_text(ours[0] if ours else f'Package {{\n    name: "{name}"\n    deps: [{dep}]\n{ffi}}}\n', encoding="utf-8")
    (d / "main.blood").write_text(code if m else f"namespace {name}\n\n{code}", encoding="utf-8")
    try:
        if deps or ours:
            subprocess.run([BLOOD, "pkg", "lock"], cwd=d, capture_output=True, timeout=120)
        r = subprocess.run([BLOOD, "test" if re.search(r'^test "', code, re.M) else "check"], cwd=d, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return "timeout"
    if r.returncode == 0:
        return "ok"
    e = NG.search(r.stdout + r.stderr)
    return (e[1] or "test failed") if e else f"exit {r.returncode}"


def gather(code, others, after):
    """code が使う名前の定義を、others の先頭から順に探して集める。impl だけのコードは、前にあるものだけを使う。"""
    use, todo = [], [code]
    while todo:
        c = todo.pop()
        have = {n for b in use + [code] for n in DEF.findall(b)}
        for b in others:
            new = set(DEF.findall(b))
            impl = set(re.findall(r"^impl .* for (\w+)", b, re.M)) if b not in after else set()
            if b not in use and not new & have and (new & set(re.findall(r"\w+", c)) or impl & set(DEF.findall(c))):
                use.append(b)
                todo.append(b)
                have |= new
    return "\n\n".join(sorted(use + [code], key=lambda b: not b.lstrip().startswith("namespace ")))


def check(job):
    """そのまま試し、だめなら、使っている名前の定義を同じ記事から集めて試す。続きもののコードがあるため。"""
    page, bs, i = job
    code, extra = bs[i], [EXTRA[n] for n in EXTRA if page.endswith(n)]
    manifests = [b for b in bs if b.startswith("Package {")]
    others = [b for b in bs if b not in manifests]
    before, after = [b for b in bs[:i] if b in others], [b for b in bs[i + 1:] if b in others]
    first = run(code, manifests)
    # 同じ名前が何度も出る記事があるので、近いほうからと、初めからの両方を試す
    for order in (before[::-1], before):
        full = gather(code, order + after + extra, after)
        if first == "ok" or full == code:
            break
        r = run(full, manifests)
        first = r if r == "ok" or order is not before else first
    return f"{page} {hashlib.sha1(code.encode()).hexdigest()[:8]}", first, code


jobs = []
for lang in ("", "en"):
    for p in json.loads((HERE / ("bundle.en.json" if lang else "bundle.json")).read_text(encoding="utf-8"))["pages"]:
        path = (HERE / p["file"]).resolve()
        bs = blocks(path)
        jobs += [(str(path.relative_to(ROOT)), bs, i) for i, b in enumerate(bs) if re.search(r'^(test "|(pub )?fn main\()', b, re.M)]
assert len(jobs) > 100, f"コードが {len(jobs)} 件しか見つからない。記事の書き方が変わったかもしれない"
with ThreadPoolExecutor(6) as ex:
    got = list(ex.map(check, jobs))
now = {k: r for k, r, _ in got}
old = json.loads(BASE.read_text(encoding="utf-8")) if BASE.exists() else {}
bad = [(k, r, c) for k, r, c in got if r != old.get(k, "ok")]
for k, r, c in bad:
    print(f"{k}: {old.get(k, 'ok')} → {r}\n    " + "\n    ".join(c.strip().splitlines()[:4]))
print(f"{len(got)} 件中、通ったもの {sum(r == 'ok' for _, r, _ in got)} 件、前回と違うもの {len(bad)} 件")
if "--update" in sys.argv:
    BASE.write_text(json.dumps({k: r for k, r in now.items() if r != "ok"}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"書き直した: {BASE.name}")
elif bad:
    sys.exit(1)
