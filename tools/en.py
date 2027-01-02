"""英語版の文言。目次と外枠で使う。各章の原稿は en/、章の一覧は bundle.en.json。"""

UI = {
    "目次": "Contents", "文書の選択": "Choose a page", "検索": "Search", "ノートを検索": "Search the notes", "記事": "Pages",
    "目次へ": "Back to contents", "個人の試用ノートです。網羅性、正確さの保証はありません": "Personal notes. Not guaranteed to be complete or correct",
    "'件'": "(found.length === 1 ? ' result' : ' results')", "(s.head ? '：'": "(s.head ? ': '", "（40件まで表示）": " (showing the first 40)", "見つかりません": "No results",
    "キー操作": "Keyboard shortcuts", '"ctrl"> か ': '"ctrl"> or ', "次のページ": "Next page", "前のページ": "Previous page", "次の見出し": "Next heading", "前の見出し": "Previous heading",
    "この一覧を開く、閉じる": "Open or close this list", "閉じる": "Close", "日本語入力がオンだと、文字だけのキーは効かないことがあります。": "Letter keys may not work while an input method (IME) is on.",
}

LEAD = {
    "Get something running": "Build one small command",
    "Make values and types": "How to represent data",
    "Owners and borrowing": "Who does a value belong to?",
    "Failures and the outside world": "When things don't go as planned",
    "Find mistakes": "How much can you learn before running it?",
    "Build a screen": "Desktop windows, browsers, and terminals",
    "Coming from other languages": "How it differs from what you know",
    "Quick reference": "Look things up when stuck",
    "Summary": "My impressions, and what isn't here yet",
}

ROUTES = [
    ("New to Blood", ["tutorial", "shapes", "borrow"]),
    ("I know Rust", ["args", "missing", "effects"]),
    ("I want fewer mistakes", ["refinement", "contracts", "testing"]),
    ("I'm stuck on an error", ["errors"]),
]

REPO = "Source and code on GitHub"

INTRO = """<section class="intro">
<p><b>Blood is a general-purpose programming language that compiles to native code and WebAssembly.</b> According to its official description, it uses no garbage collector and aims to keep memory safe by checking the owner of each value at compile time (its developers state that the checks in 0.0.30 still have gaps). The syntax looks a lot like Rust, but it has been refined so that code reads more plainly. For example, you pass an argument that is only read without writing <code>&amp;</code>. It brings in a range of ideas, such as typed effects, refinement types, and model checking with temporal logic (in an official package).</p>
<p class="past"><b>Background: </b>Anomaly, the developer of <a href="https://github.com/anomalyco/opencode">OpenCode</a>, <a href="https://github.com/anomalyco/blood">released it</a> in December 2026. It has not reached 1.0, and the syntax may change.</p>
<p class="past"><b>Sister site: </b><a href="https://uehaj.github.io/rattle-notes/">Rattle notes</a> (in Japanese, coming soon)</p>
</section>"""
