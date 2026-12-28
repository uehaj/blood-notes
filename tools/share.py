"""共有ボタンと OGP。ボタンはただのリンクで、押すまで外部と通信しない。ロゴは使わない。"""
import html
from urllib.parse import quote

URL = "https://uehaj.github.io/blood-notes/"
CSS = """<style>.share{margin:3rem 0 1rem;padding-top:1.2rem;border-top:1px solid var(--border,#ccc);display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;font-size:.88rem}
.share b{margin-right:.3rem}.share a,.share button{font:inherit;line-height:1.4;padding:.45rem .9rem;border:1px solid #d81f3c;border-radius:999px;background:none;color:inherit;text-decoration:none;cursor:pointer}
.share a:hover,.share button:hover{background:rgba(220,36,64,.12)}</style>"""


def share(title, pid=""):
    """pid があれば、その章を開く URL を共有する。"""
    link = URL + (f"#{pid}" if pid else "")
    u, t = quote(link, safe=""), quote(title, safe="")
    to = [
        ("X", f"https://x.com/intent/post?text={t}&url={u}"),
        ("Bluesky", f"https://bsky.app/intent/compose?text={t}%20{u}"),
        ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
        ("LINE", f"https://social-plugins.line.me/lineit/share?url={u}"),
        ("はてなブックマーク", f"https://b.hatena.ne.jp/add?mode=confirm&url={u}"),
    ]
    links = "".join(f'<a href="{html.escape(h)}" target="_blank" rel="noopener noreferrer" aria-label="{n}で共有（新しいタブ）">{n}</a>' for n, h in to)
    copy = f"""<button type="button" onclick="var b=this;navigator.clipboard.writeText('{link}').then(function(){{b.textContent='コピーしました'}},function(){{prompt('このリンクをコピーしてください','{link}')}})">リンクをコピー</button>"""
    return f'{CSS}<div class="share"><b>共有する</b>{links}{copy}</div>'


def ogp(title, text):
    """カードはサイト全体で1種類。章は # で分かれていて、クローラーには届かないため。"""
    e = html.escape
    tags = [("og:type", "website"), ("og:site_name", title), ("og:title", title), ("og:description", text), ("og:url", URL), ("og:locale", "ja_JP"),
            ("og:image", URL + "ogp.png"), ("og:image:width", "1200"), ("og:image:height", "630"), ("og:image:alt", f"赤い水滴と「{title}」の題")]
    return (f'<meta name="description" content="{e(text)}">\n<link rel="canonical" href="{URL}">\n<meta name="twitter:card" content="summary_large_image">\n'
            + "\n".join(f'<meta property="{k}" content="{e(v)}">' for k, v in tags))
