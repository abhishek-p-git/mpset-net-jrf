/* Shared by every page: small helpers, the nav, the reader's saved progress. Everything is kept in this browser only,
   under keys that start with "sn-" or "sn:" (other sites on the same address use their own names). */
(function () {
  'use strict';
  var S = window.SITE = {
    get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    esc: function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }).replace(/\*{1,2}([^\s*](?:[^*\n]*[^\s*])?)\*{1,2}/g, '<em>$1</em>'); },
    shuffle: function (a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; },
    day: function (iso) { var p = iso.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); },
    today: function () { var d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); },
    iso: function (d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); },
    left: function (iso) { return Math.round((S.day(iso) - S.today()) / 864e5); },
    load: function (src, cb) { var s = document.createElement('script'); s.src = src; s.onload = cb; s.onerror = function () { cb(new Error('x')); }; document.head.appendChild(s); },
    /* every question of both papers; the two files are only fetched on the pages that need them */
    bank: function (papers, cb) {
      var want = papers.filter(function (p) { return !(window.BANK && window.BANK['p' + p]); }), n = want.length;
      if (!n) return cb();
      want.forEach(function (p) { S.load(S.base + 'assets/bank-p' + p + '.js?v=' + S.v, function () { if (!--n) cb(); }); });
    },
    all: function (papers) { var o = []; papers.forEach(function (p) { o = o.concat((window.BANK || {})['p' + p] || []); }); return o; }
  };
  var me = document.currentScript; S.base = me.getAttribute('data-base') || ''; S.v = me.getAttribute('data-v') || '';
  document.addEventListener('DOMContentLoaded', function () {
    /* tick boxes: <label class="tick"><input type="checkbox" data-k="syl:p1-1-3"> */
    var T = S.get('sn-ticks', {});
    document.querySelectorAll('input[data-k]').forEach(function (i) {
      var k = i.getAttribute('data-k'), l = i.closest('.tick');
      i.checked = !!T[k]; if (l) l.classList.toggle('ok', i.checked);
      i.onchange = function () { T = S.get('sn-ticks', {}); if (i.checked) T[k] = Date.now(); else delete T[k]; S.set('sn-ticks', T); if (l) l.classList.toggle('ok', i.checked); prog(); };
    });
    function prog() {
      document.querySelectorAll('[data-prog]').forEach(function (e) {
        var pre = e.getAttribute('data-prog'), all = document.querySelectorAll('input[data-k^="' + pre + '"]'), n = 0;
        all.forEach(function (i) { if (i.checked) n++; });
        e.textContent = n + ' of ' + all.length;
      });
    }
    prog();
    document.querySelectorAll('[data-left]').forEach(function (e) { var n = S.left(e.getAttribute('data-left')); e.textContent = n > 0 ? n : n === 0 ? 'Today' : 'Over'; });
    document.querySelectorAll('[data-done]').forEach(function (e) {
      var h = S.get('sn-hist:' + e.getAttribute('data-done'), []); if (!h.length) return;
      var best = h.reduce(function (a, b) { return b.s > a.s ? b : a; });
      var b = e.querySelector('.bub'); if (b) b.classList.add('done');
      var r = e.querySelector('.best'); if (r) r.textContent = 'Best ' + best.s + '/' + best.m + (h.length > 1 ? ' in ' + h.length + ' tries' : '');
    });
    var on = document.querySelector('.site-nav a.on'); if (on && on.scrollIntoView && innerWidth < 760) { var nv = on.parentNode; nv.scrollLeft = on.offsetLeft - 60; }
    /* language switch on notes that have a Hindi version */
    var lb = document.getElementById('nl');
    if (lb) {
      var setL = function (l) { document.body.classList.remove('lang-en', 'lang-hi', 'lang-both'); document.body.classList.add('lang-' + l); lb.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-l') === l); }); };
      lb.querySelectorAll('button').forEach(function (b) { b.onclick = function () { S.set('sn-nlang', b.getAttribute('data-l')); setL(b.getAttribute('data-l')); }; });
      setL(S.get('sn-nlang', 'en'));
    }
    if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register(S.base + 'sw.js').catch(function () {});
  });
})();
