#!/usr/bin/env python3
"""likes.json（目次に出す「いいね」の合計）を作り直す。ビルドしてから動かし、もう一度ビルドする。
GoatCounter の「訪問者カウントの追加を許可」で読める数を、全ページぶん足す。前に読めたページが1つでも読めないか減っていたら、前の数のまま残す。
公開する likes.json には合計だけを入れ、比べるためのページごとの数は workdir/（Git の対象外）に控える。"""
import json, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
OUT, MEMO, DROP = HERE / "likes.json", HERE.parent / "workdir" / "likes-pages.json", str.maketrans("", "", " ,.\t\xa0")  # 桁の区切りを除く
ids = ["home", *json.loads((HERE / "ids.json").read_text(encoding="utf-8"))]  # build.py の HIT の liker が送る名前。日英で共通
urls = [f"https://uehaj.goatcounter.com/counter/{quote(f'like/blood-notes/{i}', safe='')}.json" for i in ids]
# 1本の接続で順に読む。続けて読みすぎないように、間を空ける
r = subprocess.run(["curl", "-sS", "-m", "20", "--rate", "3/s", "-w", "\\n%{http_code} END\\n", *urls], text=True, stdout=subprocess.PIPE)
got = re.findall(r"(.*?)\n(\d{3}) END\n", r.stdout, re.S)
try:
    codes = {c for _, c in got}
    if r.returncode or len(got) != len(urls) or not codes <= {"200", "404"}:
        raise ValueError(f"curl {r.returncode}、{len(got)}/{len(urls)} ページ、{sorted(codes)}")
    # 404 は、まだ押されていないページ。控えずにおき、前に読めていたページなら下で止める
    now = {i: int(re.fullmatch(r"\d[\d\s,.]*", json.loads(b)["count"])[0].translate(DROP)) for i, (b, c) in zip(ids, got) if c == "200"}
    old = json.loads(MEMO.read_text(encoding="utf-8")) if MEMO.exists() else {}
    last = json.loads(OUT.read_text(encoding="utf-8"))["likes"] if OUT.exists() else 0
    likes = sum(now.values())
    if bad := [f"{i}: {n} → {now.get(i, '記録なし')}" for i, n in old.items() if now.get(i, -1) < n]:
        raise ValueError(f"前より減ったページがある。わざと消した章なら、{MEMO} からその行を消す。" + "、".join(bad))
    if not old and likes < last:  # 控えの無い機械では、合計だけを比べる
        raise ValueError(f"合計が {last} から {likes} に減った")
except (ValueError, KeyError, TypeError) as e:
    sys.exit(f"注意: 「いいね」の数を新しくできませんでした（{e}）。前の数のままにします。")
MEMO.parent.mkdir(exist_ok=True)
MEMO.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
OUT.write_text(json.dumps({"likes": likes}) + "\n", encoding="utf-8")
print(f"いいね {likes}（押されたページ {len(now)}/{len(ids)}）")
