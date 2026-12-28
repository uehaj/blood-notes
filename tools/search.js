  // 検索：各ページの中身を見出し（h2）ごとに区切り、すべての語を含む所を並べる
  var q = document.getElementById('q'), hits = document.getElementById('hits'), index = null;
  function norm(s){ return s.normalize('NFKC').toLowerCase(); }
  function sections(){
    var out = [];
    ids.forEach(function(id){
      if (id === 'home') return;
      var f = document.getElementById('pg-' + id);
      var d = new DOMParser().parseFromString(f.getAttribute('srcdoc'), 'text/html');
      d.querySelectorAll('script,style,svg,.share').forEach(function(x){ x.remove(); });
      var now = {hash: id, page: f.title, head: '', text: ''}; out.push(now);
      var w = d.createTreeWalker(d.body, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT), n;
      while ((n = w.nextNode())) {
        if (n.nodeType === 3) now.text += n.data;
        else if (n.tagName === 'H2') { now = {hash: id + '/' + n.id, page: f.title, head: n.textContent, text: ''}; out.push(now); }
        else if (/^(P|LI|TD|TH|TR|PRE|DIV|H1|H3|H4)$/.test(n.tagName)) now.text += ' ';
      }
    });
    out.forEach(function(s){
      s.text = s.text.replace(/\s+/g, ' ').normalize('NFKC'); s.low = s.text.toLowerCase();
      s.top = norm(s.page + ' ' + s.head); });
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
      var found = index.filter(function(s){ return words.every(function(w){ return s.low.includes(w) || s.top.includes(w); }); });
      function score(s){ return words.filter(function(w){ return s.top.includes(w); }).length; }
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
