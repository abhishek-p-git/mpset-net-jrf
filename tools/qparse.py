"""Reads the question files described in docs/FORMAT.md."""
import re

OPT = re.compile(r'^([a-d])\)\s*(.*)$')


def parse(path):
    meta, qs, cur, mode = {}, [], None, None
    unit, topic, passage, pend, pbuf, les = None, '', '', None, None, None

    def flush_p():
        nonlocal passage, pbuf
        if pbuf is not None:
            t = '\n'.join(pbuf).strip()
            passage = '' if t.lower() == 'end' else t
            pbuf = None

    for ln, raw in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        s = raw.strip()
        if s.startswith('//'):
            continue
        if not s:
            if mode == 'p' and pbuf is not None:
                pbuf.append('')
            continue
        if s.startswith('#') and not qs and pbuf is None and pend is None:
            m = re.match(r'#\s*([\w-]+)\s*:\s*(.*)', s)
            if m:
                meta[m.group(1).lower()] = m.group(2).strip()
            continue
        m = re.match(r'^(N|U|L|T|Q|P|ANS|EXP)\s*:\s*(.*)$', s)
        if m:
            k, v = m.group(1), m.group(2)
            if k != 'P' or pbuf is not None:
                flush_p()
            if k == 'N':
                pend = int(re.sub(r'\D', '', v) or 0); mode = None; les = None
            elif k == 'U':
                unit = int(v) if v.isdigit() and 1 <= int(v) <= 10 else None; mode = None
            elif k == 'L':
                les = v or None; mode = None
            elif k == 'T':
                topic = v; mode = None
            elif k == 'P':
                pbuf = [v] if v else []; mode = 'p'
            elif k == 'Q':
                cur = {'n': pend if pend is not None else len(qs) + 1, 'u': unit, 't': topic, 'q': v, 'o': [None] * 4,
                       'a': None, 'b': None, 'x': 0, 'ex': '', 'p': passage, 'l': les, 'ln': ln}
                qs.append(cur); pend = None; mode = 'q'
            elif cur is None:
                raise ValueError(f'line {ln}: {k} before the first question')
            elif k == 'ANS':
                a = v.lower().replace(' ', '')
                if a == 'x':
                    cur['x'] = 1
                elif re.fullmatch(r'[a-d](/[a-d]){0,2}', a):
                    cur['a'] = 'abcd'.index(a[0])
                    if len(a) == 3:
                        cur['b'] = 'abcd'.index(a[2])
                    elif len(a) == 5:
                        cur['b'] = ['abcd'.index(a[2]), 'abcd'.index(a[4])]
                else:
                    raise ValueError(f'line {ln}: ANS "{v}" is not a letter a-d')
                mode = None
            elif k == 'EXP':
                cur['ex'] = v; mode = 'e'
            continue
        m = OPT.match(s)
        if m and cur is not None and mode in ('q', 'o') and cur['a'] is None:
            i = 'abcd'.index(m.group(1))
            cur['o'][i] = m.group(2).strip(); mode = 'o'; last = i
            continue
        if mode == 'p' and pbuf is not None:
            pbuf.append(s)
        elif mode == 'q':
            cur['q'] += '\n' + s
        elif mode == 'o':
            cur['o'][last] += ' ' + s
        elif mode == 'e':
            cur['ex'] += '\n' + s
        else:
            raise ValueError(f'line {ln}: cannot place "{s[:60]}"')
    return meta, qs


LISTED = re.compile(r'^(?:[A-H]\.|\(?[ivx]{1,4}\)|\([A-Ha-h]\))\s')


def parse_hi(path, qs):
    """The Hindi side of a question file: <id>.hi.txt, with the same numbers. Options may be left out when they read the
    same in both languages (names, titles, codes). A line [table] stands for the English rows, [list] for the lettered lines."""
    by = {q['n']: q for q in qs}
    out, n, mode, last, passage, pbuf = {}, None, None, None, '', None
    for ln, raw in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        s = raw.strip()
        if s.startswith('//') or (s.startswith('#') and not out and pbuf is None and n is None):
            continue
        if not s:
            if mode == 'p':
                pbuf.append('')
            continue
        m = re.match(r'^(N|T|Q|P|EXP)\s*:\s*(.*)$', s)
        if m:
            k, v = m.group(1), m.group(2)
            if k != 'P' and pbuf is not None:
                t = '\n'.join(pbuf).strip()
                passage = '' if t.lower() == 'end' else t
                pbuf = None
            if k == 'N':
                n = int(re.sub(r'\D', '', v) or 0)
                if n not in by:
                    raise ValueError(f'line {ln}: no question {n} in the English file')
                if n in out:
                    raise ValueError(f'line {ln}: question {n} is there twice')
                out[n] = {'p': passage if by[n]['p'] else ''}
                mode = None
            elif k == 'P':
                pbuf = [v] if v else []
                mode = 'p'
            elif n is None:
                raise ValueError(f'line {ln}: {k} before the first N')
            elif k == 'T':
                out[n]['t'] = v; mode = None
            elif k == 'Q':
                out[n]['p'] = passage if by[n]['p'] else ''
                out[n]['q'] = v; mode = 'q'
            else:
                out[n]['ex'] = v; mode = 'e'
            continue
        m = OPT.match(s)
        if m and mode in ('q', 'o'):
            last = 'abcd'.index(m.group(1))
            out[n].setdefault('o', [None] * 4)[last] = m.group(2).strip()
            mode = 'o'
        elif mode == 'p':
            pbuf.append(s)
        elif mode == 'q':
            en = by[n]['q'].split('\n')
            if s == '[table]':
                s = '\n'.join(x for x in en if x.startswith('|'))
            elif s == '[list]':
                s = '\n'.join(x for x in en if LISTED.match(x))
            if not s:
                raise ValueError(f'line {ln}: nothing in the English question {n} for that [ ] line')
            out[n]['q'] += '\n' + s
        elif mode == 'o':
            out[n]['o'][last] += ' ' + s
        elif mode == 'e':
            out[n]['ex'] += '\n' + s
        else:
            raise ValueError(f'line {ln}: cannot place "{s[:50]}"')
    return out
