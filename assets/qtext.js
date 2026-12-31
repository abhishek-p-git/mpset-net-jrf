/* Question text as safe HTML. *title* becomes italics; lines that start with | become a table (|! marks a header row). */
window.QTEXT = function (q, lang, hiClass) {
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }).replace(/\*{1,2}([^\s*](?:[^*\n]*[^\s*])?)\*{1,2}/g, '<em>$1</em>'); }
  function put(t) {
    var out = [], rows = [];
    function flush() { if (rows.length) { out.push('<div class="qtw"><table class="qtb">' + rows.join('') + '</table></div>'); rows = []; } }
    String(t || '').split('\n').forEach(function (l) {
      if (l.charAt(0) === '|') {
        var hd = l.charAt(1) === '!', c = l.slice(hd ? 2 : 1).replace(/\|\s*$/, '').split('|');
        rows.push('<tr>' + c.map(function (x) { return (hd ? '<th>' : '<td>') + esc(x.trim()) + (hd ? '</th>' : '</td>'); }).join('') + '</tr>');
      } else { flush(); out.push(esc(l) + '\n'); }
    });
    flush();
    return out.join('').replace(/\n$/, '').replace(/\n(<div class="qtw">)/g, '$1');
  }
  var h = q.h || {};
  if (lang === 'hi' && h.q) return put(h.q);
  return lang === 'en' || !h.q ? put(q.q) : put(q.q) + '<div class="' + hiClass + '">' + put(h.q) + '</div>';
};
