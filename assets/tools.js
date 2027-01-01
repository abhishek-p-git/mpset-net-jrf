/* The pages that work on the whole question bank: practice by unit, mock papers, revision, search, flashcards. */
(function () {
  'use strict';
  var S = window.SITE, esc = S.esc, L = 'abcd', t = S.t, tp = S.tp;
  /* draws again when the reader changes the language, but never over a running test */
  function onlang(f) { document.addEventListener('langchange', function () { if ($('top').style.display !== 'none') f(); }); }
  function unit(p, u) { return t(window.UNITS['p' + p][u - 1]); }
  function sub(q) { return S.two(esc(q.s), esc((window.HI || {})[q.s] || '')); }
  function $(i) { return document.getElementById(i); }
  function start(o) { $('top').style.display = 'none'; o.home = 'index.html'; o.neg = 0; o.mark = 2; o.cut = o.cut || ''; window.SN.start(o); window.scrollTo(0, 0); }
  function wait(id) { $(id).innerHTML = '<p class="muted">' + t('Loading the questions…') + '</p>'; }
  function seen() { return S.get('sn-seen', {}); }
  function card(q, extra) {
    return '<div class="qcard"><div class="meta"><span>' + esc(q.y) + ' · Q' + q.n + ' · ' + sub(q) + ' · ' + S.two(esc(q.t), q.h && q.h.t ? esc(q.h.t) : '') + '</span>' + (extra || '') + '</div>' + (q.p ? '<details><summary>' + t('Passage or data') + '</summary><div class="pass">' + QTEXT({ q: q.p, h: q.h && q.h.p ? { q: q.h.p } : null }, S.lang(), 'hi') + '</div></details>' : '') +
      '<div class="q">' + QTEXT(q, S.lang(), 'hi') + '</div><ol>' + q.o.map(function (o, k) { return '<li><b>(' + L[k] + ')</b> ' + S.two(esc(o), q.h && q.h.o ? esc(q.h.o[k]) : '') + '</li>'; }).join('') + '</ol><details><summary>' + t('Answer and explanation') + '</summary><div class="ex"><b>' + (q.x ? t('Dropped') : '(' + L[q.a] + ')' + (q.b != null ? [].concat(q.b).map(function (k) { return ' / (' + L[k] + ')'; }).join('') : '')) + '</b> ' + S.two(esc(q.ex), q.h && q.h.ex ? esc(q.h.ex) : '') + '</div></details>' + (q.l && window.LESSONS && LESSONS[q.l] ? '<p class="small"><a href="learn/' + q.l + '.html">' + t('Lesson') + ': ' + S.two(esc(LESSONS[q.l][0]), esc(LESSONS[q.l][1] || '')) + '</a></p>' : '') + '</div>';
  }

  /* ---------- practice by unit ---------- */
  window.PRACTICE = function () {
    var O = S.get('sn-practice', { p: 2, which: 'new', n: 25, ex: 'all' });
    function draw() {
      wait('list');
      S.bank([O.p], function () {
        var B = S.all([O.p]).filter(function (q) { return !q.x && (O.ex === 'all' || q.e === O.ex); }), D = seen(), U = window.UNITS['p' + O.p], h = '';
        U.forEach(function (name, i) {
          var qs = B.filter(function (q) { return q.u === i + 1; }), r = 0, w = 0;
          qs.forEach(function (q) { if (D[q.id] === 1) r++; else if (D[q.id] === 0) w++; });
          var pool = pick(qs, D).length, pc = r + w ? Math.round(r / (r + w) * 100) : null;
          h += '<div class="tr"><span class="bub' + (r + w >= 20 && pc >= 75 ? ' done' : r + w ? ' half' : '') + '"></span><div><span class="nm">' + (i + 1) + '. ' + t(name) + '</span><div class="ds">' + t('¤ real questions', qs.length) + (pc == null ? '' : ' · ' + t('you: ¤% right of ¤', pc, r + w)) + '</div></div><div class="acts">' + (pool ? '<button class="btn pri" data-u="' + (i + 1) + '">' + t('Practise ¤', Math.min(pool, O.n)) + '</button>' : '<span class="small muted">' + t('nothing left here') + '</span>') + '<a class="btn" href="notes/p' + O.p + '-u' + String(i + 1).padStart(2, '0') + '.html">' + t('Notes') + '</a><a class="btn" href="learn/index.html#p' + O.p + '-' + String(i + 1).padStart(2, '0') + '">' + t('Lessons') + '</a></div></div>';
        });
        $('list').innerHTML = h;
        $('list').querySelectorAll('[data-u]').forEach(function (b) { b.onclick = function () {
          var u = +b.getAttribute('data-u'), qs = S.shuffle(pick(B.filter(function (q) { return q.u === u; }), D)).slice(0, O.n);
          var h = (window.HI || {})[U[u - 1]] || ''; go(qs, ['Unit ' + u + ': ' + U[u - 1], h && 'इकाई ' + u + ': ' + h]);
        }; });
        var weak = U.map(function (n, i) { var qs = B.filter(function (q) { return q.u === i + 1; }), r = 0, w = 0; qs.forEach(function (q) { if (D[q.id] === 1) r++; else if (D[q.id] === 0) w++; }); return { i: i, p: r + w >= 5 ? r / (r + w) : null, qs: qs }; }).filter(function (x) { return x.p != null && x.p < .75; }).sort(function (a, b) { return a.p - b.p; }).slice(0, 3);
        $('weak').innerHTML = weak.length ? '<button class="btn pri" id="wk">' + t('Practise my weakest units: ¤', weak.map(function (x) { return x.i + 1; }).join(', ')) + '</button>' : '<span class="small muted">' + t('Answer a few questions and your weakest units appear here.') + '</span>';
        if (weak.length) $('wk').onclick = function () { var qs = []; weak.forEach(function (x) { qs = qs.concat(S.shuffle(pick(x.qs, D)).slice(0, Math.ceil(O.n / weak.length))); }); go(S.shuffle(qs), tp('My weakest units')); };
      });
      document.querySelectorAll('[data-o]').forEach(function (b) { b.classList.toggle('on', String(O[b.getAttribute('data-o')]) === b.getAttribute('data-v')); });
    }
    function pick(qs, D) { return qs.filter(function (q) { return O.which === 'any' || (O.which === 'new' ? D[q.id] == null : D[q.id] === 0); }); }
    function go(qs, n, d) { d = d || tp('Real questions from past papers, mixed across years.'); if (qs.length) start({ id: 'practice', title: n[0], title_hi: n[1], desc: d[0], desc_hi: d[1], back: 'practice.html', mode: 'practice', minutes: Math.round(qs.length * 1.2), questions: qs }); }
    document.querySelectorAll('[data-o]').forEach(function (b) { b.onclick = function () { var v = b.getAttribute('data-v'); O[b.getAttribute('data-o')] = /^\d+$/.test(v) ? +v : v; S.set('sn-practice', O); draw(); }; });
    draw(); onlang(draw);
    /* #l:<lesson> takes the real questions of one lesson, #x:<lesson> our own practice questions on it */
    function one() {
      var m = location.hash.match(/^#([lx]):([\w-]+)$/); if (!m) return; var id = m[2], own = m[1] === 'x', P = own ? 'r' : +id.charAt(1) || 2, N = (window.LESSONS || {})[id] || [id, ''];
      S.bank([P], function () {
        var qs = S.all([P]).filter(function (q) { return q.l === id && !q.x; }), D = seen();
        if (!own) qs = S.shuffle(qs).sort(function (a, b) { return (D[a.id] == null ? 0 : D[a.id] === 0 ? 1 : 2) - (D[b.id] == null ? 0 : D[b.id] === 0 ? 1 : 2); }).slice(0, 50);
        go(qs, N, own ? tp('Practice questions written for this site. They are not past questions.') : tp('Real past questions on this topic. New ones come first.'));
      });
    }
    one(); window.addEventListener('hashchange', one);
  };

  /* ---------- random full mock: 50 + 100 questions in the usual unit shares ---------- */
  window.MOCK = function () {
    var Q1 = [5, 5, 5, 5, 5, 5, 5, 5, 5, 5];
    function build(p, quota, D) {
      var B = S.all([p]).filter(function (q) { return !q.x; }), out = [];
      quota.forEach(function (n, i) {
        var qs = S.shuffle(B.filter(function (q) { return q.u === i + 1; }));
        qs.sort(function (a, b) { return (D[a.id] == null ? 0 : 1) - (D[b.id] == null ? 0 : 1); });
        // questions that share a passage or a table stay together
        var got = [], used = {};
        qs.forEach(function (q) { if (got.length >= n || used[q.id]) return; var set = q.p ? B.filter(function (x) { return x.p === q.p && x.pid === q.pid; }) : [q]; if (got.length + set.length > n + 1) return; set.forEach(function (x) { used[x.id] = 1; got.push(x); }); });
        out = out.concat(got);
      });
      return out;
    }
    document.querySelectorAll('[data-m]').forEach(function (b) { b.onclick = function () {
      var m = b.getAttribute('data-m'), ps = m === 'full' ? [1, 2] : [+m]; b.innerHTML = t('Loading the questions…');
      S.bank(ps, function () {
        var D = seen(), qs = [], w = window.SHARE2;
        ps.forEach(function (p) { qs = qs.concat(build(p, p === 1 ? Q1 : w, D)); });
        var n = m === 'full' ? tp('Full mock: Paper 1 and Paper 2') : m === '1' ? tp('Mock: Paper 1') : tp('Mock: Paper 2, English'), d = tp('¤ real past questions, mixed across years, in the usual share of each unit. New questions come first.', qs.length);
        start({ id: 'mock-' + m + '-' + Date.now().toString(36), title: n[0], title_hi: n[1], desc: d[0], desc_hi: d[1], back: 'mock.html', minutes: m === 'full' ? 180 : m === '1' ? 60 : 120, cut: window.CUT, questions: qs });
      });
    }; });
  };

  /* ---------- revision ---------- */
  window.REVISION = function () {
    var tab = location.hash === '#bm' ? 'bm' : location.hash === '#all' ? 'all' : 'due', M = {};
    wait('list');
    S.bank([1, 2, 'r'], function () { S.all([1, 2, 'r']).forEach(function (q) { M[q.id] = q; }); draw(); onlang(draw); });
    function draw() {
      var W = S.get('sn-wrong', {}), BM = S.get('sn-bm', {}), ok = function (id) { return M[id]; };
      var ids = { due: SRS.dueIds(W).filter(ok), all: Object.keys(W).filter(ok).sort(function (a, b) { return SRS.due(W[a]) - SRS.due(W[b]); }), bm: Object.keys(BM).filter(ok).sort(function (a, b) { return BM[b] - BM[a]; }) };
      $('tabs').innerHTML = [['due', t('Due today')], ['all', t('All mistakes')], ['bm', t('Bookmarks')]].map(function (x) { return '<button data-t="' + x[0] + '"' + (tab === x[0] ? ' class="on"' : '') + '>' + x[1] + ' (' + ids[x[0]].length + ')</button>'; }).join('');
      $('tabs').querySelectorAll('button').forEach(function (b) { b.onclick = function () { tab = b.getAttribute('data-t'); draw(); }; });
      var x = ids[tab];
      $('acts').innerHTML = x.length ? '<button class="btn pri" id="go1">' + t('Take ¤ as a test', Math.min(100, x.length)) + '</button>' : '';
      if (x.length) $('go1').onclick = function () { var n = { due: tp('Revision: due today'), all: tp('Revision: all mistakes'), bm: tp('Revision: bookmarks') }[tab], d = tp('Get a question right when it is due and it comes back after 3, 7 and 21 days. Get it wrong and it is back tomorrow.'); start({ id: 'revision-' + tab, title: n[0], title_hi: n[1], desc: d[0], desc_hi: d[1], back: 'revision.html', mode: 'practice', minutes: Math.max(5, Math.round(x.length * 1.2)), questions: x.slice(0, 100).map(function (id) { return M[id]; }) }); };
      $('list').innerHTML = x.length ? x.slice(0, 60).map(function (id) { var w = W[id], n = w && tab !== 'bm' ? SRS.daysTo(w) : 0; return card(M[id], w && tab !== 'bm' ? '<span>' + (n <= 0 ? t('due today') : n === 1 ? t('back in 1 day') : t('back in ¤ days', n)) + '</span>' : ''); }).join('') :
        '<div class="empty">' + (tab === 'bm' ? t('No bookmarks yet. Use ☆ Bookmark on any question.') : tab === 'due' && ids.all.length ? t('Nothing is due today.') : t('No mistakes saved yet. Every wrong answer from any test comes here by itself.')) + '</div>';
    }
  };

  /* ---------- search ---------- */
  window.SEARCH = function () {
    var N = window.NOTES || [], inp = $('q'), tm;
    function mark(s, ws) { var e = esc(s); ws.forEach(function (w) { e = e.replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?![^<]*>)', 'ig'), '<mark>$1</mark>'); }); return e; }
    function run() {
      var v = inp.value.trim(), ws = v.toLowerCase().split(/\s+/).filter(function (w) { return w.length > 1; });
      if (!ws.length) { $('out').innerHTML = '<p class="muted">' + t('Type an author, a work, a term or a concept.') + '</p>'; return; }
      var has = function (s) { s = s.toLowerCase(); return ws.every(function (w) { return s.indexOf(w) >= 0; }); };
      var ns = N.filter(function (x) { return has(x.h + ' ' + x.x + ' ' + (x.hx || '')); }).slice(0, 12);
      var qs = S.all([1, 2]).filter(function (q) { return has(q.q + ' ' + q.o.join(' ') + ' ' + q.ex + ' ' + q.t + (q.h ? ' ' + [q.h.q, (q.h.o || []).join(' '), q.h.ex, q.h.t].join(' ') : '')); });
      $('out').innerHTML = '<div class="sr-hit"><h2>' + t('In the lessons and notes (¤)', ns.length) + '</h2>' + (ns.map(function (x) { var i = x.x.toLowerCase().indexOf(ws[0]), a = Math.max(0, i - 80); return '<div class="qcard"><a href="' + x.u + '"><b>' + mark(x.h, ws) + '</b></a><div class="small muted">' + esc(x.p) + '</div><div class="small">' + (a ? '… ' : '') + mark(x.x.slice(a, a + 260), ws) + ' …</div></div>'; }).join('') || '<p class="muted">' + t('Nothing in the notes.') + '</p>') +
        '<h2>' + t('In past questions (¤)', qs.length) + '</h2></div>' + qs.slice(0, 40).map(function (q) { return card(q); }).join('') + (qs.length > 40 ? '<p class="muted">' + t('Showing the first 40. Add a word to narrow it.') + '</p>' : '');
    }
    inp.oninput = function () { clearTimeout(tm); tm = setTimeout(run, 180); };
    var u = new URLSearchParams(location.search).get('q'); if (u) inp.value = u;
    wait('out'); S.bank([1, 2], function () { run(); onlang(run); });
  };

  /* ---------- flashcards ---------- */
  window.CARDS_PAGE = function () {
    var D = window.DECKS, cur = S.get('sn-deck', D[0].id), q = [], i = 0, now = false;
    if (!D.some(function (d) { return d.id === cur; })) cur = D[0].id;
    function deck() { return D.filter(function (d) { return d.id === cur; })[0]; }
    function tabs() {
      var C = S.get('sn-cards', {});
      $('decks').innerHTML = D.map(function (d) { var k = d.c.filter(function (_, n) { var c = C[d.id + ':' + n]; return c && c.b >= 2; }).length; return '<button data-d="' + d.id + '"' + (d.id === cur ? ' class="on"' : '') + '>' + S.two(esc(d.t), esc(d.th || '')) + ' (' + k + '/' + d.c.length + ')</button>'; }).join('');
      $('decks').querySelectorAll('button').forEach(function (b) { b.onclick = function () { cur = b.getAttribute('data-d'); S.set('sn-deck', cur); load(); }; });
    }
    function load() {
      var C = S.get('sn-cards', {}), d = deck(), due = [], nw = [];
      d.c.forEach(function (_, n) { var c = C[d.id + ':' + n]; if (!c) nw.push(n); else if (c.due <= Date.now()) due.push(n); });
      q = S.shuffle(due).concat(S.shuffle(nw).slice(0, 20)); i = 0; tabs(); show(false);
    }
    function show(open) {
      var d = deck();
      if (i >= q.length) { $('fc').innerHTML = '<p>' + t('Done for today with this deck.') + '</p><button class="btn" id="more">' + t('Go through it again') + '</button>'; $('more').onclick = function () { q = S.shuffle(d.c.map(function (_, n) { return n; })).slice(0, 30); i = 0; show(false); }; return; }
      var c = d.c[q[i]], h = d.h ? d.h[q[i]] : ['', '']; now = open;
      $('fc').innerHTML = '<div class="fc-m"><span>' + S.two(esc(d.t), esc(d.th || '')) + '</span><span>' + (i + 1) + ' / ' + q.length + '</span></div><div class="fc-f" style="margin-top:14px">' + S.two(esc(c[0]), esc(h[0])) + '</div>' + (open ? '<div class="fc-a">' + S.two(esc(c[1]), esc(h[1])) + '</div><div class="row"><button class="btn" id="no">' + t('Not yet') + '</button><button class="btn pri" id="yes">' + t('I knew it') + '</button></div>' : '<button class="btn pri" id="sh">' + t('Show the answer') + '</button>');
      if (open) { $('no').onclick = function () { mark(0); }; $('yes').onclick = function () { mark(1); }; } else $('sh').onclick = function () { show(true); };
    }
    function mark(k) { var C = S.get('sn-cards', {}), id = cur + ':' + q[i]; C[id] = SRS.card(C[id], k); S.set('sn-cards', C); if (!k) q.push(q[i]); i++; tabs(); show(false); }
    document.onkeydown = function (e) { if (e.key === ' ' && $('sh')) { e.preventDefault(); show(true); } else if (e.key === '1' && $('no')) mark(0); else if (e.key === '2' && $('yes')) mark(1); };
    load();
  };

  /* ---------- backup ---------- */
  window.BACKUP = function () {
    $('dl').onclick = function () {
      var o = {}, i, k; for (i = 0; i < localStorage.length; i++) { k = localStorage.key(i); if (/^sn[-:]/.test(k)) o[k] = localStorage.getItem(k); }
      var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ site: 'mpset-net-jrf', saved: new Date().toISOString(), data: o })], { type: 'application/json' })); a.download = 'mpset-net-progress-' + S.iso(new Date()) + '.json'; a.click();
      $('msg').innerHTML = t('Saved ¤ items to a file.', Object.keys(o).length);
    };
    $('up').onchange = function () {
      var f = $('up').files[0]; if (!f) return; var r = new FileReader();
      r.onload = function () { try { var j = JSON.parse(r.result); if (j.site !== 'mpset-net-jrf') throw 0; Object.keys(j.data).forEach(function (k) { if (/^sn[-:]/.test(k)) localStorage.setItem(k, j.data[k]); }); $('msg').innerHTML = t('Restored. Your scores and ticks are back on this device.'); } catch (e) { $('msg').innerHTML = t('That file is not a backup from this site.'); } };
      r.readAsText(f);
    };
  };
})();
