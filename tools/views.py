#!/usr/bin/env python3
"""views.json（目次に出す、各ページの訪問数と「いいね」の合計）を作り直す。公開の前に動かし、続けて build.py を動かす。Rattle ノートの tools/views.py から移した。
GoatCounter の「訪問者カウントの追加を許可」で読める数を、日英の全ページぶん足す。前に読めたページが1つでも読めないか減っていたら、前の数のまま残す。
公開する views.json には合計と日付だけを入れ、比べるためのページごとの数は workdir/（Git の対象外）に控える。"""
import json, re, subprocess, sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
OUT, MEMO, DROP = HERE / "views.json", HERE.parent / "workdir" / "views-pages.json", str.maketrans("", "", " ,.\t\xa0")  # 桁の区切りを除く
ids = ["home", *json.loads((HERE / "ids.json").read_text(encoding="utf-8"))]
paths = [f"/blood-notes/{en}s/{i}.html" for en in ("", "en/") for i in ids] + [f"like/blood-notes/{i}" for i in ids]  # build.py の HIT が送る名前。「いいね」は日英で共通
urls = [f"https://uehaj.goatcounter.com/counter/{quote(p, safe='')}.json" for p in paths]
# 1本の接続で順に読む。続けて読みすぎないように、間を空ける
r = subprocess.run(["curl", "-sS", "-m", "20", "--rate", "3/s", "-w", "\\n%{http_code} END\\n", *urls], text=True, stdout=subprocess.PIPE)
got = re.findall(r"(.*?)\n(\d{3}) END\n", r.stdout, re.S)
try:
    codes = {c for _, c in got}
    if r.returncode or len(got) != len(urls) or "200" not in codes or not codes <= {"200", "404"}:
        raise ValueError(f"curl {r.returncode}、{len(got)}/{len(urls)} ページ、{sorted(codes)}")
    # 404 は、その名前の記録がないページ。控えずにおき、前に読めていたページなら下で止める
    now = {p: int(re.fullmatch(r"\d[\d\s,.]*", json.loads(b)["count"])[0].translate(DROP)) for p, (b, c) in zip(paths, got) if c == "200"}
    old = json.loads(MEMO.read_text(encoding="utf-8")) if MEMO.exists() else {}
    last = json.loads(OUT.read_text(encoding="utf-8"))["total"] if OUT.exists() else 0
    if bad := [f"{p}: {n} → {now.get(p, '記録なし')}" for p, n in old.items() if now.get(p, -1) < n]:
        raise ValueError(f"前より減ったページがある。わざと消した章なら、{MEMO} からその行を消す。" + "、".join(bad))
    likes = sum(n for p, n in now.items() if p.startswith("like/"))
    total = sum(now.values()) - likes
    if not old and total < last:  # 控えの無い機械では、合計だけを比べる
        raise ValueError(f"合計が {last} から {total} に減った")
except (ValueError, KeyError, TypeError) as e:
    sys.exit(f"注意: 訪問数を新しくできませんでした（{e}）。前の数のままにします。")
MEMO.parent.mkdir(exist_ok=True)
MEMO.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
OUT.write_text(json.dumps({"total": total, "likes": likes, "when": date.today().isoformat()}) + "\n", encoding="utf-8")
print(f"訪問数の合計 {total}、いいね {likes}（記録のあるページ {len(now)}/{len(paths)}）")
