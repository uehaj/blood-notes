#!/usr/bin/env python3
"""日本語版と英語版を作る。使い方: python3 tools/build.py（英語版だけなら、後ろに en）
記事を直し、bundle.json に登録してから実行する。blood-all*.html と docs/ は直接編集しない。"""
import html, json, pathlib, re, subprocess, sys

from deco import DROP, HOME, ICON, PAGE
from en import UI
from home import STAR_CSS, home, parts, star
from share import SITES, URL, card, ogp, share, small

HERE = pathlib.Path(__file__).resolve().parent
LANG = "en" if "en" in sys.argv[1:] else "ja"
EN = LANG == "en"
OUT = HERE.parent / ("blood-all-en.html" if EN else "blood-all.html")
SITE = HERE.parent / "docs" / ("en" if EN else "")
MANI = HERE / ("bundle.en.json" if EN else "bundle.json")
NOTE = HERE / ("disclaimer.en.html" if EN else "disclaimer.html")
TOOL = HERE / "build_bundle.py"
ABOUT = '<p style="margin:14px 0 18px;padding:14px 20px;max-width:none;border:1.5px solid #d81f3c;border-radius:14px;font-size:1.05rem;line-height:1.9">{about}</p>'
ALWAYS = {"tutorial"}  # 見出しをいつも出すページ。ほかは開いたときだけ

mani = json.loads(MANI.read_text(encoding="utf-8"))
pages = mani["pages"]
subprocess.run([sys.executable, str(TOOL), str(MANI), "-o", str(OUT)], check=True)
subprocess.run([sys.executable, str(HERE / "highlight.py"), str(OUT)], check=True)  # Markdown の記事は、ここで初めて色が付く
t = OUT.read_text(encoding="utf-8")


def ui(s):
    """外枠の文言を、英語版では訳に差し替える。"""
    for k in sorted(UI, key=len, reverse=True) if EN else ():
        s = s.replace(k, UI[k])
    return s


def rep(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70])
    t = t.replace(a, b)


# 兄弟サイトへのリンク。絵は Rattle ノートの favicon.svg の写し
SIB = '<a class="sib" href="https://uehaj.github.io/rattle-notes/' + ("en/" if EN else "") + '" target="_blank" rel="noopener noreferrer"><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#4a3aa7"/><g transform="translate(16 16) scale(.96) translate(-18.4 -14.6) rotate(40 16 16)" fill="none" stroke-linecap="round"><path stroke="#fff" stroke-width="3" d="M16 16V23"/><circle cx="16" cy="26.3" r="3" stroke="#fff" stroke-width="2.4"/><circle cx="16" cy="9.3" r="8.2" fill="#fff"/><path stroke="#4a3aa7" stroke-width="1.5" d="M7 5.6Q16 9.9 25 5.6M7 11.4Q16 15.7 25 11.4"/><g fill="#4a3aa7"><circle cx="11.4" cy="10.5" r="1.25"/><circle cx="16" cy="11.3" r="1.25"/><circle cx="20.6" cy="10.5" r="1.25"/></g><path stroke="#fff" stroke-width="1.9" d="M4.7 5.6Q3.7 9.3 4.7 13M27.3 5.6Q28.3 9.3 27.3 13"/></g></svg>' + ("Sister site: Rattle Notes" if EN else "兄弟サイト：Rattle ノート") + "</a>"
GH = '<a class="sib" href="https://github.com/uehaj/blood-notes" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>GitHub</a>'

