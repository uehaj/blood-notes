"""wasm から、デバッグ用の関数名の一覧（name セクション）を取り除く。使い方: python3 strip_names.py x.wasm"""
import sys


def leb(b, i):
    r = s = 0
    while True:
        c = b[i]
        i += 1
        r |= (c & 127) << s
        s += 7
        if c < 128:
            return r, i


path = sys.argv[1]
b = open(path, "rb").read()
assert b[:4] == b"\0asm", "wasm ではない"
out, i = b[:8], 8
while i < len(b):
    size, body = leb(b, i + 1)
    end = body + size
    n, at = leb(b, body)
    if not (b[i] == 0 and b[at : at + n] == b"name"):
        out += b[i:end]
    i = end
assert i == len(b), "途中で切れている"
open(path, "wb").write(out)
