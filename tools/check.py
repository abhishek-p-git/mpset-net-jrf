#!/usr/bin/env python3
"""Check question files. Usage: python3 tools/check.py [files]   (default: every file in data/pyq and data/practice)"""
import pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from qparse import parse

ROOT = pathlib.Path(__file__).resolve().parent.parent


def check(path):
    err, warn = [], []
    try:
        meta, qs = parse(path)
    except ValueError as e:
        return [str(e)], [], None
    for k in ('id', 'title', 'exam', 'cycle', 'paper', 'held', 'key', 'source', 'complete') if 'pyq' in str(path) else ('id', 'title', 'paper'):
        if not meta.get(k):
            err.append(f'header: missing "# {k}:"')
    if meta.get('id') and meta['id'] not in (path.stem, 'pr-' + path.stem):
        err.append(f'header: id {meta["id"]} does not match the file name')
    seen, texts = set(), {}
    for q in qs:
        w = f'line {q["ln"]} (N {q["n"]})'
        if q['n'] in seen: err.append(f'{w}: number used twice')
        seen.add(q['n'])
        if not q['q']: err.append(f'{w}: empty question')
        if None in q['o']: err.append(f'{w}: needs options a) to d)')
        elif len(set(o.strip().lower() for o in q['o'])) < 4: err.append(f'{w}: two options are the same')
        if q['a'] is None and not q['x']: err.append(f'{w}: no ANS')
        if not q['ex']: err.append(f'{w}: no EXP')
        elif len(q['ex']) < 25: warn.append(f'{w}: very short EXP')
        if not q['u']: err.append(f'{w}: U must be 1-10')
        if not q['t']: err.append(f'{w}: no T')
        key = ''.join(c for c in q['q'].lower() if c.isalnum())[:160] + '|' + '|'.join(str(o)[:40] for o in q['o'])
        if key in texts: err.append(f'{w}: same question as N {texts[key]}')
        texts[key] = q['n']
    let = collections.Counter('abcd'[q['a']] for q in qs if q['a'] is not None)
    miss = [n for n in range(1, max(seen or [0]) + 1) if n not in seen]
    info = f'{len(qs)} questions; answers {dict(sorted(let.items()))}; units {dict(sorted(collections.Counter(q["u"] for q in qs).items(), key=str))}' + (f'; numbers not present: {miss}' if miss else '')
    return err, warn, info


if __name__ == '__main__':
    files = [pathlib.Path(a).resolve() for a in sys.argv[1:]] or sorted(x for x in (ROOT / 'data').glob('p[yr]*/*.txt') if not x.name.endswith('.hi.txt'))
    bad = 0
    for f in files:
        e, w, info = check(f)
        print(('FAIL ' if e else 'OK   ') + f.name + ('  ' + info if info else ''))
        for x in e[:40]: print('   error:', x)
        for x in w[:10]: print('   note :', x)
        bad += bool(e)
    sys.exit(1 if bad else 0)
