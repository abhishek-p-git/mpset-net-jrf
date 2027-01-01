#!/usr/bin/env python3
"""Builds the whole site from data/. Run: python3 tools/build.py   (needs: pip install markdown)
Formats are described in docs/FORMAT.md. Every .html file in the root, notes/ and pyq/ is generated: never edit those by hand."""
import collections, datetime, hashlib, html, json, pathlib, re, shutil, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i18n, learn, notes_md
from qparse import parse, parse_hi

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / 'data'
E = html.escape
SITE = 'MP SET and UGC NET JRF: English'
MPSET, NETFROM = '2027-03-07', '2027-06-14'

P1 = ['Teaching Aptitude', 'Research Aptitude', 'Comprehension', 'Communication', 'Mathematical Reasoning and Aptitude', 'Logical Reasoning',
      'Data Interpretation', 'Information and Communication Technology', 'People, Development and Environment', 'Higher Education System']
P2 = ['Drama', 'Poetry', 'Fiction and Short Story', 'Non-Fictional Prose', 'Language, Pedagogy and English in Use', 'English in India',
      'Cultural Studies', 'Literary Criticism', 'Literary Theory', 'Research Methods and Materials']
UNITS = {1: P1, 2: P2}
CUT = 'To compare, UGC NET English cut-offs out of 300 (unreserved): JRF 186 in December 2025 and 226 in the June 2026 re-test; Assistant Professor 164 and 198. MP SET English: 194 in SET 2025.'

NAV = [('index.html', 'Home', 'होम', 'home'), ('learn/index.html', 'Learn', 'पाठ', 'learn'), ('notes/index.html', 'Notes', 'नोट्स', 'notes'), ('pyq/index.html', 'Past papers', 'पिछले प्रश्नपत्र', 'pyq'),
       ('practice.html', 'By unit', 'इकाई-वार', 'prac'), ('mock.html', 'Mocks', 'मॉक', 'mock'), ('revision.html', 'Revision', 'रिवीज़न', 'rev'), ('flashcards.html', 'Flashcards', 'फ़्लैशकार्ड', 'cards'),
       ('plan.html', 'Plan', 'योजना', 'plan'), ('syllabus.html', 'Syllabus', 'पाठ्यक्रम', 'syl'), ('exams.html', 'The exams', 'परीक्षाएँ', 'exams'), ('timeline.html', 'Timeline', 'समयरेखा', 'time'),
       ('trends.html', 'Trends', 'रुझान', 'trend'), ('search.html', 'Search', 'खोज', 'search')]


def ver():
    h = hashlib.sha1()
    for f in [ROOT / 'assets' / n for n in ('style.css', 'engine.js', 'qtext.js', 'site.js', 'srs.js', 'tools.js')] + sorted(x for x in D.rglob('*') if x.is_file()):
        h.update(f.read_bytes())
    return h.hexdigest()[:8]


def page(path, title, body, nav='', depth=0, scripts='', desc='', cls=''):
    b = '../' * depth
    links = ''.join(f'<a href="{b}{h}"{" class=on" if k == nav else ""}><span class="l-en">{E(t)}</span><span class="l-hi" lang="hi">{E(th)}</span></a>' for h, t, th, k in NAV)
    body = i18n.translate(body)
    foot = i18n.translate(f'''<p>Free study site for MP SET and UGC NET (Paper 1 and English). Not connected with MPPSC, NTA or UGC. Check every date and rule on their own sites before you act on it.</p><p><a class="d" href="{b}sources.html">Sources</a> · <a class="d" href="{b}backup.html">Back up my progress</a> · <a class="d" href="{b}updates.html">Updates</a></p>''')
    out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title>{f'<meta name="description" content="{E(desc)}">' if desc else ''}
