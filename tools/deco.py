"""水滴と背景の飾り。どちらも自作の図形。"""
import urllib.parse

SHAPE = "M12 1.5C12 1.5 3.5 12.6 3.5 19.2a8.5 8.5 0 0 0 17 0C20.5 12.6 12 1.5 12 1.5Z"


def uri(svg):
    return "data:image/svg+xml," + urllib.parse.quote(svg)


def svg(body, box):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>'


GLOSS = '<path d="M8 19.5a4.2 4.2 0 0 0 3.2 4" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.7" stroke-linecap="round"/>'
DROP = f'<svg class="drop" viewBox="0 0 24 29" aria-hidden="true" style="height:.95em;width:auto;margin-right:.3em;vertical-align:-.1em"><path d="{SHAPE}" fill="#dc2440"/>{GLOSS}</svg>'
ICON = f'<link rel="icon" href="{uri(svg(f"""<path d="{SHAPE}" fill="#dc2440"/>{GLOSS}""", "-2.5 0 29 29"))}">'

# ページの右上に薄い光と、大きな水滴の輪郭
MARK = uri(svg(f'<path d="{SHAPE}" fill="#dc2440" fill-opacity=".045" stroke="#dc2440" stroke-opacity=".16" stroke-width=".25"/>', "0 0 24 29"))
PAGE = f"""<style>body {{ background-image:url("{MARK}"),radial-gradient(60rem 30rem at 100% 0,rgba(220,36,64,.13),transparent 70%);
  background-repeat:no-repeat; background-size:19rem auto,100% 40rem; background-position:right -3rem top -4rem,0 0; }}
a.perma {{ margin-right:.3em; text-decoration:none; font-weight:400; opacity:.55; }} a.perma::before {{ content:"#"; }} a.perma:hover,a.perma:focus {{ opacity:1; }} @media print {{ a.perma {{ display:none; }} }}</style>"""

# 目次だけ、上の縁から滴らせる
DRIP = uri(svg('<path d="M0 0H600V7C585 7 580 9 577 13C574 18 566 18 563 13C560 8 545 7 520 7C500 7 497 10 495 24C494 33 483 33 482 24C480 10 474 8 450 7C420 6 405 7 400 13C397 17 390 17 387 13C383 7 360 7 330 7C312 7 309 11 307 30C306 40 294 40 293 30C291 11 287 8 262 7C230 6 215 8 212 17C210 23 201 23 199 17C196 8 180 7 140 7C118 7 116 10 114 21C113 28 103 28 102 21C100 10 92 7 60 7C40 7 20 7 0 7Z" fill="#dc2440"/>', "0 0 600 40"))
HOME = f"""<style>body {{ padding-top:4.2rem !important; background-image:url("{DRIP}"),radial-gradient(60rem 30rem at 100% 0,rgba(220,36,64,.13),transparent 70%);
  background-repeat:repeat-x,no-repeat; background-size:600px 40px,100% 40rem; background-position:0 0,0 0; }}</style>"""
