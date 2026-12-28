# Blood ノート

プログラミング言語 Blood 0.0.23 を試しながら書いた、日本語の学習ノートです。
個人の試用メモなので、網羅性と正確さの保証はありません。

## ビルド

Python 3 が要ります。

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python tools/build.py
```

全ページと検索が入った `blood-all.html` ができます。ブラウザで開くだけで読めます。サーバーは要りません。

## 公開

同じものが `docs/index.html` にもできます。GitHub の Settings → Pages で、`main` ブランチの `/docs` を選ぶと、ウェブで公開されます。直したらビルドして、`docs/` も一緒にコミットします。

## 直すとき

1. `blood-*.html`、`blood-tutorial.md`、`lock-statechart.html` を直す。`blood-all.html` は毎回作り直されるので、直接は直さない。
2. HTML にコードを足したら、`python tools/highlight.py ファイル名` で色を付ける。
3. ページを増やしたら、`tools/bundle.json` に登録し、`tools/home.py` の `ART` に目次用の絵を足す。
4. ビルドする。

## 中身

| 場所 | 内容 |
|---|---|
| `blood-*.html` など | 各ページの原稿 |
| `tools/build.py` | まとめて1枚にする |
| `tools/home.py` | 目次の絵と読む順番 |
| `tools/search.js` | 検索 |
| `docs/` | GitHub Pages で公開するもの。ビルドで作られる |
| `lock/` | 鍵のモデル。「鍵のステートチャート」のもとになったコード。`cd lock && blood run` で動く |
