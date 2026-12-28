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

全ページと検索が入った `blood-all.html` ができます。ブラウザで開くだけで読めます。サーバーは要りません（「struct・enum・match」と「pkg/ui の解説」の触れる図だけは、公開先から読み込むので通信が要ります）。

## 公開

同じものが `docs/index.html` にもできます。GitHub の Settings → Pages で、`main` ブランチの `/docs` を選ぶと、ウェブで公開されます。直したらビルドして、`docs/` も一緒にコミットします。

## 触れる図（wasm）

「struct・enum・match」の図は `demo/shapes/`、「pkg/ui の解説」のカウンターは `demo/counter/`、鍵の図は `demo/lock/` の Blood のコードを wasm にしたものです。直したら `sh demo/build.sh` で `docs/demo/` を作り直します。wasm をビルドしてデバッグ用の関数名を取り除き、`demo/shapes/web/` のファイル（Blood v0.0.23 の JavaScript と WGSL、`index.html`、ライセンス表示）を写します。カウンターと鍵の図は、JavaScript を図形の図と共有しています。Blood 0.0.23 と `wasm-ld`（`BLOOD_WASM_LD` で場所を指定）が要ります。
記事は公開先の図を読み込むので、手元の変更は公開するまで記事に出ません。

## ライセンス

コードは MIT License です。記事の文章、図、画像は対象外です。範囲と、Blood に由来する部分は [LICENSE](LICENSE) にあります。

## 直すとき

1. `blood-*.html`、`blood-tutorial.md`、`lock-statechart.html` を直す。`blood-all.html` は毎回作り直されるので、直接は直さない。
2. HTML にコードを足したら、`python tools/highlight.py ファイル名` で色を付ける。
3. ページを増やしたら、`tools/bundle.json` に登録し、`tools/home.py` の `ART` に目次用の絵を足す。
4. 各章の冒頭の概要文は、`tools/bundle.json` の `about` に HTML として書く。まとめた版にだけ入り、章ごとの HTML には出ない。
5. ビルドする。

## 中身

| 場所 | 内容 |
|---|---|
| `blood-*.html` など | 各ページの原稿 |
| `tools/build.py` | まとめて1枚にする |
| `tools/home.py` | 目次の絵と読む順番 |
| `tools/search.js` | 検索 |
| `tools/deco.py` | 水滴と背景の飾り |
| `demo/` | 触れる図のコード |
| `docs/` | GitHub Pages で公開するもの。ビルドで作られる |
| `lock/` | 鍵のモデル。「鍵のステートチャート」のもとになったコード。`cd lock && blood run` で動く |
