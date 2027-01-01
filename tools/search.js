  // 検索：各ページの中身を、節（h2）、小見出し、コラムごとに区切り、すべての語を含む所を並べる。
  // 語が小見出しの中に全部あれば小見出しを、いくつかの小見出しに散らばっていれば節を出す
  var q = document.getElementById('q'), hits = document.getElementById('hits'), index = null;
  function norm(s){ return s.normalize('NFKC').toLowerCase(); }
  function sections(){
    var out = [];
    ids.forEach(function(id){
      if (id === 'home') return;
      var f = document.getElementById('pg-' + id);
      var d = new DOMParser().parseFromString(f.getAttribute('srcdoc'), 'text/html');
      d.querySelectorAll('script,style,svg,.share').forEach(function(x){ x.remove(); });
      var now;
      function open(sec, head, level, up, scope){
        now = {hash: id + (sec && '/' + sec), page: f.title, head: head, level: level, up: up, scope: scope, own: '', text: ''}; out.push(now); }
      function add(x){ now.own += x; for (var s = now; s; s = s.up) s.text += x; }
      open('', '', 1, null, null);
      var w = d.createTreeWalker(d.body, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT), n;
      while ((n = w.nextNode())) {
        while (now.scope && !now.scope.contains(n)) now = now.up;  // コラムや枠を出たら、外側の節に戻る
        if (n.nodeType === 3) { add(n.data); continue; }
        var col = n.tagName === 'H3' && n.parentNode.matches('aside.col[id]') && n.parentNode;
        if (n.tagName === 'H2') open(n.id, n.textContent, 2, null, null);
        else if (col || /^H[34]$/.test(n.tagName) && n.id) {
          var level = col ? 3.5 : +n.tagName[1];
          while (now.up && now.level >= level) now = now.up;
          add(' '); open(col ? col.id : n.id, n.textContent, level, now, n.closest('aside.col, .panel')); }
        else if (/^(P|LI|TD|TH|TR|PRE|DIV|H1|H3|H4)$/.test(n.tagName)) add(' ');
      }
    });
    out.forEach(function(s){
      s.text = s.text.replace(/\s+/g, ' ').normalize('NFKC'); s.low = s.text.toLowerCase();
      s.own = norm(s.own); s.name = norm(s.head || s.page);
      s.top = norm(s.page + ' ' + (s.up ? s.up.head + ' ' : '') + s.head); });
    return out;
  }
  function snippet(el, s, word){
    var i = s.low.indexOf(word), from = Math.max(0, i - 20);
    if (i < 0) { el.append(s.text.slice(0, 60)); return; }
    var m = document.createElement('mark'); m.textContent = s.text.slice(i, i + word.length);
    el.append((from ? '…' : '') + s.text.slice(from, i), m, s.text.slice(i + word.length, i + word.length + 40) + '…');
  }
  function search(){
    var words = norm(q.value).split(/\s+/).filter(Boolean);
    document.getElementById('hd').classList.toggle('searching', words.length > 0);
    hits.hidden = !words.length; hits.textContent = '';
    if (words.length) {
      index = index || sections();
      // 小見出しは、章や節の題に当たっただけでは出さない（節の中の小見出しが、全部並んでしまうため）
      function hit(s, body){ return words.every(function(w){ return body.includes(w) || s.top.includes(w); })
        && (!s.up || words.some(function(w){ return body.includes(w) || s.name.includes(w); })); }
      index.forEach(function(s){ s.inner = false; });
      var found = index.slice().reverse().filter(function(s){  // 内側から見る
        var ok = hit(s, s.own) || !s.inner && hit(s, s.low);
        if (s.up && (ok || s.inner)) s.up.inner = true;
        return ok; }).reverse();
      function score(s){ return words.filter(function(w){ return s.top.includes(w); }).length + words.filter(function(w){ return s.name.includes(w); }).length; }
      found.sort(function(a, b){ return score(b) - score(a); });
      var p = document.createElement('p');
      p.textContent = found.length ? found.length + '件' + (found.length > 40 ? '（40件まで表示）' : '') : '見つかりません';
      hits.append(p);
      found.slice(0, 40).forEach(function(s){
        var a = document.createElement('a'), b = document.createElement('b');
        a.href = '#' + s.hash; b.textContent = s.page + (s.head ? '：' + s.head : '');
        a.append(b); snippet(a, s, words.find(function(w){ return s.low.includes(w); }) || words[0]);
        hits.append(a); });
    }
    fit();
  }
  q.addEventListener('input', search);
  q.addEventListener('keydown', function(e){
    if (e.isComposing) return;
    if (e.key === 'Enter') { var a = hits.querySelector('a'); if (a) a.click(); }
    if (e.key === 'Escape') { q.value = ''; search(); } });
  // スマホでは、虫めがねを押したときだけ検索窓を出す
  var qb = document.getElementById('qb');
  function find(open){
    document.getElementById('hd').classList.toggle('find', open);
    qb.setAttribute('aria-expanded', open);
    if (open) q.focus(); else q.value = '';
    search();
  }
  qb.addEventListener('click', function(){ find(qb.getAttribute('aria-expanded') !== 'true'); });
  hits.addEventListener('click', function(e){ if (e.target.closest('a') && qb.offsetParent) find(false); });
  q.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !e.isComposing && qb.offsetParent) { find(false); qb.focus(); } });