<link rel="manifest" href="{b}manifest.webmanifest"><link rel="icon" href="{b}assets/icon-192.png"><link rel="apple-touch-icon" href="{b}assets/icon-180.png"><meta name="theme-color" content="#6B2A6E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hind:wght@400;500;600;700&family=Literata:ital,wght@0,400;0,700;1,400&family=Martel:wght@400;700&display=swap">
<link rel="stylesheet" href="{b}assets/style.css?v={V}"><script src="{b}assets/site.js?v={V}" data-base="{b}" data-v="{V}"></script></head><body class="lang-both {cls}"><script>SITE.early()</script>
<header class="site-h"><div class="in"><a class="brandmark" href="{b}index.html"><i></i>SET + NET English</a><nav class="site-nav" aria-label="Sections">{links}</nav><div class="ctl"><div class="langbar hdr-lang" role="group" aria-label="Language"><button data-lang="en">EN</button><button data-lang="hi" lang="hi">हिन्दी</button><button data-lang="both">EN + हिं</button></div><button class="theme" id="themeBtn" type="button" aria-label="Light or dark theme" title="Light or dark">◐</button></div></div></header>
{body}
<footer class="site-f">{foot}</footer>
{scripts}</body></html>'''
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(out, encoding='utf-8')
    PAGES.append(path)


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def asset(name, text):
    (ROOT / 'assets' / name).write_text(text, encoding='utf-8')


def short(meta):
    """'NET Dec 2025' style label for a question shown outside its paper"""
    e = 'MP SET' if meta['exam'] == 'MP SET' else 'NET'
    return f"{e} {meta.get('short') or meta['cycle']}"


# ------------------------------------------------------------------ questions
def load_papers():
    out = []
    mp = learn.bank.maps()
    for f in sorted(x for x in (D / 'pyq').glob('*.txt') if not x.name.endswith('.hi.txt')):
        meta, qs = parse(f)
        hf = f.with_name(f.stem + '.hi.txt')
        hq = parse_hi(hf, qs) if hf.exists() else {}
        paper = int(meta['paper'])
        pids, rows = {}, []
        for q in qs:
            r = {'id': f"{meta['id']}-{q['n']:03d}", 'n': q['n'], 'u': q['u'], 's': UNITS[paper][q['u'] - 1], 't': q['t'], 'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': q['ex']}
            if q['b'] is not None: r['b'] = q['b']
            if q['x']: r['x'] = 1; r['a'] = -1
            if q['p']:
                r['p'] = q['p']; r['pid'] = f"{meta['id']}:{pids.setdefault(q['p'], len(pids))}"
            r['l'] = q['l'] or (mp.get(r['id']) or [''])[0]
            if q['n'] in hq: r['h'] = {k: v for k, v in hq[q['n']].items() if v}
            rows.append(r)
        out.append((meta, rows))
    return out


def build_questions(papers):
    bank = {1: [], 2: []}
    for meta, rows in papers:
        p = int(meta['paper'])
        for r in rows:
            bank[p].append({**{k: v for k, v in r.items() if k != 'h'}, 'y': short(meta), 'e': 'set' if meta['exam'] == 'MP SET' else 'net', 'k': f"From {meta['title']}, question {r['n']}. Answer: {meta['key']}"})
        n = len(rows)
        full = 50 if p == 1 else 100
        kh = re.sub(r'<[^>]+>', '', html.unescape(i18n.hi(E(meta['key']))))
        t = {'id': meta['id'], 'title': meta['title'], 'title_hi': i18n.title(meta['title']), 'hi': 1, 'desc_hi': f"परीक्षा {i18n.title(meta['held'])} को हुई। असली प्रश्न, अपने शब्दों में। उत्तर: {kh}" if kh else '', 'desc': f"Held {meta['held']}. Real questions, reworded. Answers: {meta['key']}" + ('' if meta['complete'].lower().startswith('yes') else f" Not the whole paper: {re.sub('^no,? *', '', meta['complete'], flags=re.I)}."),
             'home': '../index.html', 'back': 'index.html', 'minutes': max(5, round(n * 1.2)), 'neg': 0, 'mark': 2, 'cut': CUT if p == 2 or n > 60 else '', 'subject': '', 'questions': rows}
        asset(f"q-{meta['id']}.js", f'window.T={js(t)};')
        sb = '<script src="../assets/srs.js?v={v}"></script><script src="../assets/qtext.js?v={v}"></script><script src="../assets/engine.js?v={v}"></script><script src="../assets/q-{i}.js?v={w}"></script><script>SN.start(T)</script>'.format(v=V, i=meta['id'], w=hashlib.sha1(js(t).encode()).hexdigest()[:8])
        page(f"pyq/{meta['id']}.html", meta['title'], '<div id="app"><div class="wrap"><p class="muted">Loading the paper…</p></div></div>', 'pyq', 1, sb, f"{meta['title']}: {n} real questions as a test with answers and explanations")
    for p in (1, 2):
        asset(f'bank-p{p}.js', f'(window.BANK=window.BANK||{{}}).p{p}={js(bank[p])};')
        asset(f'bank-p{p}-hi.js', f'(window.BANKHI=window.BANKHI||{{}}).p{p}={js({r["id"]: r["h"] for m, rows in papers if int(m["paper"]) == p for r in rows if "h" in r})};')
    return bank


def paper_row(meta, rows, best=True):
    n = len(rows)
    part = '' if meta['complete'].lower().startswith('yes') else f" · {E(re.sub('^no,? *', '', meta['complete'], flags=re.I))}"
    src = f"<a class='btn' href='{E(meta['source'])}'>Where we read it</a>" if meta['source'].startswith('http') else ''
    return (f"<div class='tr' data-done='{meta['id']}'><span class='bub'></span><div><!--nt--><a class='nm' href='{meta['id']}.html'>{learn.two(E(meta['title']), E(i18n.title(meta['title'])), 'span')}</a><!--/nt-->"
            f"<!--nt--><div class='ds'>{learn.two(('Paper 1' if meta['paper'] == '1' else 'English') + ' · held ' + E(meta['held']) + f' · {n} questions{part}.', ('प्रश्नपत्र 1' if meta['paper'] == '1' else 'अंग्रेज़ी') + ' · ' + E(i18n.title(meta['held'])) + f' · {n} प्रश्न' + (' · ' + i18n.hi(part[3:]) if part else '') + '।', 'span')} <b class='best'></b></div><div class='ds'>{learn.two('Answers: ' + E(meta['key']), 'उत्तर: ' + i18n.hi(E(meta['key'])) if i18n.hi(E(meta['key'])) else '', 'span')}</div><!--/nt--></div>"
            f"<div class='acts'><a class='btn pri' href='{meta['id']}.html'>Take it</a>{src}</div></div>")


def build_pyq_index(papers):
    cyc = json.loads((D / 'cycles.json').read_text(encoding='utf-8'))
    by = collections.defaultdict(list)
    for m, r in papers:
        by[(m['exam'], m['cycle'])].append((m, r))
    nq = sum(len(r) for _, r in papers)
    h = [f'''<main class="page"><h1>Past papers, year by year</h1><p class="lede">Every UGC NET and MP SET sitting from 2017 to 2026, and the UGC NET English papers back to 2011. Papers marked “Take it” are here as timed tests: {len(papers)} papers, {nq:,} real questions, each with the answer and a short explanation. We reworded the questions, so use the official booklet when you want the exact print.</p>
