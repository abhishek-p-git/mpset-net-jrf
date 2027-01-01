#!/usr/bin/env python3
"""Checks lessons. python3 tools/check_learn.py p1-05-01 p1-05-02 …   (no argument: every lesson, and every question without one)"""
import collections, re, sys
import bank, notes_md
from qparse import parse

D = bank.D
ALL = {l['id']: l for l in bank.lessons()}
REAL = {q['id']: q for _, qs in bank.load() for q in qs}
MP = bank.maps()
per = collections.Counter(q['l'] for q in REAL.values())
ids = sys.argv[1:] or list(ALL)
bad = 0
for lid in ids:
    err, warn = [], []
    if lid not in ALL:
        print('BAD ', lid, 'is not in data/lessons.json'); bad += 1; continue
    f = D / 'learn' / f'{lid}.md'
    if not f.exists():
        if sys.argv[1:] or '--all' in sys.argv:
            print('BAD ', lid, 'has no file'); bad += 1
        continue
    meta, text = notes_md.split_front(f.read_text(encoding='utf-8'))
    for k in ('title', 'desc'):
        if not meta.get(k): err.append(f'front matter needs {k}')
    heads = [t for t, _ in notes_md.sections(text)]
    method = lid.startswith('m-')
    for need in ([] if method else ['How it is asked', 'How to solve it', 'Worked examples', 'In one minute']):
        if not any(h.startswith(need) for h in heads): err.append(f'section "{need}" is missing')
    if len(heads) < 6: warn.append(f'only {len(heads)} sections')
    words = len(re.sub(r'[|#*`>-]+', ' ', text).split())
    if words < 1300 and not method: warn.append(f'only {words} words')
    for c, n in (('—', 'em dash'), ('–', 'en dash'), ('“', 'curly quote'), ('’', 'curly apostrophe')):
        if c in text: err.append(f'{n} in the text')
    solve = re.findall(r'^```solve[ \t]+(\S+)', text, re.M)
    for s in solve:
        if s not in REAL: err.append(f'solve block: no real question {s}')
    if text.count('```') % 2: err.append('a ``` block is not closed')
    need = 0 if method else min(4, per[lid])
    if len(set(solve)) < need: err.append(f'{len(set(solve))} worked real questions, needs {need}')
    try:
        notes_md.render(re.sub(r'(?ms)^```solve.*?^```\s*$', '', text))
    except Exception as e:
        err.append(f'does not render: {e}')
    mf = D / 'learn' / 'map' / f'{lid}.txt'
    if mf.exists():
        for q in mf.read_text(encoding='utf-8').split('#')[0].split():
            if q not in REAL: err.append(f'map: no question {q}')
            elif len(MP[q]) > 1: err.append(f'map: {q} is also in {[x for x in MP[q] if x != lid]}')
    pf = D / 'practice' / f'{lid}.txt'
    np = 0
    if pf.exists():
        try:
            pm, qs = parse(pf); np = len(qs)
            if pm.get('id') != f'pr-{lid}' or pm.get('lesson') != lid or pm.get('paper') not in ('1', '2'): err.append('practice header: needs id pr-' + lid + ', lesson, paper')
            let = collections.Counter()
            for q in qs:
                w = f"practice {q['n']}"
                if None in q['o'] or len(set(q['o'])) < 4: err.append(w + ': needs four different options')
                if q['a'] is None: err.append(w + ': no ANS')
                else: let['abcd'[q['a']]] += 1
                if len(q['ex']) < 40: err.append(w + ': explanation is too short')
                if not q['u'] or not q['t']: err.append(w + ': needs U and T')
            if len({q['n'] for q in qs}) < len(qs): err.append('practice: a number is used twice')
            if np and max(let.values()) > .5 * np: err.append(f'practice: too many answers on one letter {dict(let)}')
        except ValueError as e:
            err.append(f'practice: {e}')
    if np < 10 and not method: err.append(f'{np} practice questions, needs 10')
    bad += bool(err)
    print('BAD ' if err else 'OK  ', lid, f'{words} words, {len(heads)} sections, {len(solve)} worked, {per[lid]} real questions, {np} practice', '; '.join(err), ('(' + '; '.join(warn) + ')') if warn else '')
if not sys.argv[1:]:
    left = [q for q in REAL.values() if not q['l']]
    print(len(left), 'real questions have no lesson:', dict(collections.Counter(f"p{q['paper']}-{q['u']:02d}" for q in left)))
sys.exit(1 if bad else 0)