# 選んだ言語を覚え、いま開いている章のまま移る。リンク先は相対パス。手元のファイルから開いても働くように、ファイル名まで書く。
# ?lang=ja は、localStorage が使えないブラウザでも、日本語を選んだことを伝えるため
OTHER = "ja" if EN else "en"
TOGGLE = f"""<a id="lang" href="{"blood-all.html" if EN else "blood-all-en.html"}" hreflang="{OTHER}" lang="{OTHER}" onclick="try{{localStorage.setItem('lang','{OTHER}')}}catch(e){{}}this.hash=location.hash">{"日本語" if EN else "English"}</a>"""
# 入り口（index.html）から本体（app.html）へ移る。日本語版は、選んだ言語か、ブラウザの第1言語が日本語でなければ英語版へ。/en/ は明示の URL なので移らない
ENTER = "location.replace('app.html'+location.search+location.hash)"
if not EN:
    ENTER = """(function(){var s,ja=new URLSearchParams(location.search).get('lang')==='ja';try{s=localStorage.getItem('lang')}catch(e){}
s=ja?'ja':s||(/^ja\\b/i.test((navigator.languages||[])[0]||navigator.language||'')?'ja':'en');location.replace(s==='en'?'en/index.html'+location.hash:'app.html'+location.search+location.hash)})()"""
# アドレス欄を入り口の URL に戻す。写して貼った先でも、カードが出るように
TIDY = """<script>if(/^http/.test(location.protocol))history.replaceState(null,'',location.href.replace('/app.html','/'))</script>\n"""
# 開かれた章と「いいね」を数える。GoatCounter に送るだけで、外部のスクリプトは読み込まない。章は # で替わるので、show() から呼ぶ
# 引数は https://www.goatcounter.com/help/pixel 。自分の閲覧を除くには、末尾に #nocount を付けて一度開く（#count で戻る）
HIT = """<script>(function(){
  if (navigator.webdriver || location.hostname !== 'uehaj.github.io' || !navigator.sendBeacon) return;
  var off = false, ref = '';
  function toggle(){ try {
    if (location.hash === '#nocount') { off = true; localStorage.setItem('nocount', '1'); alert('nocount: ON'); }
    if (location.hash === '#count' && confirm('Count my visits again? / 閲覧をまた数えますか？')) { localStorage.removeItem('nocount'); off = false; alert('nocount: OFF'); }
  } catch (e) { off = true; alert('nocount: ON (this page only)'); } }  // 設定を保存できなければ、この画面だけ止める
  toggle(); addEventListener('hashchange', toggle);
  try { ref = (/^(SITES|other)$/.exec(sessionStorage.getItem('blood-notes-ref')) || [''])[0]; sessionStorage.removeItem('blood-notes-ref'); } catch (e) {}  // 入り口（share.py の REF）が控えた名前
  window.hit = function(id, title){
    try { if (off || localStorage.getItem('nocount')) return; } catch (e) { return; }
    var q = {p: 'PATH' + id + '.html', t: title, r: ref, rnd: Math.random().toString(36).slice(2, 7)};
    ref = '';
    navigator.sendBeacon('https://uehaj.goatcounter.com/count?' + new URLSearchParams(q));
  };
  // 「いいね」（share.py の good）。押したことはブラウザに控え、日英で共通にする。目次には2つあるので、片方を押したら両方を変える。数えない設定なら、押せない理由を出す
  var all = {};
  window.liker = function(b, id, title, thanks, no){
    var key = 'blood-notes-like:' + id, same = all[id] = all[id] || [];
    function show(s){ b.hidden = false; b.disabled = true; b.lastChild.textContent = s; }
    same.push(function(){ show(thanks); });
    function done(){ same.forEach(function(f){ f(); }); }
    try { if (off || localStorage.getItem('nocount')) return show(no); if (localStorage.getItem(key)) return show(thanks); } catch (e) { return; }
    b.hidden = b.disabled = false;
    b.onclick = function(){
      try { if (off || localStorage.getItem('nocount')) return show(no); if (localStorage.getItem(key)) return done(); } catch (e) { b.hidden = true; return; }  // 数えてよいか分からなければ、送らない
      var q = {p: 'like/blood-notes/' + id, t: title, e: 'true', rnd: Math.random().toString(36).slice(2, 7)};
      try { localStorage.setItem(key, '1'); } catch (e) { b.hidden = true; return; }  // 控えられなければ、何度も送れてしまうので送らない
      var ok = false; try { ok = navigator.sendBeacon('https://uehaj.goatcounter.com/count?' + new URLSearchParams(q)); } catch (e) {}
      if (ok) done(); else localStorage.removeItem(key);
    };
  };
})()</script>
""".replace("PATH", "/blood-notes/" + ("en/" if EN else "") + "s/").replace("SITES", SITES)  # GoatCounter の画面から開けるように、実在する共有用ページ（s/）のアドレスで数える

subs = {}
ids = {}  # 章ごとの、節とコラムと小見出しの id
titles = {}


