"""Builds the lesson pages (learn/): the lesson, the real questions on its topic with answers in view, and our own practice."""
import collections, html, json, re
import bank, i18n, notes_md
from qparse import parse, parse_hi

E = html.escape
D = bank.D
SOLVE = re.compile(r'^```solve[ \t]+(\S+)[ \t]*\n(.*?)^```\s*$', re.M | re.S)
LT = 'abcd'


def em(s):
    return re.sub(r'\*{1,2}([^\s*](?:[^*\n]*[^\s*])?)\*{1,2}', r'<em>\1</em>', E(s, quote=False))


def qtext(t):
    """same as assets/qtext.js"""
    out, rows = [], []

    def flush():
        if rows:
            out.append('<div class="qtw"><table class="qtb">' + ''.join(rows) + '</table></div>')
            rows.clear()
    for l in t.split('\n'):
        if l.startswith('|'):
            hd = l[1:2] == '!'
            c = re.sub(r'\|\s*$', '', l[2 if hd else 1:]).split('|')
            g = 'th' if hd else 'td'
            rows.append('<tr>' + ''.join(f'<{g}>{em(x.strip())}</{g}>' for x in c) + '</tr>')
        else:
            flush()
            out.append(em(l) + '\n')
    flush()
    return re.sub(r'\n(<div class="qtw">)', r'\1', re.sub(r'\n$', '', ''.join(out)))


def two(en, h, tag='div'):
    """English and Hindi, one under the other when both are on"""
    return f'<{tag} class="l-en">{en}</{tag}><{tag} class="l-hi sub" lang="hi">{h}</{tag}>' if h else f'<{tag}>{en}</{tag}>'


def key_letters(q):
    if q['x']:
        return ''
    b = [] if q['b'] is None else [q['b']] if isinstance(q['b'], int) else q['b']
    return [q['a'], *b]


def body(q, passage=True):
    h = q.get('h') or {}
    ks = key_letters(q)
    s = ''
    if passage and q['p']:
        s += '<div class="pass">' + two(qtext(q['p']), qtext(h['p']) if h.get('p') else '') + '</div>'
    s += '<div class="q">' + two(qtext(q['q']), qtext(h['q']) if h.get('q') else '') + '</div><ol class="op">'
    for i, o in enumerate(q['o']):
        ho = (h.get('o') or [None] * 4)[i]
        s += f'<li{" class=ok" if i in (ks or []) else ""}><b>({LT[i]})</b> ' + (two(em(o), em(ho), 'span') if ho and ho != o else em(o)) + '</li>'
    return s + '</ol>'


def answer(q):
    h = q.get('h') or {}
    ks = key_letters(q)
    a = '(' + ') / ('.join(LT[k] for k in ks) + ')' if ks else ''
    en = (f'<b>Answer: {a}</b> ' if ks else '<b>Dropped from the key.</b> ') + em(q['ex'])
    hi = (f'<b>उत्तर: {a}</b> ' if ks else '<b>कुंजी से हटाया गया।</b> ') + em(h['ex']) if h.get('ex') else ''
    return '<div class="ex">' + two(en, hi) + '</div>'


def label(meta, q):
    e = 'MP SET' if meta['exam'] == 'MP SET' else 'NET'
    return f"{e} {meta.get('short') or meta['cycle']}"


def qcard(meta, q, own=False, last=None):
    lab = f"Q{q['n']}" if own else f"{label(meta, q)} · Q{q['n']}"
    labh = f"प्र.{q['n']}" if own else f"{i18n.title(label(meta, q))} · प्र.{q['n']}"
    t = (q.get('h') or {}).get('t')
    return (f'<div class="qcard{" own" if own else ""}"><div class="meta"><span>{two(E(lab), E(labh), "span")} · {two(em(q["t"]), em(t), "span") if t else em(q["t"])}</span>'
            f'<button class="btn show" type="button">{two("Show the answer", "उत्तर देखें", "span")}</button></div>{body(q, q["p"] != last)}{answer(q)}</div>')


def with_hindi(pairs, kind):
    for meta, qs in pairs:
        f = D / kind / (('' if kind == 'pyq' else '') + (meta['id'] if kind == 'pyq' else meta['lesson']) + '.hi.txt')
        h = parse_hi(f, qs) if f.exists() else {}
        for q in qs:
            q['h'] = h.get(q['n'])
    return pairs


