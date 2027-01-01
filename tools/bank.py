"""All questions in one place, for the tools: real papers (data/pyq) and our own practice (data/practice),
with the lesson each one belongs to (an `L:` line in the file, or data/learn/map/<lesson>.txt)."""
import json, pathlib
from qparse import parse

D = pathlib.Path(__file__).resolve().parent.parent / 'data'


def lessons():
    return json.loads((D / 'lessons.json').read_text(encoding='utf-8'))['lessons']


def maps():
    """question id -> [lesson ids], from the map files"""
    out = {}
    for f in sorted((D / 'learn' / 'map').glob('*.txt')):
        for line in f.read_text(encoding='utf-8').splitlines():
            for q in line.split('#')[0].split():
                out.setdefault(q, []).append(f.stem)
    return out


def load(kind='pyq'):
    """[(meta, [question, ...])]; every question gets id, paper and lesson"""
    mp, out = maps(), []
    for f in sorted(x for x in (D / kind).glob('*.txt') if not x.name.endswith('.hi.txt')):
        meta, qs = parse(f)
        for q in qs:
            q['id'] = f"{meta['id']}-{q['n']:03d}"
            q['paper'] = meta['paper']
            if kind == 'practice':
                q['l'] = meta['lesson']
            else:
                q['l'] = q['l'] or (mp.get(q['id']) or [None])[0]
        out.append((meta, qs))
    return out