def each(m):
    pid, d = m[2], html.unescape(m[4])
    if pid == "home":
        a, z = d.index("<main>") + 6, d.index("</main>")
        d = d[:a] + home(mani["title"], mani["subtitle"], pages, NOTE.read_text(encoding="utf-8"), LANG) + d[z:]
    else:
        page = next(p for p in pages if p["id"] == pid)
        name = page["label"]
        h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", d, re.S)[1])
        titles[pid] = html.unescape(h1)
        assert titles[pid].startswith(name), f"本文の題「{h1}」が、サイドバーの「{name}」で始まっていない: {pid}"

        def perma(i=""):
            """題の前の「#」。右クリックで、共有用ページのアドレスを写せる。文字は CSS で出す（検索や見出しの文字に混ざらないように）。"""
            return f'<a class="perma" href="{URL}{"en/" if EN else ""}s/{pid}.html{"#" + i if i else ""}" data-id="{i}" aria-label="{"Link to this section" if EN else "ここへのリンク"}"></a>'

        d = re.sub(r"<h1[^>]*>", lambda m: m[0] + perma(), d, count=1)
        d = d.replace("</h1>", "</h1>\n" + ABOUT.format(**page), 1)  # 概要の about は bundle.json に必ず書く
        d = d.replace("<style", "<style>a { color:#b5152f; } @media (prefers-color-scheme:dark) { a { color:#ff6b7d; } }</style>\n<style", 1)  # 各章の指定が優先
        found = []

        def head(h):
            i = re.search(r'\bid="([^"]+)"', h[1])
            assert i, f"節に id が無い: {pid}「{h[2]}」"  # 共有したリンクが、節を足してもずれないように、名前を付ける
            found.append((i[1], re.sub(r"<[^>]+>", "", h[2])))
            return f"<h2{h[1]}>{perma(i[1])}{h[2]}</h2>"

        d = re.sub(r"<h2([^>]*)>(.*?)</h2>", head, d, flags=re.S)
        subs[pid] = found
        assert '<aside class="col">' not in d, f"コラムに id が無い: {pid}"
        d, n = re.subn(r'(<aside class="col" id="([^"]+)"[^>]*>\s*<h3[^>]*>)', lambda m: m[1] + perma(m[2]), d)
        assert n == d.count('<aside class="col"'), f"題の無いコラムがある: {pid}"
        d = re.sub(r'<(h[34]) id="([^"]+)"[^>]*>', lambda m: m[0] + perma(m[2]), d)  # 小見出し。比較カードの札には、id を付けない
        names = re.findall(r'<(?:h[234]|aside)\b[^>]*? id="([^"]+)"', d)
        assert all(d.count(f' id="{x}"') == 1 for x in names), f"id が重なっている: {pid}"
        ids[pid] = names
    d = d.replace("</head>", (HOME if pid == "home" else PAGE) + "</head>", 1)
    assert d.count("</main>") == 1, pid
    d = d.replace("</main>", (share(mani["title"], "", LANG) + f'<div class="share" style="margin:.2rem 0 1rem;padding:0;border:0">{SIB}{GH}</div>' if pid == "home" else share(f'{name}{" | " if EN else "｜"}{mani["title"]}', pid, LANG)) + "</main>")
    return m[1] + m[3] + html.escape(d, quote=True) + '"'


t = re.sub(r'(<iframe id="pg-([\w-]+)")([^>]*? srcdoc=")([^"]*)"', each, t)
assert len(subs) == len(pages), sorted(subs)
IDS = HERE / "ids.json"  # 日英で同じ id かを見るためのもの。日本語版が書き、英語版が比べる
if EN:
    other = json.loads(IDS.read_text(encoding="utf-8"))
    assert ids == other, f"日英で id が違う: {[p for p in ids if ids[p] != other.get(p)]}"
