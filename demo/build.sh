#!/bin/sh
# demo/shapes を wasm にして docs/demo/shapes に置く。使い方: sh demo/build.sh
# 要るもの: Blood 0.0.23、wasm-ld（BLOOD_WASM_LD で場所を指定）
set -eu
cd "$(dirname "$0")/shapes"
out=../../docs/demo/shapes
mkdir -p "$out"
blood pkg fetch
blood test
# 配布用ビルドは LLVM 23 の wasm-ld が要る。無い環境でも作れるよう --dev にしている
blood build shapes --cdylib --target wasm32-unknown-unknown --dev -o "$out/surface.wasm"
python3 ../strip_names.py "$out/surface.wasm"   # 関数名の番号が、秘密情報の検査で鍵と間違われるため
cp web/* "$out/"