def solve_html(text, by, hindi):
    """turns ```solve blocks into cards; returns (markdown with marks, [html])"""
    store = []

    def one(m):
        qid, md = m.group(1), m.group(2)
        if qid not in by:
            raise SystemExit(f'lesson: no question {qid}')
        meta, q = by[qid]
        own = qid.startswith('pr-')
        if hindi:
            store.append(f'<div class="solve only-steps"><div class="sl">{E(i18n.title(label(meta, q)) if not own else "हमारा प्रश्न")} · प्र.{q["n"]}</div><!--q:{qid}--><div class="how"><b>कैसे हल करें</b>{notes_md.render(md)}</div></div>')
        else:
            store.append(f'<div class="solve"><div class="sl">{E("Our own question" if own else "Real question: " + label(meta, q))} · Q{q["n"]}</div><!--q:{qid}--><div class="how"><b>How to get there</b>{notes_md.render(md)}</div></div>')
        return f'\n\nYYSOLVE{len(store) - 1}YY\n\n'
    return SOLVE.sub(one, text), store


def one_lang(q, hi):
    """a question in one language only, for a worked example"""
    h = q.get('h') or {}
    if hi and h.get('q'):
        g = {**q, 'q': h['q'], 'o': [(h.get('o') or [None] * 4)[i] or o for i, o in enumerate(q['o'])], 'p': h.get('p') or q['p'], 'h': None}
    else:
        g = {**q, 'h': None}
    ks = key_letters(q)
    w = 'उत्तर' if hi else 'Answer'
    return body(g) + (f'<div class="small"><b>{w}: ({") / (".join(LT[k] for k in ks)})</b></div>' if ks else '')


