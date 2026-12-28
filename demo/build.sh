#!/bin/sh
# demo/ の図を wasm にして docs/demo/ に置く。使い方: sh demo/build.sh
# 要るもの: Blood 0.0.23、wasm-ld（BLOOD_WASM_LD で場所を指定）
set -eu
cd "$(dirname "$0")"
sed 's/^namespace shapes$/namespace lock_ui/' shapes/frame.blood > lock/frame.blood   # 橋渡しの関数は共通
sed 's/^namespace shapes$/namespace counter/' shapes/frame.blood > counter/frame.blood

build() {   # build フォルダ パッケージ名 出力先
    out=../../docs/demo/$3
    cd "$1"
    mkdir -p "$out"
    blood pkg fetch
    blood test
    # 配布用ビルドは LLVM 23 の wasm-ld が要る。無い環境でも作れるよう --dev にしている
    blood build "$2" --cdylib --target wasm32-unknown-unknown --dev -o "$out/surface.wasm"
    python3 ../strip_names.py "$out/surface.wasm"   # 関数名の番号が、秘密情報の検査で鍵と間違われるため
    cp web/* "$out/"
    cd ..
}

build shapes shapes shapes
build lock lock_ui lock
build counter counter counter
# 英語版。図形の図は画面に日本語が無いので、説明だけを替えた en.html を同じフォルダに置く
sed -f en.sed shapes/web/index.html > ../docs/demo/shapes/en.html
for d in lock counter; do
    mkdir -p "en-$d/web"
    cp "$d"/*.blood "$d/package.lock" "en-$d/"
    sed -f en.sed "$d/main.blood" > "en-$d/main.blood"
    sed -f en.sed -e 's|"../shapes/|"../../shapes/|' "$d/web/index.html" > "en-$d/web/index.html"
    if grep -v '^ *//' "en-$d/main.blood" "en-$d/web/index.html" | LC_ALL=C grep -q "$(printf '\343[\201-\203]')"; then echo "en-$d: 訳していない日本語がある（en.sed に足す）" >&2; exit 1; fi
done
build en-lock lock_ui en/lock
build en-counter counter en/counter
# JavaScript と WGSL は docs/demo/shapes/ のものを使う。ライセンス表示は、wasm と同じフォルダにも置く
for d in lock counter en/lock en/counter; do cp shapes/web/*.txt shapes/web/*.md "../docs/demo/$d/"; done