<div class="callout"><div class="ct">Who publishes what</div><p>UGC published its question booklets up to July 2018. NTA, which runs NET since December 2018, publishes final answer keys but usually not the papers, so later papers come from pages that collected candidates’ response sheets. MPPSC publishes the MP SET papers.</p><p>Some keyed answers look wrong to us: <a href="../doubts.html">see them on one page</a>.</p></div>''']
    used = set()
    for y in cyc['years']:
        h.append(f"<section class='sec' id='y{y['year']}'><div class='ym'><h3>{y['year']}</h3>")
        for c in y['cycles']:
            key = (c['exam'], c['cycle'])
            got = by.get(key, [])
            used.add(key)
            lk = ''.join(f"<a class='btn' href='{E(l[1])}'>{E(l[0])}</a>" for l in c.get('links', []))
            h.append(f"<!--nt--><div class='tl-g'>{learn.two(E(c['exam']) + ' · ' + E(c['cycle']), E(i18n.title(c['exam'] + ' · ' + c['cycle'])), 'span')}</div><!--/nt--><div class='tr'><span></span><div class='ds'>{E(c['note'])}</div><div class='acts'>{lk}</div></div>")
            got.sort(key=lambda x: (x[0]['paper'] == '1', x[0]['id']))
            h += [paper_row(m, r) for m, r in got]
        h.append('</div></section>')
    for k, v in by.items():
        if k not in used:
            raise SystemExit(f'cycles.json has no entry for {k}')
    h.append(cyc['foot'] + '</main>')
    page('pyq/index.html', 'Past papers 2011 to 2026: UGC NET and MP SET English, Paper 1', ''.join(h), 'pyq', 1)


# ------------------------------------------------------------------ notes
def load_notes():
    out = []
    for f in sorted((D / 'notes').glob('*.md')):
        if f.name.endswith('.hi.md'):
            continue
        meta, text = notes_md.split_front(f.read_text(encoding='utf-8'))
        hi = f.with_name(f.stem + '.hi.md')
        ht = notes_md.split_front(hi.read_text(encoding='utf-8')) if hi.exists() else (None, '')
        out.append((f.stem, meta, text, ht))
    return out


def build_notes(notes, bank):
    idx = []
    cnt = collections.Counter((p, q['u']) for p in (1, 2) for q in bank[p])
    for i, (nid, meta, text, (hm, ht)) in enumerate(notes):
        toc, body = notes_md.render_pair(text, ht)
        secs = [t for t, _ in notes_md.sections(text) if t]
        for t, md in notes_md.sections(text):
            pos = [s for s, _ in notes_md.sections(text)].index(t)
            plain = re.sub(r'\s+', ' ', re.sub(r'[#*`|>\-]{1,}|```\w*', ' ', md)).strip()
            for a in range(0, max(1, len(plain)), 1400):
                idx.append({'u': f'notes/{nid}.html#s{pos}', 'h': t or meta['title'], 'p': meta['title'], 'x': plain[a:a + 1500]})
        u, p = meta.get('unit'), meta.get('paper')
        more = ''
        if u and cnt.get((int(p), int(u))):
            more = f"<div class='qz'><span>Now test it:</span> <a class='btn pri' href='../practice.html#p{p}u{u}'>Real questions on this unit ({cnt[(int(p), int(u))]})</a> <a class='btn' href='../learn/index.html#p{p}-{int(u):02d}'>Lessons on this unit</a></div>"
        hsec = [t for t, _ in notes_md.sections(ht) if t] if ht else []
        ticks = '<!--nt-->' + ''.join(f"<label class='tick'><input type='checkbox' data-k='note:{nid}:{k}'><span>{learn.two(E(s), E(hsec[k]) if k < len(hsec) else '', 'span')}</span></label>" for k, s in enumerate(secs)) + '<!--/nt-->'
        nav = ''
        nt = lambda x: learn.two(E(x[1]['title']), E((x[3][0] or {}).get('title', '')), 'span')
        if i: nav += f"<!--nt--><a class='btn' href='{notes[i-1][0]}.html'>← {nt(notes[i-1])}</a><!--/nt-->"
        if i + 1 < len(notes): nav += f"<!--nt--><a class='btn' href='{notes[i+1][0]}.html'>{nt(notes[i+1])} →</a><!--/nt-->"
        two = learn.two
        hm = hm or {}
        page(f'notes/{nid}.html', meta['title'], f'''<main class="page"><div class="crumb"><a class="d" href="index.html">All notes</a></div><!--nt--><h1>{two(E(meta['title']), E(hm.get('title', '')), 'span')}</h1><p class="lede">{two(E(meta.get('desc', '')), E(hm.get('desc', '')), 'span')}</p>
<div class="notes-wrap"><nav class="toc"><b>{two('On this page', 'इस पृष्ठ पर', 'span')}</b>{toc}</nav><article class="note">{body}<!--/nt-->{more}<h2>What I have read</h2>{ticks}<div class="row" style="margin-top:20px">{nav}</div></article></div></main>''', 'notes', 1, desc=meta.get('desc', ''))
    h = ['<main class="page"><h1>Notes</h1><p class="lede">Written for these two exams, in our own words, unit by unit. Each unit ends with the real questions asked on it.</p>']
    for title, sel in (('Paper 2: English', lambda m: m.get('paper') == '2'), ('Quick tables for English', lambda m: m.get('paper') == 'ref'), ('Paper 1: teaching and research aptitude', lambda m: m.get('paper') == '1')):
        ns = [(n, m, (h[0] or {})) for n, m, _, h in notes if sel(m)]
        if ns:
            h.append(f"<section class='sec'><h2>{title}</h2><div class='nl'>" + ''.join(f"<!--nt--><a href='{n}.html'><b>{learn.two(E(m['title']), E(hm.get('title', '')), 'span')}</b><span class='d'>{learn.two(E(m.get('desc', '')), E(hm.get('desc', '')), 'span')}</span></a><!--/nt-->" for n, m, hm in ns) + '</div></section>')
    if len(h) == 1:
        h.append('<div class="empty">The notes are being written and appear here unit by unit.</div>')
    page('notes/index.html', 'Notes: Paper 1 and English', ''.join(h) + '</main>', 'notes', 1)
    return idx


def build_learn_index(lessons, info):
    two = learn.two
    nr, np = sum(a for a, _ in info.values()), sum(b for _, b in info.values())
    h = [f'''<main class="page"><h1>Learn, topic by topic</h1><p class="lede">{len(lessons)} lessons. Each one teaches its topic from the start, shows how it is asked and how to solve it, works real questions step by step, and ends with every real question on the topic and practice of our own.</p>
