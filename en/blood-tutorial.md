# Tutorial: Totaling a household ledger

The subject is totaling a household ledger. We'll introduce syntax as it's needed.
If you've used any programming language before, you don't need to know Rust.

Tested with Blood 0.0.23 and 0.0.30 (macOS arm64). Blood is still pre-release, so this may not work on other versions.

## What we'll build {#goal}

Read a file listing categories and amounts, and print the total for each category.

```text
food,800
book,1500
food,200
```

```text
food: 1000
book: 1500
```

We'll build it in three stages:

1. Split one line into a category and an amount
2. Add up amounts by category
3. Read the file and print the result

## 1. Create and run a project {#create}

```bash
export PATH="$HOME/.blood/bin:$PATH"
blood new kakeibo
cd kakeibo
blood run
```

`hello from kakeibo` is printed. The code is in `main.blood`.

There are four commands you'll use often.

| Command | What it does |
|---|---|
| `blood test` | Run tests. Mostly what you use while writing code |
| `blood run` | Run the program |
| `blood check` | Check the whole project for type and borrow errors |
| `blood lint` | Point out style issues |

## 2. Split one line {#split-line}

Delete everything in `main.blood` and replace it with this:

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

test "split one line" {
    let e = parse_line("food, 200", 1)?
    assert e.category == "food"
    assert e.amount == 200
}

test "flag a mistyped line" {
    assert (try parse_line("book", 2)).err() == .Some(.NoComma(2))
    assert (try parse_line("food,abc", 3)).err() == .Some(.BadAmount(3))
}
```

`blood test` passes both tests. Let's go through them from the top.

- **`namespace`**: where this file's names live. There's no `import`; other features are called by their full name, like `std.num.parse_u64`.
- **`enum BadLine`**: a type for "one of these". Here we define three kinds of problem lines, each carrying a line number.
- **`struct Entry`**: a type for "all of these together". A pair of a category and an amount.
- **`fails { BadLine }`**: declares that this function can fail with a `BadLine`.
- **`catch`**: catches a failure. `split_once` only says "no comma", so we turn that into a `BadLine` with a line number and re-raise it.
- **`@derive(Copy, Eq, Show)`**: enables copying, comparison with `==`, and embedding in strings.
- **The last line**: the last expression is the return value, even without writing `return`.

`text` is only borrowed for reading, but `.trim()` creates a new string with the leading and trailing whitespace removed. So you can put it straight into `Entry` and keep it. It trims ordinary (half-width) whitespace such as spaces and tabs, but full-width spaces stay. "食費" (food expenses) and "食費　" (food expenses with a trailing full-width space) end up as different categories.

In the test, `(try …).err()` receives the failure as a value and extracts its contents. `.Some(…)` marks "there is a value". `.NoComma(2)` is shorthand for `BadLine.NoComma` with the `BadLine` part dropped. Wherever the type is known, you can start with `.`.

## 3. Add up amounts by category {#sum-by-category}

Add these two functions before the first `test`.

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

Add tests at the end of the file too.

```blood
test "add amounts by category" {
    let sums = totals("food,800\nbook,1500\n\nfood, 200\n")?
    assert report(sums) == "food: 1000\nbook: 1500\n"
}

test "total is too big" {
    let text = "food,18446744073709551615\nfood,1\n"
    assert (try totals(text)).err() == .Some(.TooBig(2))
}
```

- **`Map<str, u64>`**: a container that lets you look up a value by name. We look up totals by category.
- **`let`**: creates a variable. It can be reassigned later, so `line += 1` just works.
- **`parse_line(raw, line)?`**: if it fails, this returns right here and passes the failure up unchanged. That's why `totals` also needs `fails { BadLine }`.
- **`lookup(…) ?? 0`**: uses 0 when there's no entry.
- **`checked_add`**: addition that returns a failure on overflow. With `+`, overflow would stop the program, and we couldn't report a line number.
- **`.clone()`**: makes a copy. We make our own copy of `e.category` so we can put it into `sums` and keep it.
- **`{ category, amount => … }`**: a closure (a function written inline). `for_each` calls it once per pair.
- **`"$category: $amount\n"`**: embeds variables in a string.

We wrote the type on `let line: u64 = 0` because leaving it out caused an error. Most places let you omit it, so only add it where you get an error.

## 4. Read the file and print the result {#read-file}

Add `main` before the first `test`.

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

- **`needs { … }`**: declares the features this function uses to touch the outside world. Here we use arguments (`Env`), files (`Fs`), and the screen (`Stdio`). Forgetting this is an error.
- **`try { … } catch { … }`**: catches each possible failure by kind. Missing even one is an error.
- **`-> u8`**: the program's exit code. 0 means success.

`needs` only appears on `main`. `parse_line`, `totals`, and `report` don't touch the outside world, so we could test them by just passing in strings.

## 5. Run it {#run}

```bash
printf 'food,800\nbook,1500\nfood,200\n' > data.csv
blood run -- data.csv
```

```text
food: 1000
book: 1500
```

Everything after `--` is an argument passed to the program. A mistyped line shows its line number.

```bash
printf 'food,800\nbook\n' > bad.csv
blood run -- bad.csv
```

```text
line 2: write category,amount
```

You can also build an executable to distribute.

```bash
blood build -o kakeibo
./kakeibo data.csv
```

## 6. Exercises {#exercises}

1. Write `ranked`, which sorts totals from largest to smallest. Use `Vec`'s `sort_by`.
2. Cap each amount at 1,000,000 yen. Create a type with a condition — a [refinement type](blood-refinement.html) — `pub type Amount = u64 where self <= 1000000`, and flag lines that exceed it with a new `BadLine` variant.
3. When there are no arguments, read from standard input instead of printing usage. You can use `std.sys.Stdio.read_all_bytes`.

Here's a sample answer for 1.

```blood
pub fn ranked(sums: Map<str, u64>) -> Vec<Entry> {
    let rows: Vec<Entry> = []
    sums.for_each { category, amount => rows.push(Entry { category: category.clone(), amount }) }
    rows.sort_by { a, b => b.amount.cmp(a.amount) }
    rows
}
```

## 7. Common pitfalls {#pitfalls}

- **Test names**: using the same name as a function or type in the same scope collides and causes an error. Name tests after what they do, like "add amounts by category".
- **Comments**: only `//` and `///`. `/* */` isn't available.
- **Joining strings**: `+` doesn't work. Use interpolation or `push`.
- **Indexing**: `xs[i]` stops the program if it's out of range. Use `xs.get_cloned(i)` when it might not be there.

## What to read next {#next}

| What we used here | More detail |
|---|---|
| `struct`, `enum` | [struct, enum, and match](blood-shapes.html) |
| `Map`, `Vec` | [Vec, Map, and Set](blood-containers.html) |
| `.clone()`, borrowing | [Borrowing and moving](blood-borrow.html) |
| `fails`, `?`, `??`, `catch` | [Handling failure](blood-failures.html) |
| `needs` | [Typed effects](blood-effects.html) |
| `test` | [Writing tests and testing techniques](blood-testing.html) |

The Blood installation I used also came with offline docs. `blood guide list` shows the index. Working examples live in `~/.blood/default/share/skill/examples/`. This chapter's structure for `totals`, `ranked`, and `report` closely follows [top3.blood](https://github.com/anomalyco/blood/blob/v0.0.23/skills/blood/examples/top3.blood) (MIT License) from that directory.
