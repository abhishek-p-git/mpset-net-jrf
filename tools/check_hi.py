#!/usr/bin/env python3
"""Checks Hindi files against their English originals.
python3 tools/check_hi.py data/pyq/net-2024-06-p1.hi.txt data/notes/p1-u01.hi.md …   (no argument: all, and what is still missing)"""
import pathlib, re, sys
import notes_md
from qparse import parse, parse_hi

D = pathlib.Path(__file__).resolve().parent.parent / 'data'
DEV = re.compile(r'[\u0900-\u097F]')
args = [pathlib.Path(a).resolve() for a in sys.argv[1:]]
bad = 0


def en_of(f):
    return f.with_name(f.name.replace('.hi.', '.'))


def nums(t):
    t = t.translate(str.maketrans('०१२३४५६७८९', '0123456789'))
    return set(re.findall(r'\d{3,}', t.replace(',', '')))


def questions(f):
    err, warn = [], []
    _, qs = parse(en_of(f))
    h = parse_hi(f, qs)
    miss = [q['n'] for q in qs if q['n'] not in h]
    if miss: err.append(f'no Hindi for {miss}')
    for q in qs:
        x = h.get(q['n'])
        if not x: continue
        n = q['n']
        if not x.get('q'): err.append(f'{n}: no Q')
        elif not DEV.search(x['q']): err.append(f'{n}: Q has no Hindi')
        if not x.get('ex') or not DEV.search(x['ex']): err.append(f'{n}: EXP is missing or not in Hindi')
        if 'o' in x and None in x['o']: err.append(f'{n}: give all four options or none')
        if 'o' in x and len(set(x['o'])) < 4: err.append(f'{n}: two options are the same')
        if 'o' not in x and sum(len(o.split()) for o in q['o']) > 36 and sum(1 for o in q['o'] if re.search(r'\b(the|a|of|is|are|and|to|in)\b', o)) == 4 and not q['q'].count('|') > 4:
            warn.append(f'{n}: long options left in English')
        if ('|' in q['q']) and x.get('q') and x['q'].count('\n|') != ('\n' + q['q']).count('\n|'): err.append(f'{n}: table rows differ ([table] copies them)')
        if q['p'] and not x['p']: warn.append(f'{n}: passage stays in English')
        if x.get('ex') and nums(q['ex']) - nums(x['ex']): warn.append(f"{n}: numbers missing in EXP {sorted(nums(q['ex']) - nums(x['ex']))[:4]}")
    return err, warn, f'{len(h)} questions'


def text(f):
    err, warn = [], []
    me, en = notes_md.split_front(en_of(f).read_text(encoding='utf-8'))
    mh, hi = notes_md.split_front(f.read_text(encoding='utf-8'))
    a, b = notes_md.sections(en), notes_md.sections(hi)
    if len(a) != len(b): err.append(f'{len(a)} sections in English, {len(b)} in Hindi')
    for k in ('title', 'desc'):
        if not DEV.search(mh.get(k, '')): err.append(f'front matter: {k} in Hindi is missing')
    se, sh = re.findall(r'^```solve[ \t]+(\S+)', en, re.M), re.findall(r'^```solve[ \t]+(\S+)', hi, re.M)
    if se != sh: err.append('solve blocks differ from the English file')
    if hi.count('```') % 2: err.append('a ``` block is not closed')
    for (t, x), (u, y) in zip(a, b):
        if len(DEV.findall(y)) < 20: err.append(f'section "{u[:40]}" is hardly in Hindi')
        k = nums(x) - nums(y)
        if '[[table]]' not in y and len(k) > max(3, .15 * len(nums(x))): warn.append(f'"{t[:30]}": numbers missing {sorted(k)[:5]}')
        if y.count('[[table]]') > len(re.findall(r'(?:^\|.*\n?)+', x, re.M)): err.append(f'"{t[:30]}": more [[table]] lines than tables')
    try:
        notes_md.render(re.sub(r'(?ms)^```solve.*?^```\s*$', '', hi))
    except Exception as e:
        err.append(f'does not render: {e}')
    return err, warn, f'{len(hi.split())} words'


def cards(f):
    a = [l for l in en_of(f).read_text(encoding='utf-8').splitlines() if '|' in l and not l.startswith('#')]
    b = [l for l in f.read_text(encoding='utf-8').splitlines() if '|' in l and not l.startswith('#')]
    err = [] if len(a) == len(b) else [f'{len(a)} cards in English, {len(b)} in Hindi']
    return err, [], f'{len(b)} cards'


todo = args or sorted([*D.glob('*/*.hi.txt'), *D.glob('*/*.hi.md')])
for f in todo:
    try:
        err, warn, info = (cards if f.parent.name == 'cards' else questions if f.suffix == '.txt' else text)(f)
    except (ValueError, FileNotFoundError) as e:
        err, warn, info = [str(e)], [], ''
    bad += bool(err)
    print('BAD ' if err else 'OK  ', f.name, info, '; '.join(err), ('(' + '; '.join(warn[:12]) + ')') if warn else '')
if not args:
    for d in ('pyq', 'practice', 'cards', 'notes', 'learn'):
        en = [x for x in D.glob(f'{d}/*.*') if '.hi.' not in x.name]
        left = [x.stem for x in en if not x.with_name(x.stem + '.hi' + x.suffix).exists()]
        print(f'{d}: {len(en) - len(left)} of {len(en)} in Hindi', ('left: ' + ' '.join(sorted(left)[:400])) if left else '')
sys.exit(1 if bad else 0)