<div class="tb-top"><div class="tb-prog"><!--nt-->{two('Lessons read', 'पढ़े गए पाठ', 'span')}: <b data-prog='learn:'></b><!--/nt--></div></div>''']
    for part, head in (('m', 'Start here: how to solve the paper'), ('p2', 'Paper 2: English'), ('p1', 'Paper 1: teaching and research aptitude')):
        ls = [l for l in lessons if l['part'] == part]
        if not ls:
            continue
        h.append(f"<section class='sec'><h2>{head}</h2>")
        for u in sorted({l['unit'] for l in ls}):
            if part != 'm':
                h.append(f"<h3 id='{part}-{u:02d}'>{u}. {E(UNITS[int(part[1])][u - 1])}</h3>")
            h.append("<!--nt--><div class='lun'>" + ''.join(
                f"<label class='tick'><input type='checkbox' data-k='learn:{l['id']}'><span><a href='{l['id']}.html'>{two(E(l['title']), E(l['hi']), 'span')}</a>"
                f"<span class='c'>{two(f'{info[l["id"]][0]} real, {info[l["id"]][1]} practice', f'{info[l["id"]][0]} असली, {info[l["id"]][1]} अभ्यास', 'span') if sum(info[l['id']]) else ''}</span></span></label>"
                for l in ls if l['unit'] == u) + '</div><!--/nt-->')
        h.append('</section>')
    page('learn/index.html', 'Learn: lessons on every topic of Paper 1 and English', ''.join(h) + '</main>', 'learn', 1, desc='Lessons with methods, worked past questions and practice for UGC NET and MP SET')


# ------------------------------------------------------------------ pages
def md_page(name, nav):
    st = lambda t: re.sub(r'\[\[(ok|tent|wait)\]\]', lambda m: {'ok': '<span class="st-ok">Confirmed</span>', 'tent': '<span class="st-tent">Tentative</span>', 'wait': '<span class="st-wait">Not announced</span>'}[m.group(1)], t)
    sh = lambda t: re.sub(r'\[\[(ok|tent|wait)\]\]', lambda m: {'ok': '<span class="st-ok">पक्की</span>', 'tent': '<span class="st-tent">संभावित</span>', 'wait': '<span class="st-wait">घोषित नहीं</span>'}[m.group(1)], t)
    f = D / 'pages' / f'{name}.md'
    hf = D / 'pages' / f'{name}.hi.md'
    meta, text = notes_md.split_front(f.read_text(encoding='utf-8'))
    hm, ht = notes_md.split_front(hf.read_text(encoding='utf-8')) if hf.exists() else ({}, '')
    _, body = notes_md.render_pair(st(text), sh(ht))
    page(f'{name}.html', meta['title'], f'<!--nt--><main class="page doc"><h1>{learn.two(E(meta["title"]), E(hm.get("title", "")), "span")}</h1><p class="lede">{learn.two(E(meta.get("desc", "")), E(hm.get("desc", "")), "span")}</p>{body}</main><!--/nt-->', nav, desc=meta.get('desc', ''))


def build_syllabus(bank, notes):
    have = {n for n, *_ in notes}
    syl = json.loads((D / 'syllabus.json').read_text(encoding='utf-8'))
    cnt = collections.Counter((p, q['u']) for p in (1, 2) for q in bank[p])
    h = [f'<main class="page"><h1>Full syllabus, both papers</h1><p class="lede">{E(syl["lede"])}</p>{syl["intro"]}']
    for p in (2, 1):
        h.append(f"<section class='sec' id='p{p}'><h2>{E(syl['p%d' % p]['title'])}</h2><p class='sub'><!--nt-->{i18n.bi(E(syl['p%d' % p]['sub']))} {learn.two('You have ticked', 'आपने पढ़े', 'span')}: <b data-prog='syl:p{p}-'></b><!--/nt--></p>")
        for i, u in enumerate(syl['p%d' % p]['units'], 1):
            nid = f'p{p}-u{i:02d}'
            lk = (f"<a href='notes/{nid}.html'>Notes</a> · " if nid in have else '') + (f"<a href='practice.html#p{p}u{i}'>{cnt[(p, i)]} real questions</a>" if cnt[(p, i)] else '')
            h.append(f"<div class='unit' id='p{p}u{i}'><h3><span>{i}. {E(u['name'])}</span><span class='small'>{lk}</span></h3>" + (f"<p class='small muted'>{E(u['note'])}</p>" if u.get('note') else '') +
                     ''.join(f"<label class='tick'><input type='checkbox' data-k='syl:p{p}-{i}-{k}'><span>{E(t)}</span></label>" for k, t in enumerate(u['topics'])) + '</div>')
        h.append('</section>')
    page('syllabus.html', 'Full syllabus: UGC NET and MP SET, Paper 1 and English', ''.join(h) + '</main>', 'syl')


def build_timeline():
    tl = json.loads((D / 'timeline.json').read_text(encoding='utf-8'))
    tag = {'ok': '<span class="st-ok">Confirmed</span>', 'tent': '<span class="st-tent">Tentative</span>', 'wait': '<span class="st-wait">Not announced</span>', '': ''}
    h = f'<main class="page"><h1>Timeline</h1><p class="lede">{E(tl["lede"])}</p>'
    for s in tl['sections']:
        h += f"<section class='sec'><h2>{E(s['title'])}</h2><p class='sub'>{E(s.get('sub', ''))}</p><div class='card'><ul class='tline'>" + ''.join(
            f"<li><div class='d'>{E(x[0])}</div><div>{tag[x[1]]} <b>{E(x[2])}</b><div class='small muted'>{E(x[3])}</div></div></li>" for x in s['items']) + '</ul></div></section>'
    page('timeline.html', 'Timeline: MP SET 2027 and UGC NET', h + '</main>', 'time')


def inline(t):
    def keep(m):
        f = m.group(2).split('#')[0]
        ok = not re.match(r'(pyq|notes)/', f) or f in PAGES or f.endswith('index.html')
        return m.group(0) if ok else (m.group(1) if m.group(1) != 'notes' else 'notes soon')
    return notes_md._inline(re.sub(r'\[([^\]]+)\]\(([^)]+)\)', keep, t))


def plan_item(t, LN):
    """a line of the plan: a text, or ["L", lesson ids]"""
    if isinstance(t, str):
        return i18n.bi(inline(t))
    ids = t[1:]
    en = ', '.join(f"<a href='learn/{i}.html'>{E(LN[i]['title'])}</a>" for i in ids)
    hi = ', '.join(f"<a href='learn/{i}.html'>{E(LN[i].get('hi') or LN[i]['title'])}</a>" for i in ids)
    a, b = {'m': ('Method', 'तरीका'), 'p1': ('Paper 1', 'प्रश्नपत्र 1'), 'p2': ('English', 'अंग्रेज़ी')}[ids[0].split('-')[0]]
    return learn.two(f'<strong>{a}:</strong> {en}', f'<strong>{b}:</strong> {hi}', 'span')


def build_plan(lessons):
    LN = {l['id']: l for l in lessons}
    P = json.loads((D / 'plan.json').read_text(encoding='utf-8'))
    h = [f"<main class='page'><h1>The plan</h1><p class='lede'>{E(P['lede'])}</p>{P['intro']}<div class='tb-top'><div class='tb-prog'><span>Done: <b data-prog='plan:'></b></span></div><a class='btn pri' href='#today' id='tdy'>Go to today</a></div>"]
    d0 = datetime.date.fromisoformat(P['start'])
    n = 0
    for w in P['weeks']:
        a = d0 + datetime.timedelta(days=n)
        b = a + datetime.timedelta(days=len(w['days']) - 1)
        h.append(f"<section class='sec'><h2>{E(w['title'])}</h2><p class='sub'>{a.day} {a:%b} to {b.day} {b:%b}. {E(w['goal'])}</p>")
        for items in w['days']:
            d = d0 + datetime.timedelta(days=n)
            n += 1
            h.append(f"<div class='wk' data-day='{d.isoformat()}' style='padding:6px 14px 10px'><b>{d:%A} {d.day} {d:%b}</b>" + ''.join(
                f"<label class='tick'><input type='checkbox' data-k='plan:{d.isoformat()}:{k}'><!--nt--><span>{plan_item(t, LN)}</span><!--/nt--></label>" for k, t in enumerate(items)) + '</div>')
        h.append('</section>')
    h.append(f"<section class='sec'><h2>{E(P['after']['title'])}</h2><p class='sub'>{E(P['after']['sub'])}</p><div class='card'><table><tr><th>Weeks</th><th>English</th><th>Paper 1</th><th>Tests</th></tr>" + ''.join(
        '<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in P['after']['rows']) + f"</table></div>{P['after']['foot']}</section></main>")
    sc = '''<script>document.addEventListener('DOMContentLoaded',function(){var t=SITE.iso(new Date()),e=document.querySelector('[data-day="'+t+'"]');if(e){e.id='today';e.style.borderColor='var(--brand)';e.style.borderWidth='2px';if(location.hash==='#today')e.scrollIntoView({block:'center'});document.getElementById('tdy').onclick=function(v){v.preventDefault();e.scrollIntoView({block:'center',behavior:'smooth'})}}else document.getElementById('tdy').style.display='none'})</script>'''
    page('plan.html', 'Day-by-day plan to MP SET and UGC NET', ''.join(h), 'plan', scripts=sc)
    days, n = {}, 0
    for w in P['weeks']:
        for items in w['days']:
            days[(d0 + datetime.timedelta(days=n)).isoformat()] = [plan_item(t, LN) for t in items]
            n += 1
    asset('plan-days.js', f'window.PLAN={js(days)};')


def tool_page(path, title, nav, body, call, extra=''):
    sb = ''.join(f'<script src="assets/{s}.js?v={V}"></script>' for s in ('srs', 'qtext', 'engine')) + f'<script>window.UNITS={js({"p1": P1, "p2": P2})};window.CUT={js(CUT)};window.SHARE2={js(SHARE2)};</script>' + f'<script>window.HI={js(tool_hi())};</script>' + extra + f'<script src="assets/tools.js?v={V}"></script><script>document.addEventListener("DOMContentLoaded",function(){{{call}}})</script>'
    page(path, title, f'<main class="page" id="top"><h1>{E(title)}</h1>{body}</main><div id="app"></div>', nav, scripts=sb)


def tool_hi():
    """Hindi for every t('...') in tools.js, and for the unit names"""
    src = (ROOT / 'assets' / 'tools.js').read_text(encoding='utf-8')
    ks = [k.replace("\\'", "'") for k in re.findall(r"\btp?\('((?:[^'\\]|\\.)*)'", src)] + P1 + P2
    out = {}
    for k in dict.fromkeys(ks):
        if h := i18n.HI.get(E(k, quote=False)):
            out[k] = html.unescape(h)
        else:
            i18n.MISSING.setdefault(E(k, quote=False), 1)
    return out


def seg(name, opts):
    return '<div class="filters" role="group">' + ''.join(f'<button data-o="{name}" data-v="{v}">{E(t)}</button>' for v, t in opts) + '</div>'


def build_tools(bank):
    tool_page('practice.html', 'Practise by unit', 'prac', '<p class="lede">Every real question on the site, sorted by syllabus unit, with how you are doing on each.</p><div class="card">' +
              seg('p', [(2, 'Paper 2: English'), (1, 'Paper 1')]) + seg('which', [('new', 'New to me'), ('wrong', 'I got wrong'), ('any', 'Any')]) + seg('ex', [('all', 'Both exams'), ('net', 'UGC NET only'), ('set', 'MP SET only')]) +
              seg('n', [(10, '10 questions'), (25, '25'), (50, '50')]) + '<div id="weak" style="margin-top:10px"></div></div><div class="tl" id="list" style="margin-top:16px"></div>',
              "var m=location.hash.match(/^#p([12])u(\\d+)/);if(m){var o=SITE.get('sn-practice',{which:'new',n:25,ex:'all'});o.p=+m[1];SITE.set('sn-practice',o)}PRACTICE()", f'<script src="assets/lessons.js?v={V}"></script>')
    tool_page('mock.html', 'Mock papers', 'mock', f'''<p class="lede">A fresh paper each time, made only of real past questions in the usual share of each unit. No mark is taken off for a wrong answer in either exam, so answer everything.</p>
