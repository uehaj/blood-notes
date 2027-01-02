"""共有ボタンと OGP。ボタンはただのリンクで、押すまで外部と通信しない。
アイコンは Simple Icons 16.42.0（CC0）の形を埋め込んだもの。ロゴの商標は各社のもの。"""
import html
from urllib.parse import quote

URL = "https://uehaj.github.io/blood-notes/"
TAGS = ("bloodlang", "blood_note")  # Blood だけだと「血液」の投稿に混ざる。- はタグがそこで切れるので _ にする。Facebook は1つだけ。LINE とはてなの共有には、タグを渡す決まりがない
ICONS = {  # 名前: (色, 形)
    "X": ("currentColor", "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z"),
    "Bluesky": ("#1185fe", "M5.202 2.857C7.954 4.922 10.913 9.11 12 11.358c1.087-2.247 4.046-6.436 6.798-8.501C20.783 1.366 24 .213 24 3.883c0 .732-.42 6.156-.667 7.037-.856 3.061-3.978 3.842-6.755 3.37 4.854.826 6.089 3.562 3.422 6.299-5.065 5.196-7.28-1.304-7.847-2.97-.104-.305-.152-.448-.153-.327 0-.121-.05.022-.153.327-.568 1.666-2.782 8.166-7.847 2.97-2.667-2.737-1.432-5.473 3.422-6.3-2.777.473-5.899-.308-6.755-3.369C.42 10.04 0 4.615 0 3.883c0-3.67 3.217-2.517 5.202-1.026"),
    "Facebook": ("#0866ff", "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"),
    "LINE": ("#06c755", "M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"),
    "はてなブックマーク": ("#00a4de", "M20.47 0C22.42 0 24 1.58 24 3.53v16.94c0 1.95-1.58 3.53-3.53 3.53H3.53C1.58 24 0 22.42 0 20.47V3.53C0 1.58 1.58 0 3.53 0h16.94zm-3.705 14.47c-.78 0-1.41.63-1.41 1.41s.63 1.414 1.41 1.414 1.41-.645 1.41-1.425-.63-1.41-1.41-1.41zM8.61 17.247c1.2 0 2.056-.042 2.58-.12.526-.084.976-.222 1.32-.412.45-.232.78-.564 1.02-.99s.36-.915.36-1.48c0-.78-.21-1.403-.63-1.87-.42-.48-.99-.734-1.74-.794.66-.18 1.156-.45 1.456-.81.315-.344.465-.824.465-1.424 0-.48-.103-.885-.3-1.26-.21-.36-.493-.645-.883-.87-.345-.195-.735-.315-1.215-.405-.464-.074-1.29-.12-2.474-.12H5.654v10.486H8.61zm.736-4.185c.705 0 1.185.088 1.44.262.27.18.39.495.39.93 0 .405-.135.69-.42.855-.27.18-.765.254-1.44.254H8.31v-2.297h1.05zm8.656.706v-7.06h-2.46v7.06H18zM8.925 9.08c.71 0 1.185.08 1.432.24.245.16.367.435.367.83 0 .38-.13.646-.39.804-.265.154-.747.232-1.452.232h-.57V9.08h.615z"),
}
CHAIN = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1.500 1.500M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1.500-1.500"/></svg>'
CSS = """<style>.share{margin:3rem 0 1rem;padding-top:1.2rem;border-top:1px solid var(--border,#ccc);display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;font-size:.88rem}
.share b{margin-right:.3rem}.share svg{width:1.15em;min-width:0;height:1.15em;flex:none}.share a,.share button{display:inline-flex;align-items:center;gap:.45rem;font:inherit;line-height:1.4;padding:.45rem .9rem;border:1px solid #d81f3c;border-radius:999px;background:none;color:inherit;text-decoration:none;cursor:pointer}
.share.mini{margin:.2rem 0 -.4rem;padding:0;border:0;gap:.15rem;justify-content:flex-end}.share.mini a{width:36px;height:36px;padding:0;border:0;justify-content:center}.share.mini svg{width:17px;height:17px}
.share [hidden]{display:none}.share .like{border-width:2px;font-weight:700}.share .like:disabled{opacity:1;cursor:default;background:rgba(220,36,64,.14)}
.share a:hover,.share button:hover{background:rgba(220,36,64,.12)}</style>"""


def icon(name):
    color, d = ICONS[name]
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="{color}"><path d="{d}"/></svg>'


WORDS = {"ja": ("共有する", "{}で共有（新しいタブ）", "リンクをコピー", "コピーしました", "このリンクをコピーしてください", "いいね", "ありがとう！", "数えない設定のため、送れません"),
         "en": ("Share", "Share on {} (new tab)", "Copy link", "Copied", "Copy this link", "Like", "Thank you!", "Not available while counting is off")}


def home_url(lang):
    return URL + ("en/" if lang == "en" else "")


def card_url(pid, lang):
    return f"{home_url(lang)}s/{pid or 'home'}.html"


