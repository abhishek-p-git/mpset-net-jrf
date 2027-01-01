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
      want.forEach(function (p) {
        S.load(S.base + 'assets/bank-p' + p + '.js?v=' + S.v, function () {
          if (p === 'r') return --n || cb();
          S.load(S.base + 'assets/bank-p' + p + '-hi.js?v=' + S.v, function () {
            var H = (window.BANKHI || {})['p' + p] || {}; ((window.BANK || {})['p' + p] || []).forEach(function (q) { if (H[q.id]) q.h = H[q.id]; });
            if (!--n) cb();
          });
        });
      });
    },
    all: function (papers) { var o = []; papers.forEach(function (p) { o = o.concat((window.BANK || {})['p' + p] || []); }); return o; }
  };
  /* language: en, hi or both; theme: light or dark (follows the device until the reader picks one) */
  S.lang = function () { var l = S.get('sn-lang', 'both'); return l === 'en' || l === 'hi' ? l : 'both'; };
  S.dark = function () { var t = S.get('sn-theme', ''); return t ? t === 'dark' : !!(window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches); };
  S.paint = function () {
    document.documentElement.classList.toggle('dk', S.dark());
    var m = document.querySelector('meta[name=theme-color]'); if (m) m.setAttribute('content', S.dark() ? '#1E1828' : '#6B2A6E');
  };
  S.early = function () { var c = document.body.classList; c.remove('lang-en', 'lang-hi', 'lang-both'); c.add('lang-' + S.lang()); document.documentElement.lang = S.lang() === 'hi' ? 'hi' : 'en'; };
  S.setLang = function (l) { S.set('sn-lang', l); S.early(); marks(); document.dispatchEvent(new CustomEvent('langchange', { detail: l })); };
  function marks() { document.querySelectorAll('.langbar button[data-lang]').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-lang') === S.lang()); }); }
  /* a fixed text with its Hindi, from window.HI; ¤ (or ¤1, ¤2) is filled in from the other arguments. tp gives the two plain texts, t the marked-up pair */
  function fill(s, a) { var i = 0; return s.replace(/¤(\d)?/g, function (_, n) { return a[n ? n - 1 : i++]; }); }
  S.tp = function (en) { var a = [].slice.call(arguments, 1), h = (window.HI || {})[en]; return [fill(en, a), h ? fill(h, a) : '']; };
  S.t = function () { var x = S.tp.apply(null, arguments); return S.two(x[0], x[1]); };
  S.two = function (e, h) { return h && h !== e ? '<span class="l-en">' + e + '</span><span class="l-hi sub" lang="hi">' + h + '</span>' : e; };
  S.paint();
  var me = document.currentScript; S.base = me.getAttribute('data-base') || ''; S.v = me.getAttribute('data-v') || '';
  document.addEventListener('DOMContentLoaded', function () {
    marks();
    document.querySelectorAll('.hdr-lang button').forEach(function (b) { b.onclick = function () { S.setLang(b.getAttribute('data-lang')); }; });
    var tb = document.getElementById('themeBtn'); if (tb) tb.onclick = function () { S.set('sn-theme', S.dark() ? 'light' : 'dark'); S.paint(); };
    if (window.matchMedia) try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', S.paint); } catch (e) {}
    /* lessons: answers can be hidden, and one question opened at a time */
    document.querySelectorAll('[data-hide]').forEach(function (b) {
      var s = b.closest('section'), set = function (on) { s.classList.toggle('hideans', on); b.innerHTML = on ? '<span class="l-en">Show all answers</span><span class="l-hi sub" lang="hi">सभी उत्तर दिखाएँ</span>' : '<span class="l-en">Hide the answers</span><span class="l-hi sub" lang="hi">उत्तर छिपाएँ</span>'; };
      b.onclick = function () { var on = !s.classList.contains('hideans'); s.querySelectorAll('.qcard.open').forEach(function (x) { x.classList.remove('open'); }); set(on); };
    });
    document.querySelectorAll('.qcard .show').forEach(function (b) { b.onclick = function () { b.closest('.qcard').classList.add('open'); }; });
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
        e.textContent = n + ' / ' + all.length;
      });
    }
    prog();
    document.querySelectorAll('[data-left]').forEach(function (e) { var n = S.left(e.getAttribute('data-left')); e.textContent = n > 0 ? n : n === 0 ? 'Today / आज' : 'Over / समाप्त'; });
    document.querySelectorAll('[data-done]').forEach(function (e) {
      var h = S.get('sn-hist:' + e.getAttribute('data-done'), []); if (!h.length) return;
      var best = h.reduce(function (a, b) { return b.s > a.s ? b : a; });
      var b = e.querySelector('.bub'); if (b) b.classList.add('done');
      var r = e.querySelector('.best'); if (r) r.textContent = 'Best ' + best.s + '/' + best.m + (h.length > 1 ? ' in ' + h.length + ' tries' : '');
    });
    var on = document.querySelector('.site-nav a.on'); if (on && on.scrollIntoView && innerWidth < 760) { var nv = on.parentNode; nv.scrollLeft = on.offsetLeft - 60; }
    if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register(S.base + 'sw.js').catch(function () {});
  });
})();
