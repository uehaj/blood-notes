# 英語版の図。main.blood と web/index.html の、画面に出る日本語を置き換える。build.sh が使う
s/<html lang="ja">/<html lang="en">/
s/カウンター（pkg\/ui の wasm）/Counter (pkg\/ui as wasm)/
s/押した回数を数えるカウンター/A counter that counts button presses/
s/鍵を手で動かす（pkg\/ui の wasm）/Work the lock by hand (pkg\/ui as wasm)/
s/2人が1つの鍵を取り合う様子を、ボタンで進める/Two people compete for one lock. Step through it with the buttons/
s/図形の面積（pkg\/ui の wasm）/Area of a shape (pkg\/ui as wasm)/
s/図形を選び、長さを変えて面積を見る/Pick a shape, change its lengths, and see the area/
s/"${s.count} 回"/"Count: ${s.count}"/
s/"増やす"/"Add"/
s/"戻す"/"Reset"/
s/"鍵を手で動かす"/"Work the lock by hand"/
s/"\([AB]\) が待つ"/"\1 waits"/
s/"\([AB]\) が入る"/"\1 enters"/
s/"\([AB]\) が出る"/"\1 leaves"/
s/"休み"/"Idle"/
s/"待ち"/"Waiting"/
s/"使用中"/"Using"/
s/"廊下"/"Hallway"/
s/"部屋"/"Room"/
s/"同時に使っています。鍵が壊れています。"/"Both are using it. The lock is broken."/
s/"B は待ったまま、A に ${s.passed} 回抜かれました。"/"B is still waiting. A went in ${s.passed} times."/
s/"問題は起きていません。"/"No problems so far."/
s/"止める"/"Stop"/
s/"A だけ自動で動かす"/"Auto-run A only"/
s/"最初から"/"Restart"/
