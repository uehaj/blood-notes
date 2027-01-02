# Blood ノート

English version: https://uehaj.github.io/blood-notes/en/

プログラミング言語 Blood 0.0.23 と 0.0.30 を試しながら書いた学習ノートです。日本語が原本で、英語版は AI による翻訳です。
個人の試用メモなので、網羅性と正確さの保証はありません。

## ビルド

Python 3 が要ります。

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python tools/build.py
```

全ページと検索が入った `blood-all.html`（日本語）と `blood-all-en.html`（英語）ができます。ブラウザで開くだけで読めます。サーバーは要りません（「struct・enum・match」「pkg/ui の解説」「モデル検査」の触れる図だけは、公開先から読み込むので通信が要ります）。

## 公開

同じものが `docs/app.html` と `docs/en/app.html` にもできます。`docs/index.html` と `docs/en/index.html` は、SNS のカード用のタグを持つ小さな入り口で、開くと本体へ移ります（本体は約1.5MB あり、X がカードを出さなかったため）。章ごとの共有用ページは `docs/s/` です。日本語版は、ブラウザの第1言語が日本語でなければ英語版へ移ります。読者が上部のリンクで選んだ言語は、ブラウザが覚えます。GitHub の Settings → Pages で、`main` ブランチの `/docs` を選ぶと、ウェブで公開されます。直したらビルドして、`docs/` も一緒にコミットします。

公開サイトでは、開かれた章と「いいね」を GoatCounter（https://uehaj.goatcounter.com ）で数えます。「いいね」は `like/blood-notes/章の名前` のイベントです。目次の「いいね」の数と訪問数の合計を新しくするには、ビルドしてから `python3 tools/views.py` を動かし、もう一度ビルドします（章の一覧は、ビルドが作る `tools/ids.json` から読みます）。前に読めたページの数が減ったり読めなくなったりすると、理由を出して止まり、前の数と取得日のまま残ります。そのまま公開できます。記録のないページは、合計に入りません。公開する `tools/views.json` は2つの合計と日付だけで、比べるためのページごとの数は `workdir/`（Git の対象外）に控えます。この集計は GoatCounter の公開カウンター（「訪問者カウントの追加を許可」。もとはオフ）を使います。オンの間は、同じ GoatCounter で数えるほかのサイトも含めて、ページごと、全体、期間ごとの訪問数を、だれでも読めます。`tools/build.py` の `HIT` が送り、手元の `blood-all*.html` には入りません。自分の閲覧を除くには、そのブラウザで一度 https://uehaj.github.io/blood-notes/#nocount を開きます（`#count` で戻ります）。

## 触れる図（wasm）

「struct・enum・match」の図は `demo/shapes/`、「pkg/ui の解説」のカウンターは `demo/counter/`、「pkg/ui の解説」と「モデル検査」の鍵の図は `demo/lock/` の Blood のコードを wasm にしたものです。直したら `sh demo/build.sh` で `docs/demo/` を作り直します。wasm をビルドし（デバッグ用の関数名が残っていれば取り除き）、`demo/shapes/web/` のファイル（Blood v0.0.30 の JavaScript と WGSL、`index.html`、ライセンス表示）を写します。カウンターと鍵の図は、JavaScript を図形の図と共有しています。英語版の図（`docs/demo/en/` と `docs/demo/shapes/en.html`）は、画面の文字を `demo/en.sed` で置き換えて、同じコマンドで作ります。Blood 0.0.30 と `wasm-ld`（`BLOOD_WASM_LD` で場所を指定。LLVM 20 のもので確かめました）が要ります。
記事は公開先の図を読み込むので、手元の変更は公開するまで記事に出ません。

## ライセンス

コードは MIT License です。記事の文章、図、画像は対象外です。範囲と、Blood に由来する部分は [LICENSE](LICENSE) にあります。

## 直すとき

1. `blood-*.html`、`blood-tutorial.md`、`lock-statechart.html` を直す。`blood-all.html` は毎回作り直されるので、直接は直さない。
2. HTML にコードを足したら、`python tools/highlight.py ファイル名` で色を付ける。
3. ページを増やしたら、`tools/bundle.json` に登録し、`tools/home.py` の `ART` に目次用の絵を足す。
4. 節（`h2`）とコラム（`<aside class="col">`）には、中身を表す英語の `id` を付ける。Markdown では `## 見出し {#id}` と書く。`#章/id` がそのままリンクになるので、共有した後は変えない。`id` が無いときや、日英で違うときは、ビルドが止まる。
5. 各章の冒頭の概要文は、`tools/bundle.json` の `about` に HTML として書く。まとめた版にだけ入り、章ごとの HTML には出ない。
6. 英語版も直す。`en/` の同じ名前のファイルと、`tools/bundle.en.json` の `label`・`desc`・`about` が対応する。目次と外枠の文言は `tools/en.py`、図の文言は `demo/en.sed` にある。
7. コードを直したときと、Blood の版を上げたときは、`python3 tools/check_code.py` で掲載コードを確かめる（約1分）。`test` のあるコードは動かし、`main` だけのコードは型などの検査だけをして、前回の結果（`tools/check_code.json`。いまは 0.0.30 のもの）と違うものだけを出す。どちらも無い断片は対象外。版を指定するときは `BLOOD_TOOLCHAIN=local python3 tools/check_code.py ~/.blood/toolchains/v0.0.30/blood` とする。違いが正しければ `--update` で書き直す。
   - `check_code.json` にあるのは、わざとエラーにした例と、そのエラーの名前。`pkg/ui` と `pkg/tui` の例は、記事に載せた `package.blood` をそのまま使って確かめる。記事で省いた定義は、`check_code.py` の `EXTRA` に補ってある。
8. ビルドする。

## 中身

| 場所 | 内容 |
|---|---|
| `blood-*.html` など | 各ページの原稿 |
| `en/` | 各ページの英語版の原稿 |
| `tools/build.py` | まとめて1枚にする（日本語版と英語版） |
| `tools/home.py` | 目次の絵と読む順番 |
| `tools/search.js` | 検索 |
| `tools/deco.py` | 水滴と背景の飾り |
| `tools/check_code.py` | 掲載コードのうち、`test` か `main` のあるものを確かめる |
| `demo/` | 触れる図のコード |
| `docs/` | GitHub Pages で公開するもの。ビルドで作られる |
| `lock/` | 鍵のモデル。「モデル検査」の章のもとになったコード。`cd lock && blood run` で動く |
