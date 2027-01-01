#!/usr/bin/env python3
"""Prints questions for anyone who writes a lesson.
python3 tools/show.py p2-08                 topics of Paper 2, unit 8: one line per question (id, key, topic)
python3 tools/show.py p2-08 --unmapped      only those that have no lesson yet
python3 tools/show.py p2-08-03              the questions of one lesson, in full
python3 tools/show.py --grep "Longinus"     questions of any unit whose text, options or topic match (add --short for one line each)
python3 tools/show.py net-2024-06-p1-023 …  these questions, in full"""
import re, sys
import bank

a = sys.argv[1:]
flags = {x for x in a if x.startswith('--')}
a = [x for x in a if not x.startswith('--')]
Q = [(m, q) for m, qs in bank.load() for q in qs]
Q.sort(key=lambda x: (x[0]['sort'], x[1]['id']))


def full(m, q):
    k = 'dropped' if q['x'] else 'abcd'[q['a']] + ('' if q['b'] is None else ' or ' + str(q['b']))
    print(f"[{q['id']}] unit {q['u']} | {q['t']} | lesson {q['l'] or '-'} | KEY {k}")
    if q['p']:
        print('  PASSAGE/DATA:', q['p'][:1500].replace('\n', '\n  '))
    print('  ' + q['q'].replace('\n', '\n  '))
    print('\n'.join(f"  {'abcd'[i]}) {o}" for i, o in enumerate(q['o'])))
    print('  EXP:', q['ex'].replace('\n', ' '), '\n')


def short(m, q):
    print(f"{q['id']} [{'x' if q['x'] else 'abcd'[q['a']]}] U{q['u']} {q['l'] or '-'} | {q['t']} | {q['q'][:90].replace(chr(10), ' / ')}")


if '--grep' in flags:
    r = re.compile(' '.join(a), re.I)
    sel = [(m, q) for m, q in Q if r.search(' '.join([q['t'], q['q'], *q['o']]))]
    for m, q in sel:
        (short if '--short' in flags else full)(m, q)
elif a and re.fullmatch(r'p[12]-\d\d', a[0]):
    p, u = a[0][1], int(a[0][3:])
    for m, q in Q:
        if q['paper'] == p and q['u'] == u and not ('--unmapped' in flags and q['l']):
            (full if '--full' in flags else short)(m, q)
elif a and re.fullmatch(r'p[12]-\d\d-\d\d', a[0]):
    for m, q in Q:
        if q['l'] == a[0]:
            full(m, q)
else:
    for m, q in Q:
        if q['id'] in a:
            full(m, q)