def build(page, asset, js, units, V, ticks_prog=True):
    L = bank.lessons()
    real = with_hindi(bank.load('pyq'), 'pyq')
    prac = with_hindi(bank.load('practice'), 'practice')
    by = {q['id']: (m, q) for m, qs in [*real, *prac] for q in qs}
    per = collections.defaultdict(list)
    for m, qs in sorted(real, key=lambda x: (x[0]['sort'], x[0]['id']), reverse=True):
        for q in qs:
            if q['l']:
                per[q['l']].append((m, q))
    own = {m['lesson']: (m, qs) for m, qs in prac}
    have = [l for l in L if (D / 'learn' / f"{l['id']}.md").exists()]
    hv = {l['id'] for l in have}
    for l in have:
        hf = D / 'learn' / f"{l['id']}.hi.md"
        l['hi'] = notes_md.split_front(hf.read_text(encoding='utf-8'))[0].get('title', '') if hf.exists() else ''
    idx, info = [], {}
    for i, l in enumerate(have):
        lid = l['id']
        meta, text = notes_md.split_front((D / 'learn' / f'{lid}.md').read_text(encoding='utf-8'))
        hf = D / 'learn' / f'{lid}.hi.md'
        hm, ht = notes_md.split_front(hf.read_text(encoding='utf-8')) if hf.exists() else ({}, '')
        # links to lessons that are not written yet become plain text
        fix = lambda t: re.sub(r'\[([^\]]+)\]\(((?:p[12]-\d\d-\d\d|m-\d\d))\.html[^)]*\)', lambda m: m.group(0) if m.group(2) in hv else m.group(1), t)
        text, ht = fix(text), fix(ht)
        for t, md in notes_md.sections(text):
            pos = [s for s, _ in notes_md.sections(text)].index(t)
            plain = re.sub(r'\s+', ' ', re.sub(r'[#*`|>\-]{1,}|```\w*', ' ', md)).strip()
            idx.append({'u': f'learn/{lid}.html#s{pos}', 'h': t or meta['title'], 'p': 'Lesson: ' + meta['title'], 'x': plain[:700]})
        e1, s1 = solve_html(text, by, False)
        h1, s2 = solve_html(ht, by, True) if ht else ('', [])
        toc, art = notes_md.render_pair(e1, h1)
        # first the English cards (they come first in every pair), then the Hindi ones
        for hindi, store in ((False, s1), (True, s2)):
            for k, c in enumerate(store):
                qid = re.search(r'<!--q:(.+?)-->', c).group(1)
                c = c.replace(f'<!--q:{qid}-->', one_lang(by[qid][1], hindi))
                art = art.replace(f'<p>YYSOLVE{k}YY</p>', c, 1)
        rq, (om, oq) = per[lid], own.get(lid, ({}, []))
        paper = l['part'][1:] if l['part'] != 'm' else ''
        papers = len({m['id'] for m, _ in rq})
        info[lid] = (len(rq), len(oq))
        extra = ''
        bar = (f'<div class="rt"><button class="btn" type="button" data-hide>{two("Hide the answers", "उत्तर छिपाएँ", "span")}</button>' + '{t}</div>')
        if rq:
            toc = toc.replace('</ol>', f'<li><a href="#real">{two("Every real question on this topic", "इस विषय के सभी असली प्रश्न", "span")}</a></li></ol>')
            extra += (f'<section id="real" class="ql"><h2>{two("Every real question on this topic", "इस विषय के सभी असली प्रश्न", "span")}</h2><p>'
                      + two(f'{len(rq)} questions from {papers} papers, newest first, with the key and the reason. Read them straight through, or hide the answers and try each one.',
                            f'{papers} प्रश्नपत्रों के {len(rq)} प्रश्न, सबसे नए पहले, कुंजी और कारण के साथ। इन्हें सीधे पढ़ जाइए, या उत्तर छिपाकर हर प्रश्न ख़ुद हल कीजिए।', 'span') + '</p>'
                      + bar.replace('{t}', f'<a class="btn" href="../practice.html#l:{lid}">{two("Take them as a test", "टेस्ट की तरह दें", "span")}</a>'))
            last = None
            for m, q in rq:
                extra += qcard(m, q, last=last)
                last = q['p'] or None
            extra += '</section>'
        if oq:
            toc = toc.replace('</ol>', f'<li><a href="#practice">{two("Practice: our own questions", "अभ्यास: हमारे बनाए प्रश्न", "span")}</a></li></ol>')
            extra += (f'<section id="practice" class="ql"><h2>{two("Practice: our own questions", "अभ्यास: हमारे बनाए प्रश्न", "span")}</h2><p>'
                      + two(f'{len(oq)} questions written for this site, in the style of the papers. They are not past questions.',
                            f'इस साइट के लिए प्रश्नपत्रों की शैली में लिखे {len(oq)} प्रश्न। ये पिछले वर्षों के प्रश्न नहीं हैं।', 'span') + '</p>'
                      + bar.replace('{t}', f'<a class="btn" href="../practice.html#x:{lid}">{two("Take them as a test", "टेस्ट की तरह दें", "span")}</a>'))
            last = None
            for q in oq:
                extra += qcard(om, q, own=True, last=last)
                last = q['p'] or None
            extra += '</section>'
        uname = units[int(paper)][l['unit'] - 1] if paper else 'How to solve the paper'
        crumb = f'<div class="crumb"><a href="index.html#{l["part"]}-{l["unit"]:02d}">{two("All lessons", "सभी पाठ", "span")}</a> / ' + (two(f'Paper {paper}, unit {l["unit"]}: {E(uname)}', f'प्रश्नपत्र {paper}, इकाई {l["unit"]}: {i18n.hi(E(uname)) or E(uname)}', 'span') if paper else two(uname, 'प्रश्न कैसे हल करें', 'span')) + '</div>'
        chips = ''
        if rq: chips += f'<a href="#real">{two(f"{len(rq)} real questions", f"{len(rq)} असली प्रश्न", "span")}</a>'
        if oq: chips += f'<a href="#practice">{two(f"{len(oq)} practice questions", f"{len(oq)} अभ्यास प्रश्न", "span")}</a>'
        nid = f"{l['part']}-u{l['unit']:02d}"
        if paper: chips += f'<a href="../notes/{nid}.html">{two("Short notes of this unit", "इस इकाई के संक्षिप्त नोट्स", "span")}</a>'
        nav = ''
        if i: nav += f"<a class='btn' href='{have[i-1]['id']}.html'>← {two(E(have[i-1]['title']), E(have[i-1].get('hi') or ''), 'span')}</a>"
        if i + 1 < len(have): nav += f"<a class='btn pri' href='{have[i+1]['id']}.html'>{two(E(have[i+1]['title']), E(have[i+1].get('hi') or ''), 'span')} →</a>"
        done = f"<label class='tick'><input type='checkbox' data-k='learn:{lid}'><span>{two('I have read this lesson', 'मैंने यह पाठ पढ़ लिया', 'span')}</span></label>"
        page(f'learn/{lid}.html', meta['title'], f'''<!--nt--><main class="page">{crumb}<h1>{two(E(meta['title']), E(hm.get('title', '')), 'span')}</h1><p class="lede">{two(E(meta.get('desc', '')), E(hm.get('desc', '')), 'span')}</p><div class="lmeta">{chips}</div>
<div class="notes-wrap"><nav class="toc"><b>{two('In this lesson', 'इस पाठ में', 'span')}</b>{toc}</nav><article class="note">{art}{extra}{done}<div class="row" style="margin-top:20px">{nav}</div></article></div></main><!--/nt-->''', 'learn', 1, desc=meta.get('desc', ''))
        l['desc'] = meta.get('desc', '')
    asset('bank-pr.js', '(window.BANK=window.BANK||{}).pr=' + js([slim(m, q, units) for m, qs in prac for q in qs]) + ';')
    return have, idx, info, per


def slim(m, q, units):
    r = {k: q[k] for k in ('id', 'n', 'u', 't', 'q', 'o', 'a', 'ex')}
    r.update(s=units[int(m['paper'])][q['u'] - 1], l=q['l'], y='Practice', e='own')
    if q['b'] is not None: r['b'] = q['b']
    if q['p']: r['p'] = q['p']
    if q.get('h'): r['h'] = {k: v for k, v in q['h'].items() if v}
    return r
