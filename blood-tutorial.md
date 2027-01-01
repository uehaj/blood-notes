# チュートリアル：家計簿を集計する

題材は、家計簿の集計です。文法は、必要になった所で紹介します。
何かのプログラミング言語を使ったことがあれば、Rust の知識は要りません。

Blood 0.0.23 と 0.0.30（macOS arm64）で動作を確かめました。Blood は正式版より前の段階なので、別の版では動かないことがあります。

## 作るもの {#goal}

分類と金額を並べたファイルを読み、分類ごとの合計を出します。

```text
food,800
book,1500
food,200
```

```text
food: 1000
book: 1500
```

作る順番は、次の3段階です。

1. 1行を、分類と金額に分ける
2. 分類ごとに足す
3. ファイルを読んで、表示する

## 1. プロジェクトを作って動かす {#create}

```bash
export PATH="$HOME/.blood/bin:$PATH"
blood new kakeibo
cd kakeibo
blood run
```

`hello from kakeibo` と表示されます。中身は `main.blood` にあります。

普段使うコマンドは4つです。

| コマンド | すること |
|---|---|
| `blood test` | テストを動かす。書いている間は、主にこれ |
| `blood run` | プログラムを動かす |
| `blood check` | 型や借用の間違いを、全体で調べる |
| `blood lint` | 書き方の問題を指摘する |

## 2. 1行を分ける {#split-line}

`main.blood` の中身を全部消し、次に置き換えます。

```blood
namespace kakeibo

@derive(Copy, Eq, Show)
pub enum BadLine {
    NoComma { line: u64 }
    BadAmount { line: u64 }
    TooBig { line: u64 }
}

pub struct Entry {
    pub category: str
    pub amount: u64
}

pub fn parse_line(text: str, line: u64) -> Entry fails { BadLine } {
    let kv = text.split_once(",") catch {
        std.NotFound {} => { fail BadLine.NoComma { line } }
    }
    let amount = std.num.parse_u64(kv.after.trim()) catch {
        std.Malformed { .. } | std.Overflow {} => { fail BadLine.BadAmount { line } }
    }
    Entry { category: kv.before.trim(), amount }
}

test "1行を分ける" {
    let e = parse_line("food, 200", 1)?
    assert e.category == "food"
    assert e.amount == 200
}

test "書き間違いを知らせる" {
    assert (try parse_line("book", 2)).err() == .Some(.NoComma(2))
    assert (try parse_line("food,abc", 3)).err() == .Some(.BadAmount(3))
}
```

`blood test` で、2つのテストが通ります。上から順に見ます。

- **`namespace`**：このファイルの名前の置き場所です。`import` はなく、ほかの機能は `std.num.parse_u64` のように全部の名前で呼びます。
- **`enum BadLine`**：「どれか1つ」を表す型です。ここでは、困った行の種類を3つ用意し、行番号を持たせます。
- **`struct Entry`**：「全部まとめて」を表す型です。分類と金額の組です。
- **`fails { BadLine }`**：この関数は `BadLine` という失敗をすることがある、という宣言です。
- **`catch`**：失敗を受け止めます。`split_once` は「カンマがない」としか言わないので、行番号を付けた `BadLine` に直して伝え直します。
- **`@derive(Copy, Eq, Show)`**：複製、`==` での比較、文字列への埋め込みを使えるようにします。
- **最後の行**：`return` を書かなくても、最後の式が戻り値になります。

`text` は借りて見ているだけですが、`.trim()` は前後の空白を除いた新しい文字列を作ります。だから、そのまま `Entry` に入れて残せます。除くのは半角の空白やタブで、全角の空白は残ります。「食費」と「食費　」は別の分類になります。

テストの `(try …).err()` は、失敗を値として受け取り、その中身を取り出します。`.Some(…)` は「値がある」という印です。`.NoComma(2)` は、`BadLine.NoComma` の `BadLine` を省いた書き方です。型が分かる場所では、`.` から書けます。

## 3. 分類ごとに足す {#sum-by-category}

最初の `test` の前に、次の2つの関数を足します。

```blood
pub fn totals(text: str) -> Map<str, u64> fails { BadLine } {
    let sums: Map<str, u64> = Map.new()
    let line: u64 = 0
    for raw in text.lines() {
        line += 1
        if raw.trim().is_empty() { continue }
        let e = parse_line(raw, line)?
        let old = sums.lookup(e.category) ?? 0
        let sum = std.u64.checked_add(old, e.amount) catch {
            std.Overflow {} => { fail BadLine.TooBig { line } }
        }
        sums.insert(e.category.clone(), sum)
    }
    sums
}

pub fn report(sums: Map<str, u64>) -> str {
    let out = ""
    sums.for_each { category, amount => out.push("$category: $amount\n") }
    out
}
```

ファイルの最後に、テストも足します。

```blood
test "分類ごとに足す" {
    let sums = totals("food,800\nbook,1500\n\nfood, 200\n")?
    assert report(sums) == "food: 1000\nbook: 1500\n"
}

test "合計が大きすぎる" {
    let text = "food,18446744073709551615\nfood,1\n"
    assert (try totals(text)).err() == .Some(.TooBig(2))
}
```