<div class="today"><button class="tile go" data-m="full"><span class="t">Full mock, 150 questions</span><span class="d">3 hours, Paper 1 and English together, like the real sitting</span></button><button class="tile" data-m="2"><span class="t">Paper 2 only</span><span class="d">About 100 English questions, 2 hours</span></button><button class="tile" data-m="1"><span class="t">Paper 1 only</span><span class="d">About 50 questions, 1 hour</span></button></div>
<p class="muted" style="margin-top:16px">Close to the exam, take whole real papers instead: <a href="pyq/index.html">past papers, year by year</a>.</p>''', 'MOCK()')
    tool_page('revision.html', 'Revision', 'rev', '<p class="lede">Every question you get wrong comes back the next day, then after 3, 7 and 21 days, until you know it.</p><div class="filters" id="tabs"></div><div class="row" id="acts"></div><div id="list"></div>', 'REVISION()')
    tool_page('search.html', 'Search', 'search', '<p class="lede">Search the notes and every past question at once.</p><div class="toolbar"><input type="search" id="q" placeholder="Try: Aristotle, hyperreality, ICT, Dryden" autofocus></div><div id="out"></div>', 'SEARCH()', f'<script src="assets/notes-index.js?v={V}"></script>')
    decks = []
    read = lambda f: [[a.strip(), b.strip()] for a, b in (l.split('|', 1) for l in f.read_text(encoding='utf-8').splitlines() if '|' in l and not l.startswith('#'))]
    for f in sorted(x for x in (D / 'cards').glob('*.txt') if not x.name.endswith('.hi.txt')):
        d = {'id': f.stem, 't': f.read_text(encoding='utf-8').split('\n', 1)[0].split(':', 1)[1].strip(), 'c': read(f)}
        hf = f.with_name(f.stem + '.hi.txt')
        if hf.exists():
            d['th'] = hf.read_text(encoding='utf-8').split('\n', 1)[0].split(':', 1)[1].strip()
            d['h'] = read(hf)
            if len(d['h']) != len(d['c']): raise SystemExit(f'{hf.name}: {len(d["h"])} cards, {len(d["c"])} in English')
        decks.append(d)
    asset('decks.js', f'window.DECKS={js(decks)};')
    if decks:
        tool_page('flashcards.html', 'Flashcards', 'cards', f'<p class="lede">{sum(len(d["c"]) for d in decks):,} cards. What you know comes back later and later; what you miss comes back tomorrow.</p><div class="filters" id="decks"></div><div class="fc" id="fc"></div><p class="kbd">Keys: space shows the answer, 1 = not yet, 2 = I knew it.</p>', 'CARDS_PAGE()', f'<script src="assets/decks.js?v={V}"></script>')
    else:
        page('flashcards.html', 'Flashcards', '<main class="page"><h1>Flashcards</h1><div class="empty">The cards are made from the notes and appear here with them.</div></main>', 'cards')
    tool_page('backup.html', 'Back up my progress', '', '<p class="lede">Your scores, ticks and mistakes are kept only in this browser. Save them to a file, then open the file here on another phone or computer.</p><div class="card"><div class="row"><button class="btn pri" id="dl">Save my progress to a file</button><label class="btn">Restore from a file<input type="file" id="up" accept="application/json" hidden></label></div><p id="msg" role="status"></p></div>', 'BACKUP()')


def build_doubts(papers):
    """Every question whose explanation says "Check:": the key is kept, and the reader is told why it looks doubtful."""
    got = [(m, [q for q in r if 'Check:' in q['ex']]) for m, r in papers]
    n, tot = sum(len(r) for _, r in got), sum(len(r) for _, r in papers)
    h = [f"<main class='page'><h1>Answers to treat with care</h1><p class='lede'>{n} of the {tot:,} past questions here have a keyed answer that looks doubtful to us, or an option list with a fault. The tests follow the key we read, because the key decides the marks. This page says why each one looks doubtful.</p>"]
    for m, r in sorted((x for x in got if x[1]), key=lambda x: x[0]['sort'], reverse=True):
        h.append(f"<!--nt--><section class='sec'><h2><a href='pyq/{m['id']}.html'>{learn.two(E(m['title']), E(i18n.title(m['title'])), 'span')}</a></h2><ul>")
        for q in r:
            a = 'dropped' if q.get('x') else 'key ' + ' or '.join('abcd'[k] for k in [q['a']] + ([] if q.get('b') is None else [q['b']] if isinstance(q['b'], int) else q['b']))
            c = q['ex'].split('Check:', 1)[1].strip()
            x = (q.get('h') or {}).get('ex', '')
            x = re.split(r'(?:जाँच|जांच|Check)\s*:', x, maxsplit=1)[1].strip() if re.search(r'(?:जाँच|जांच|Check)\s*:', x) else ''
            h.append('<li>' + learn.two(f"<b>Question {q['n']}</b>, {inline(E(q['t']))} ({a}). {inline(E(c[0].upper() + c[1:]))}", f"<b>प्रश्न {q['n']}</b> ({a.replace('key', 'कुंजी').replace('dropped', 'हटाया गया').replace(' or ', ' या ')}). {inline(E(x))}" if x else '', 'div') + '</li>')
        h.append('</ul></section><!--/nt-->')
    page('doubts.html', 'Answers to treat with care', ''.join(h) + '</main>', 'pyq')


def build_trends(papers):
    h = ['<main class="page"><h1>What the papers ask</h1><p class="lede">Counted from the real questions on this site. The unit of each question is our own reading, so treat small differences as noise.</p>']
    for p in (2, 1):
        ps = [(m, r) for m, r in papers if int(m['paper']) == p and len(r) >= (60 if p == 2 else 30)]
        if not ps:
            continue
        ps.sort(key=lambda x: x[0]['sort'] if 'sort' in x[0] else x[0]['id'])
        tot = collections.Counter(q['u'] for _, r in ps for q in r)
        n = sum(tot.values())
        h.append(f"<section class='sec'><h2>{'Paper 2: English' if p == 2 else 'Paper 1'}</h2><p class='sub'>{n:,} questions in {len(ps)} papers. Average questions per paper of {100 if p == 2 else 50}:</p><div class='card'>")
        full = 100 if p == 2 else 50
        mx = max(tot.values())
        for u, c in sorted(tot.items(), key=lambda x: -x[1]):
            h.append(f"<div class='hbar'><span>{E(UNITS[p][u-1])}</span><span><i style='width:{c / mx * 100:.0f}%'></i></span><b>{c / n * full:.1f}</b></div>")
        h.append("</div><h3>Paper by paper</h3><div class='card' style='overflow-x:auto'><table class='heat'><tr><th></th>" + ''.join(f'<th>U{i}</th>' for i in range(1, 11)) + '</tr>')
        for m, r in reversed(ps):
            c = collections.Counter(q['u'] for q in r)
            h.append(f"<tr><td class='l'><!--nt--><a href='pyq/{m['id']}.html'>{E(short(m))}</a><!--/nt--></td>" + ''.join(f"<td style='background:color-mix(in srgb,var(--brand) {min(80, round(c[i] / len(r) * 260))}%,var(--card));color:{'var(--card)' if c[i] / len(r) > .19 else 'var(--ink)'}'>{c[i]}</td>" for i in range(1, 11)) + '</tr>')
        h.append('</table></div>')
        top = collections.Counter(re.split(r'[,:;]', q['t'])[0].strip() for _, r in ps for q in r)
        seen = [(t, c) for t, c in top.most_common(40) if c >= 3]
        if seen:
            h.append("<h3>Names and topics that keep coming back</h3><div class='chips'><!--nt-->" + ''.join(f"<a class='tag' style='text-decoration:none' href='search.html?q={E(t)}'>{E(t)} · {c}</a>" for t, c in seen) + '<!--/nt--></div>')
        h.append('</section>')
    page('trends.html', 'Trends: what UGC NET and MP SET ask', ''.join(h) + '</main>', 'trend')


def build_home(papers, notes, bank, lessons, linfo):
    nq = sum(len(r) for _, r in papers)
    q1, q2 = len(bank[1]), len(bank[2])
    body = f'''<main class="page"><h1>MP SET and UGC NET JRF, in one place</h1><p class="lede">Paper 1 and English: a lesson on every topic, notes, a day-by-day plan, and sixteen years of real papers as timed tests, in Hindi and English.</p>
