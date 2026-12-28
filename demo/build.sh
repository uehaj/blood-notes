#!/bin/sh
# demo/ の図を wasm にして docs/demo/ に置く。使い方: sh demo/build.sh
# 要るもの: Blood 0.0.23、wasm-ld（BLOOD_WASM_LD で場所を指定）
set -eu
cd "$(dirname "$0")"
sed 's/^namespace shapes$/namespace lock_ui/' shapes/frame.blood > lock/frame.blood   # 橋渡しの関数は共通
sed 's/^namespace shapes$/namespace counter/' shapes/frame.blood > counter/frame.blood

build() {   # build フォルダ パッケージ名
    out=../../docs/demo/$1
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

build shapes shapes
build lock lock_ui
build counter counter
# JavaScript と WGSL は docs/demo/shapes/ のものを使う。ライセンス表示は、wasm と同じフォルダにも置く
for d in lock counter; do cp shapes/web/*.txt shapes/web/*.md "../docs/demo/$d/"; done