else:
    IDS.write_text(json.dumps(ids, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

group = None
PARTS = parts(pages)
for p in pages:
    pid = p["id"]
    n, name, hue = PARTS[p["group"]]
    link = f'<a href="#{pid}" data-pid="{pid}">{html.escape(p["label"])}</a>'
    badged = link.replace("</a>", star(pid, LANG) + "</a>")
    cls = "sub" if pid in ALWAYS else "sub fold"
    kids = "".join(f'<a class="{cls}" href="#{pid}/{h}" data-pid="{pid}" data-sec="{h}">{x}</a>' for h, x in subs[pid])
    rep(link, (f'<b style="--h:{hue}"><i>{n}</i>{name}</b>' if p["group"] != group else "") + (badged.replace("<a ", '<a class="new" ', 1) if p.get("new") else badged) + kids)
    group = p["group"]
    if pid in ALWAYS:
        o = re.search(rf'<option value="{pid}"[^>]*>[^<]*</option>', t)[0]
        rep(o, o + "".join(f'<option value="{pid}/{h}">　{x}</option>' for h, x in subs[pid]))

rep('<nav class="quick">', ui('<button id="qb" type="button" aria-label="検索" aria-expanded="false" aria-controls="q"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></button>\n  <a class="dis" href="#home">個人の試用ノートです。網羅性、正確さの保証はありません</a>\n  ' + SIB + GH + '\n  <input id="q" type="search" placeholder="検索" aria-label="ノートを検索" autocomplete="off">\n  <button id="kb" type="button">キー操作 <kbd>?</kbd></button>\n  <dialog id="keys" aria-label="キー操作"><form method="dialog"><h2>キー操作</h2><table><tr><td><kbd>n</kbd><span class="ctrl"> か <kbd>Ctrl</kbd>+<kbd>N</kbd></span></td><td>次のページ</td></tr><tr><td><kbd>p</kbd><span class="ctrl"> か <kbd>Ctrl</kbd>+<kbd>P</kbd></span></td><td>前のページ</td></tr><tr><td><kbd>j</kbd></td><td>次の見出し</td></tr><tr><td><kbd>k</kbd></td><td>前の見出し</td></tr><tr><td><kbd>t</kbd></td><td>目次</td></tr><tr><td><kbd>/</kbd></td><td>検索</td></tr><tr><td><kbd>?</kbd></td><td>この一覧を開く、閉じる</td></tr></table><p>日本語入力がオンだと、文字だけのキーは効かないことがあります。</p><button>閉じる</button></form></dialog>\n  <div id="hits" role="status" hidden></div>\n  <nav class="quick" aria-label="記事">'))
rep("if (e.data && e.data.fnNav) show(String(e.data.fnNav)); });", "if (e.data && e.data.fnNav && [].some.call(document.querySelectorAll('iframe'), function(f){ return f.contentWindow === e.source; })) { var n = String(e.data.fnNav); location.hash = n.charAt(0) === '#' ? cur + '/' + n.slice(1) : n; } });")

a = t.rindex("  function show(id){")
b = t.index("  sel.addEventListener('change'", a)
t = t[:a] + """  var cur = '';
  function show(h){
    var k = h.indexOf('/'), id = k < 0 ? h : h.slice(0, k), sec = k < 0 ? '' : h.slice(k + 1);
    if (ids.indexOf(id) < 0) { id = 'home'; sec = ''; }
    var full = sec ? id + '/' + sec : id, same = cur === id;
    cur = id;
    ids.forEach(function(p){
      document.getElementById('pg-' + p).classList.toggle('show', p === id); });
    sel.value = full; if (sel.selectedIndex < 0) sel.value = id;
    var now = null;
    document.querySelectorAll('.quick a').forEach(function(a){
      var mine = a.dataset.pid === id, on = mine && (a.dataset.sec || '') === sec;
      a.classList.toggle('on', on);
      a.classList.toggle('open', mine);
      if (mine) a.classList.remove('shut');
      a.classList.toggle('in', !on && !a.dataset.sec && mine);
      if (on) { now = a; a.setAttribute('aria-current', 'page'); } else a.removeAttribute('aria-current'); });
    if (now) now.scrollIntoView({block: 'nearest'});
    if (location.hash.slice(1) !== full) history.replaceState(null, '', '#' + full);
    if (!same && window.hit) hit(id, document.getElementById('pg-' + id).title);
    if (sec || same || byKey) jump(document.getElementById('pg-' + id), sec);
    if (byKey) { byKey = false; document.getElementById('pg-' + id).contentWindow.focus(); }
  }
  function jump(f, sec){
    var d = f.contentDocument;
    if (!d || d.readyState !== 'complete' || d.URL === 'about:blank') {
      f.addEventListener('load', function(){ jump(f, sec); }, {once:true}); return; }
    void f.contentWindow.scrollY;  // 表示した直後は、先に配置を計算させる。しないと、動かした後で元の位置に戻されることがある
    var el = sec && d.getElementById(sec);
    if (el) el.scrollIntoView(); else if (!sec) f.contentWindow.scrollTo(0, 0);
  }
  document.getElementById('hd').addEventListener('click', function(e){
    var a = e.target.closest('a'); if (!a || a.hash !== location.hash || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var subs = a.dataset.pid && !a.dataset.sec ? document.querySelectorAll('.quick a.sub[data-pid="' + a.dataset.pid + '"]') : [];
    var shut = subs.length && !subs[0].classList.contains('shut');  // いまの章の題をもう一度押したら、下の見出しをたたむ。次に押したら開く
    show(a.hash.slice(1));
    subs.forEach(function(s){ s.classList.toggle('shut', shut); }); });
""" + ui((HERE / "search.js").read_text(encoding="utf-8")) + (HERE / "keys.js").read_text(encoding="utf-8") + t[b:]

t = re.sub(r'<span class="title">(.*?)</span>', lambda m: f'<a class="title" href="#home" title="{ui("目次へ")}">{DROP}{m[1]}</a>\n  ' + TOGGLE, t, count=1)
t = t.replace('title="目次"', f'title="{ui("目次")}"').replace('>目次<', f'>{ui("目次")}<').replace('aria-label="文書の選択"', f'aria-label="{ui("文書の選択")}"')
TAGS = ICON + "\n" + ogp(mani["title"], f"{mani['subtitle']} {len(pages)} chapters, from a tutorial to quick references." if EN else f"プログラミング言語 {mani['subtitle']}チュートリアルから早見表まで、全{len(pages)}章。", LANG)
t = t.replace("<title>", TAGS + "\n<title>", 1)
i = t.index("</style>")
t = t[:i] + STAR_CSS + """
header .quick b { display:none; }
.quick a.new::after { content:"NEW"; margin-left:.45rem; padding:.08rem .4rem; border-radius:999px; background:#15803d; color:#fff; font-size:.62rem; font-weight:700; vertical-align:.1em; }
.quick a.new.on::after { background:#fff; color:#15803d; }
#q { width:100%; margin:.3rem 0 .4rem; padding:.45rem .6rem; font-size:16px; background:var(--bg); color:var(--fg); border:1px solid var(--border); border-radius:6px; }
#kb { display:none; }
@media (min-width:761px) { #kb { display:block; margin:0 0 .2rem; padding:.25rem .6rem; border:0; border-radius:6px; background:none; color:var(--fg); font:inherit; font-size:.78rem; cursor:pointer; } #kb:hover { background:var(--border); } }
kbd { display:inline-block; min-width:1.5em; padding:.05em .4em; border:1px solid var(--border); border-bottom-width:2px; border-radius:5px; background:var(--bg); font:600 .85em ui-monospace,Menlo,monospace; text-align:center; }
#keys { margin:auto; max-width:min(26rem,92vw); padding:1.2rem 1.5rem; border:1px solid var(--border); border-radius:12px; background:var(--bg); color:var(--fg); }
#keys::backdrop { background:rgb(0 0 0 / .35); }
#keys h2 { margin:0 0 .6rem; font-size:1.05rem; }
#keys td { padding:.35rem 1.4rem .35rem 0; font-size:.92rem; }
#keys p { margin:.7rem 0; font-size:.8rem; line-height:1.6; opacity:.85; }
#keys button { padding:.35rem 1rem; border:1px solid var(--border); border-radius:6px; background:none; color:var(--fg); font:inherit; font-size:.88rem; cursor:pointer; }
#keys:not(.mac) .ctrl { display:none; }
#hits { flex-basis:100%; font-size:.82rem; line-height:1.55; }
#hits p { margin:.4rem .6rem; }
#hits a { display:block; padding:.5rem .6rem; border-top:1px solid var(--border); color:var(--fg); text-decoration:none; overflow-wrap:anywhere; }
#hits a:hover, #hits a:focus { background:var(--border); }
#hits b { display:block; color:var(--accent); }
#hits mark { background:#ffe08a; color:#1a1a2e; }
header.searching .quick { display:none; }
.dis { display:block; font-size:.74rem; line-height:1.5; color:var(--fg); opacity:.85; padding:0 .6rem .3rem; }
.sib { display:flex; align-items:center; gap:.35rem; font-size:.78rem; line-height:1.5; color:var(--fg); padding:0 .6rem .35rem; } .sib svg { width:1.15em; height:1.15em; flex:none; }
@media (min-width:761px) {
  header { position:fixed; inset:0 auto 0 0; width:240px; display:block; overflow-y:auto; padding:1.2rem .8rem; border-bottom:0; border-right:1px solid var(--border); }
  header .title { display:block; font-size:1.05rem; padding:0 .6rem .8rem; }
  header select { display:none; }
  header:not(.searching) .quick { display:block; }
  header .quick b { --c:hsl(var(--h) 62% 38%); display:flex; align-items:center; gap:.5rem; font-size:.8rem; font-weight:700; color:var(--c); padding:1.2rem .6rem .35rem; }
  header .quick b i { font-style:normal; flex:none; width:1.45rem; height:1.45rem; border-radius:.4rem; display:grid; place-items:center; background:var(--c); color:var(--bg); }
  header .quick a, header .quick a.on { display:block; border:0; border-radius:6px; padding:.45rem .6rem; font-size:.9rem; line-height:1.45; }
  header .quick a { color:var(--fg); }
  header .quick a:hover { background:var(--border); }
  header .quick a.in { color:var(--accent); font-weight:700; }
  header .quick a.sub, header .quick a.sub.on { margin-left:.9rem; padding:.25rem .6rem; font-size:.8rem; }
  header .quick a.sub { border-left:2px solid var(--border); border-radius:0 6px 6px 0; }
  header .quick a.fold:not(.open), header .quick a.sub.shut { display:none; }
  header .quick a.on { background:var(--accent); color:var(--bg); }
  main { top:0; left:240px; }
}
@media (min-width:761px) and (prefers-color-scheme:dark) { header .quick b { --c:hsl(var(--h) 65% 70%); } }
header .title { text-decoration:none; }
#lang { padding:.1rem .4rem; border-radius:6px; background:#ffd83d; font-size:.72rem; font-weight:700; color:#222; white-space:nowrap; }
@media (min-width:761px) { #lang { position:absolute; top:1.35rem; right:.5rem; } }
#qb { display:none; }
@media (max-width:760px) {
  header .quick, .dis, .sib, header:not(.find) #q { display:none; }
  header { gap:.4rem .6rem; padding:.35rem .7rem; }
  header select { flex:1 1 0; min-width:0; max-width:none; font-size:16px; }
  #qb { display:grid; place-items:center; width:44px; height:40px; margin-right:-.4rem; padding:0; border:0; border-radius:6px; background:none; color:var(--accent); }
  #qb svg { width:22px; fill:none; stroke:currentColor; stroke-width:2.2; stroke-linecap:round; }
  header.find #qb { background:var(--border); }
  #q { flex-basis:100%; margin:0 0 .2rem; }
  #hits { max-height:50vh; overflow-y:auto; }
}
""" + t[i:]
OUT.write_text(t, encoding="utf-8")
SITE.mkdir(exist_ok=True)
t = re.sub(r'id="lang" href="[^"]+"', f'id="lang" href="{"../index.html?lang=ja" if EN else "en/index.html"}"', t, count=1)
# GitHub Pages 用（main ブランチの docs/ を公開する）
(SITE / "app.html").write_text(t.replace("<title>", HIT + TIDY + "<title>", 1), encoding="utf-8")
(SITE / "index.html").write_text(small(mani["title"], TAGS, LANG, "app.html", ENTER), encoding="utf-8")
(SITE / "s").mkdir(exist_ok=True)
for pid, title, text in [("", mani["title"], mani["subtitle"])] + [(p["id"], titles[p["id"]], p["desc"]) for p in pages]:
    (SITE / "s" / f"{pid or 'home'}.html").write_text(card(title, text, pid, LANG, mani["title"]), encoding="utf-8")
if not EN:
    (SITE / ".nojekyll").touch()
print("ページ", len(pages) + 1, "見出し", sum(map(len, subs.values())), "KB", OUT.stat().st_size // 1024)
if not EN and (HERE / "bundle.en.json").exists():
    subprocess.run([sys.executable, __file__, "en"], check=True)