<div class="cds"><div class="cd k"><div class="cd-num" data-left="{MPSET}"></div><div class="cd-lab">days to MP SET 2027</div><div class="cd-meta">Sunday 7 March 2027. <b>Tentative</b>: the date is in MPPSC's calendar of 20 November 2026, and the notification is not out.</div></div>
<div class="cd"><div class="cd-num" data-left="{NETFROM}"></div><div class="cd-lab">days to mid-June, the usual NET window</div><div class="cd-meta"><b>No date announced</b> for UGC NET June 2027. The last June exams began between 13 and 25 June.</div></div></div>
<section class="sec"><h2>Today</h2><div class="card" id="td"><p class="muted">The plan starts on 1 January 2027.</p></div></section>
<section class="sec"><h2>Start here</h2><div class="today">
<a class="tile go" href="learn/index.html"><span class="t">Learn, topic by topic</span><span class="d">{len(lessons)} lessons with methods, worked past questions and practice</span></a>
<a class="tile" href="plan.html#today"><span class="t">The plan</span><span class="d">Day by day to 7 March, then week by week to NET</span></a>
<a class="tile" href="pyq/index.html"><span class="t">Past papers, 2011 to 2026</span><span class="d">{len(papers)} papers here as tests, {nq:,} questions</span></a>
<a class="tile" href="notes/index.html"><span class="t">Notes</span><span class="d">{len(notes)} pages: English, Paper 1 and quick tables</span></a>
<a class="tile" href="syllabus.html"><span class="t">Full syllabus</span><span class="d">Both papers, with ticks for what you have covered</span></a>
<a class="tile" href="exams.html"><span class="t">The two exams</span><span class="d">Pattern, eligibility, cut-offs, and how JRF differs from NET</span></a>
<a class="tile" href="timeline.html"><span class="t">Timeline</span><span class="d">What is confirmed, tentative or not announced</span></a>
<a class="tile" href="practice.html"><span class="t">Practise by unit</span><span class="d">English {q2:,} questions, Paper 1 {q1:,}</span></a>
<a class="tile" href="mock.html"><span class="t">Mock papers</span><span class="d">A new 150-question paper each time</span></a>
<a class="tile" href="revision.html"><span class="t">Revision</span><span class="d">Your mistakes come back until you know them</span></a>
<a class="tile" href="flashcards.html"><span class="t">Flashcards</span><span class="d">Authors, works, theory terms, dates</span></a>
<a class="tile" href="trends.html"><span class="t">Trends</span><span class="d">Which units and names keep coming back</span></a>
<a class="tile" href="search.html"><span class="t">Search</span><span class="d">Notes and every question at once</span></a></div></section>
<section class="sec"><h2>How you are doing</h2><div class="cols2"><div class="card"><h3>Paper 2: English</h3><div id="pr2"></div></div><div class="card"><h3>Paper 1</h3><div id="pr1"></div></div></div></section></main>'''
    um = {1: collections.defaultdict(list), 2: collections.defaultdict(list)}
    sc = f'''<script src="assets/srs.js?v={V}"></script><script src="assets/plan-days.js?v={V}"></script><script>document.addEventListener('DOMContentLoaded',function(){{
var U={js({"1": P1, "2": P2})},HU={js({u: html.unescape(i18n.hi(E(u))) for u in P1 + P2})},t=SITE.iso(new Date()),p=PLAN[t],T=SITE.get('sn-ticks',{{}}),e=document.getElementById('td'),W=SITE.get('sn-wrong',{{}}),due=SRS.dueIds(W).length;
if(p)e.innerHTML=p.map(function(x,k){{var id='plan:'+t+':'+k;return '<label class="tick'+(T[id]?' ok':'')+'"><input type="checkbox" data-t="'+id+'"'+(T[id]?' checked':'')+'><span>'+x+'</span></label>'}}).join('');
else if(t>'{MPSET}')e.innerHTML='<p>MP SET day has passed. The <a href="plan.html">weekly plan to UGC NET</a> takes over.</p>';
if(due)e.innerHTML+='<p style="margin-bottom:0"><a class="btn pri" href="revision.html">Revise '+due+' due today</a></p>';
e.querySelectorAll('[data-t]').forEach(function(i){{i.onchange=function(){{var T=SITE.get('sn-ticks',{{}}),k=i.getAttribute('data-t');if(i.checked)T[k]=Date.now();else delete T[k];SITE.set('sn-ticks',T);i.closest('.tick').classList.toggle('ok',i.checked)}}}});
var ST=SITE.get('sn-stats',{{}});[1,2].forEach(function(p){{var h=U[p].map(function(n){{var s=ST[n];if(!s||!(s.c+s.w))return '';var v=Math.round(s.c/(s.c+s.w)*100);return '<div class="pg"><span>'+(HU[n]?'<span class="l-en">'+n+'</span><span class="l-hi" lang="hi">'+HU[n]+'</span>':n)+'</span><div class="bar"><span style="width:'+v+'%"></span></div><b>'+v+'%</b></div>'}}).join('');document.getElementById('pr'+p).innerHTML=h||'<p class="empty"><span class="l-en">Take a test and your score in each unit shows here.</span><span class="l-hi sub" lang="hi">कोई टेस्ट दीजिए, हर इकाई में आपका अंक यहाँ दिखेगा।</span></p>'}});
}});</script>'''
    page('index.html', SITE, body, 'home', scripts=sc, desc='Free study site for MP SET and UGC NET JRF in English literature: lessons, notes, plan and past papers from 2011 to 2026, in Hindi and English.')


def build_pwa():
    (ROOT / 'manifest.webmanifest').write_text(json.dumps({'name': 'MP SET and UGC NET English', 'short_name': 'SET + NET', 'start_url': './index.html', 'scope': './', 'display': 'standalone', 'background_color': '#F4F4F8', 'theme_color': '#6B2A6E',
        'icons': [{'src': 'assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}, indent=1))
    (ROOT / 'sw.js').write_text('''/* Keeps a copy of every page you open, so it opens again without internet. Online, the newest page always wins. */