def good(pid, lang, count=None):
    """「いいね」ボタン。送るのは build.py の HIT の liker で、公開サイトでだけ押せる。count は、目次の右上に置く数の入った版で、手元でも数は見える。"""
    like, thanks, no = WORDS[lang][5:]
    if count is not None:
        like = f"{like} {count}"
        thanks, no = f"{like}　{thanks}", f"{like}　{no}"
    return f"""<button type="button" class="like" {"hidden" if count is None else "disabled"}><span aria-hidden="true">👍</span><span role="status">{like}</span></button><script>if(parent.liker)parent.liker(document.currentScript.previousElementSibling,'{pid or "home"}',document.title,'{thanks}','{no}')</script>"""


def share(title, pid="", lang="ja", mini=False, count=None):
    """pid があれば、その章を開く URL を共有する。mini は、目次の右上に置くアイコンだけの版で、count はそこに出す「いいね」の数。"""
    head, label, copy_it, copied, ask = WORDS[lang][:5]
    link = card_url(pid, lang) if pid else home_url(lang)  # トップの URL だけでカードが出る。s/home.html は、貼られたリンクのために残す
    u, t = quote(link, safe=""), quote(title, safe="")
    to = [
        ("X", f"https://x.com/intent/post?text={t}&url={u}&hashtags={",".join(TAGS)}"),
        ("Bluesky", f"https://bsky.app/intent/compose?text={t}%20{u}{"".join("%20%23" + x for x in TAGS)}"),
        ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}&hashtag=%23{TAGS[0]}"),
        ("LINE", f"https://social-plugins.line.me/lineit/share?url={u}"),
        ("はてなブックマーク", f"https://b.hatena.ne.jp/add?mode=confirm&url={u}"),
    ]
    show = lambda n: "Hatena Bookmark" if lang == "en" and n == "はてなブックマーク" else n
    links = "".join(f'<a href="{html.escape(h)}" target="_blank" rel="noopener noreferrer" aria-label="{label.format(show(n))}">{icon(n)}{"" if mini else show(n)}</a>' for n, h in to)
    if mini:
        return f'{CSS}<div class="share mini">{good(pid, lang, count)}{links}</div>'
    copy = f"""<button type="button" onclick="var b=this;navigator.clipboard.writeText('{link}').then(function(){{b.lastChild.textContent='{copied}'}},function(){{prompt('{ask}','{link}')}})">{CHAIN}<span>{copy_it}</span></button>"""
    return f'{CSS}<div class="share">{good(pid, lang)}<b>{head}</b>{links}{copy}</div>'


def ogp(title, text, lang="ja", site="", url=""):
    """url を渡すと、共有専用のページ（card）のタグになる。"""
    e, en, small = html.escape, lang == "en", bool(url)
    url = url or home_url(lang)
    alt = "".join(f'<link rel="alternate" hreflang="{k}" href="{home_url(k)}">\n' for k in ("ja", "en"))
    tags = [("og:type", "website"), ("og:site_name", site or title), ("og:title", title), ("og:description", text), ("og:url", url), ("og:locale", "en_US" if en else "ja_JP"),
            ("og:image", URL + ("ogp-en.png" if en else "ogp.png") + "?v=2"), ("og:image:width", "1200"), ("og:image:height", "630"), ("og:image:alt", f'A red drop and the title "{site or title}"' if en else f"赤い水滴と「{site or title}」の題")]
    return (f'<meta name="description" content="{e(text)}">\n{"" if small else f'<link rel="canonical" href="{url}">{chr(10)}{alt}'}<meta name="twitter:card" content="summary_large_image">\n'
            + "\n".join(f'<meta property="{k}" content="{e(v)}">' for k, v in tags))


def card(title, text, pid, lang, site):
    """共有専用の小さなページ。# はサーバーに届かないので、章ごとのカードはここで出す。人は本来の章へ移る。
    s/box.html#vs-rust のように節を付けると、その節へ移る（#box/vs-rust と書いてもよい）。"""
    to = "../index.html" + (f"#{pid}" if pid else "")
    return small(title, ogp(title, text, lang, site, card_url(pid, lang)), lang, to, 'var h=location.hash.slice(1);location.replace("../index.html"+(h?"#"+(h.indexOf("/")<0?"PID"+h:h):"TO"))'.replace("PID", f"{pid}/" if pid else "").replace("TO", f"#{pid}" if pid else ""))


# 入り口はすぐ本体へ移るので、どこから来たかを控えて渡す（build.py の HIT が使う）。社内のサイト名などを残さないように、知られたサービスの名前か other だけにする
SITES = r"t\.co|x\.com|twitter\.com|bsky\.app|facebook\.com|line\.me|hatena\.ne\.jp|google\.com|google\.co\.jp|bing\.com|duckduckgo\.com|yahoo\.com|yahoo\.co\.jp|github\.com|zenn\.dev|qiita\.com|reddit\.com|news\.ycombinator\.com"
REF = r"""try{var u=document.referrer&&new URL(document.referrer);if(u&&u.origin!==location.origin&&!localStorage.getItem('nocount')){
var m=/(^|\.)(SITES)$/.exec(u.hostname);sessionStorage.setItem('blood-notes-ref',m?m[2]:'other')}}catch(e){}""".replace("SITES", SITES)


def small(title, tags, lang, to, js):
    """タグと移動だけのページ。本体（app.html）は1.5MBあり、X がカードを出さなかったので、入り口を分けている。"""
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{tags}
<script>{REF}
{js}</script>
</head><body><p><a href="{to}">{html.escape(title)}</a></p></body></html>
"""
