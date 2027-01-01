  // キー操作。割り当ては、兄弟サイトの Rattle ノートと同じ（j と k が小見出しにも止まる所は違う）。本文を押した後はキーが iframe に届くので、外側と各ページの両方で受ける
  var keyBox = document.getElementById('keys'), byKey = false;  // byKey：キーでページを移った。先頭から見せ、矢印キーで本文を動かせるようにする
  var mac = /Mac/.test(navigator.platform);  // Windows と Linux の Ctrl+N と Ctrl+P は、新しい窓と印刷なので使わない
  keyBox.classList.toggle('mac', mac);
  function go(h){ if (location.hash === '#' + h) show(h); else location.hash = h; }
  function turn(id){ if (id) { byKey = true; go(id); } }
  function heading(step){  // 節、小見出し、コラムの順に移る
    var w = document.getElementById('pg-' + cur).contentWindow, d = w.document;
    function top(h){ return h.getBoundingClientRect().top; }
    var hs = Array.from(d.querySelectorAll('h2[id],h3[id],h4[id],aside.col[id]')).filter(function(h){ return h.getClientRects().length; });
    var i = hs.findIndex(function(h){ return cur + '/' + h.id === location.hash.slice(1); }), y = i < 0 ? 0 : top(hs[i]);
    var end = w.scrollY + w.innerHeight >= d.documentElement.scrollHeight - 2;
    // いまの見出しの所にいれば、その隣。横に並ぶ見出しや、上端まで動かせないページの末尾でも、1つずつ進む
    if (i >= 0 && (Math.abs(y) <= 8 || end && y > 0 && y < w.innerHeight)) i += step;
    else if (step > 0) i = hs.findIndex(function(h){ return top(h) > 8; });
    else i = hs.filter(function(h){ return top(h) < -8; }).length - 1;
    if (hs[i]) go(cur + '/' + hs[i].id); else if (step < 0) w.scrollTo(0, 0);
  }
  function help(){ if (keyBox.open) keyBox.close(); else keyBox.showModal(); }
  var KEYS = {
    n: function(){ turn(ids[ids.indexOf(cur) + 1]); }, p: function(){ turn(ids[ids.indexOf(cur) - 1]); },
    j: function(){ heading(1); }, k: function(){ heading(-1); }, t: function(){ turn('home'); },
    '/': function(){ window.focus(); if (qb.offsetParent) find(true); else { q.focus(); q.select(); } }, '?': help};
  function onKey(e){
    if (e.defaultPrevented || e.isComposing || e.metaKey || e.altKey) return;
    if (e.target.closest && e.target.closest('input:not([type=checkbox]),textarea,select')) return;
    if (e.ctrlKey && !(mac && (e.key === 'n' || e.key === 'p'))) return;
    if (keyBox.open && e.key !== '?') return;
    if (Object.hasOwn(KEYS, e.key)) { e.preventDefault(); KEYS[e.key](); }
  }
  document.addEventListener('keydown', onKey);
  ids.forEach(function(id){
    var f = document.getElementById('pg-' + id);
    function listen(){ f.contentDocument.addEventListener('keydown', onKey); }  // 同じ関数なので、2回足しても1回だけ呼ばれる
    f.addEventListener('load', listen); listen(); });
  document.getElementById('kb').addEventListener('click', help);