var C = 'sn-pages-v1', SC = self.registration.scope;
function key(u) { u = new URL(u); u.search = ''; u.hash = ''; if (u.pathname.slice(-1) === '/') u.pathname += 'index.html'; return u.href; }
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return /^sn-/.test(x) && x !== C; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET' || e.request.url.indexOf(SC) !== 0) return;
  var k = key(e.request.url);
  e.respondWith(fetch(e.request).then(function (r) { if (r.ok && r.type === 'basic') { var c = r.clone(); caches.open(C).then(function (x) { x.put(k, c); }); } return r; }, function () {
    return caches.open(C).then(function (x) { return x.match(k); }).then(function (r) { return r || new Response('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>No internet</title><p style="font:17px system-ui;margin:15vh 20px">There is no internet, and this page has not been opened on this device before.</p>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } }); });
  }));
});
''')
    (ROOT / '.nojekyll').write_text('')


if __name__ == '__main__':
    PAGES = []
    i18n.load()
    (ROOT / 'learn').mkdir(exist_ok=True)
    for f in list((ROOT / 'learn').glob('*.html')) + list((ROOT / 'assets').glob('q-*.js')) + list((ROOT / 'pyq').glob('*.html')) + list((ROOT / 'notes').glob('*.html')):
        f.unlink()
    V = ver()
    papers = load_papers()
    # share of each English unit in a mock, from the papers themselves (100 questions)
    c2 = collections.Counter(q['u'] for m, r in papers if m['paper'] == '2' for q in r)
    n2 = sum(c2.values())
    SHARE2 = [max(2, round(c2[i] / n2 * 100)) if n2 else 10 for i in range(1, 11)]
    bank = build_questions(papers)
    notes = load_notes()
    idx = build_notes(notes, bank)
    lessons, lidx, linfo, lper = learn.build(page, asset, js, UNITS, V)
    build_learn_index(lessons, linfo)
    asset('notes-index.js', f'window.NOTES={js(lidx + idx)};')
    asset('lessons.js', f'window.LESSONS={js({l["id"]: [l["title"], l["hi"]] for l in lessons})};')
    build_pyq_index(papers)
    build_syllabus(bank, notes)
    build_timeline()
    build_plan(lessons)
    build_tools(bank)
    build_doubts(papers)
    build_trends(papers)
    for n, nav in (('exams', 'exams'), ('sources', ''), ('updates', '')):
        md_page(n, nav)
    build_home(papers, notes, bank, lessons, linfo)
    build_pwa()
    nm = i18n.report()
    print(f'{len(PAGES)} pages, {len(papers)} papers, {len(bank[1])} + {len(bank[2])} questions, {len(notes)} notes, {len(lessons)} lessons; English shares {SHARE2}; {nm} fixed texts without Hindi')