- **`Map<str, u64>`**：名前で値を引く入れ物です。分類から合計を引きます。
- **`let`**：変数を作ります。後から書き換えられるので、`line += 1` がそのまま通ります。
- **`parse_line(raw, line)?`**：失敗したら、ここで抜けて、そのまま上に伝えます。だから `totals` にも `fails { BadLine }` が要ります。
- **`lookup(…) ?? 0`**：なければ0を使います。
- **`checked_add`**：桁があふれたら失敗を返す足し算です。`+` だと、あふれたときにプログラムが止まり、行番号を出せません。
- **`.clone()`**：複製です。`e.category` を `sums` に入れて残すために、自分の分を作ります。
- **`{ category, amount => … }`**：クロージャ（その場で書く関数）です。`for_each` が、1組ごとに呼びます。
- **`"$category: $amount\n"`**：文字列に変数を埋め込みます。

`let line: u64 = 0` に型を書いたのは、外すとエラーになったからです。多くの場所では省けるので、エラーが出た所にだけ足します。

## 4. ファイルを読んで、表示する {#read-file}

最初の `test` の前に、`main` を足します。

```blood
pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.is_empty() {
        std.sys.Stdio.eprintln("usage: kakeibo FILE")
        return 2
    }
    try {
        let text = std.sys.Fs.read_text(args[0])?
        std.sys.Stdio.write_out(report(totals(text)?))?
        0
    } catch {
        std.sys.IoError { path, .. } => {
            std.sys.Stdio.eprintln("cannot read or write: $path")
            1
        },
        std.Malformed { .. } => {
            std.sys.Stdio.eprintln("not UTF-8 text")
            1
        },
        BadLine.NoComma(line) => {
            std.sys.Stdio.eprintln("line $line: write category,amount")
            1
        },
        BadLine.BadAmount(line) => {
            std.sys.Stdio.eprintln("line $line: amount must be a whole number, 0 to 18446744073709551615")
            1
        },
        BadLine.TooBig(line) => {
            std.sys.Stdio.eprintln("line $line: total is too big")
            1
        },
    }
}
```

- **`needs { … }`**：外の世界に触る機能の宣言です。引数（`Env`）、ファイル（`Fs`）、画面（`Stdio`）を使います。書き忘れるとエラーになります。
- **`try { … } catch { … }`**：起こりうる失敗を、種類ごとに受け止めます。1つでも漏らすとエラーです。
- **`-> u8`**：プログラムの終了コードです。0が成功です。

`needs` があるのは `main` だけです。`parse_line`、`totals`、`report` は外に触らないので、文字列を渡すだけでテストできました。

## 5. 動かす {#run}

```bash
printf 'food,800\nbook,1500\nfood,200\n' > data.csv
blood run -- data.csv
```

```text
food: 1000
book: 1500
```

`--` より後ろが、プログラムに渡す引数です。書き間違いがあると、行番号が出ます。

```bash
printf 'food,800\nbook\n' > bad.csv
blood run -- bad.csv
```

```text
line 2: write category,amount
```

配るための実行ファイルも作れます。

```bash
blood build -o kakeibo
./kakeibo data.csv
```

## 6. 練習問題 {#exercises}

1. 合計の大きい順に並べる `ranked` を書く。`Vec` の `sort_by` を使います。
2. 1件の金額に、100万円までの上限を付ける。`pub type Amount = u64 where self <= 1000000` という条件つきの型（[refinement 型](blood-refinement.html)）を作り、超えた行を `BadLine` の新しい選択肢で知らせます。
3. 引数がないときに、使い方を出す代わりに、標準入力から読む。`std.sys.Stdio.read_all_bytes` が使えます。

1の解答例です。

```blood
pub fn ranked(sums: Map<str, u64>) -> Vec<Entry> {
    let rows: Vec<Entry> = []
    sums.for_each { category, amount => rows.push(Entry { category: category.clone(), amount }) }
    rows.sort_by { a, b => b.amount.cmp(a.amount) }
    rows
}
```

## 7. つまずきやすい点 {#pitfalls}

- **テストの名前**：同じ場所にある関数や型と同じ名前にすると、ぶつかってエラーになります。「分類ごとに足す」のように、動作で付けます。
- **コメント**：`//` と `///` だけです。`/* */` は使えません。
- **文字列をつなぐ**：`+` は使えません。埋め込みか `push` を使います。
- **番号で取り出す**：`xs[i]` は、範囲の外だと停止します。ないかもしれないときは `xs.get_cloned(i)` を使います。

## 次に読むもの {#next}

| ここで使ったもの | 詳しいページ |
|---|---|
| `struct`、`enum` | [struct・enum・match](blood-shapes.html) |
| `Map`、`Vec` | [Vec・Map・Set](blood-containers.html) |
| `.clone()`、借りる | [借りる、あげる](blood-borrow.html) |
| `fails`、`?`、`??`、`catch` | [失敗の扱い](blood-failures.html) |
| `needs` | [型付きエフェクト](blood-effects.html) |
| `test` | [テストの書き方と技法](blood-testing.html) |

手元の Blood には、オフラインで読める解説も付いています。`blood guide list` で一覧が出ます。動く例は `~/.blood/default/share/skill/examples/` にあります。この章の `totals`、`ranked`、`report` の組み立ては、その中の [top3.blood](https://github.com/anomalyco/blood/blob/v0.0.23/skills/blood/examples/top3.blood)（MIT License）に近い形です。
