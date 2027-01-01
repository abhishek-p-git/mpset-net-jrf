"""Hindi for the fixed texts of the site. data/i18n.json is a list of [English, Hindi]. Numbers are written ¤ in both and
filled in, in order (or as ¤1, ¤2 … when the order changes), so "46 papers" and "94 papers" are one entry.
translate() walks finished HTML and puts the Hindi beside every heading, paragraph, list item, button and label it knows;
what it does not know is collected in MISSING and written to data/i18n-missing.json by build.py."""
import html, json, pathlib, re

D = pathlib.Path(__file__).resolve().parent.parent / 'data'
HI, MISSING = {}, {}
NUM = re.compile(r'(?<![\w#&;%])\d[\d,]*(?:\.\d+)?(?![\w;])')
DEV = re.compile(r'[\u0900-\u097F]')
KEEP = re.compile(r'^(?:\W|\d|_)*$')


def load():
    f = D / 'i18n.json'
    HI.clear()
    if f.exists():
        for en, hi in json.loads(f.read_text(encoding='utf-8')):
            HI[en] = hi


def key(s):
    nums = []
    k = NUM.sub(lambda m: nums.append(m.group(0)) or '¤', re.sub(r'\s+', ' ', s).strip())
    return k, nums


def hi(s, note=True):
    """Hindi for one English string (HTML allowed), or ''"""
    k, nums = key(s)
    if not k or KEEP.match(re.sub(r'<[^>]+>', '', k)) or DEV.search(k):
        return ''
    h = HI.get(k)
    if h is None:
        if note:
            MISSING.setdefault(k, 0)
            MISSING[k] += 1
        return ''
    if re.search(r'¤\d', h):
        return re.sub(r'¤(\d)', lambda m: nums[int(m.group(1)) - 1] if int(m.group(1)) <= len(nums) else '', h)
    it = iter(nums)
    return re.sub('¤', lambda m: next(it, ''), h)


def bi(s, cls=''):
    h = hi(s)
    return s if not h or h == s else f'<span class="l-en">{s}</span><span class="l-hi sub{cls}" lang="hi">{h}</span>'


_BLOCK = 'h1|h2|h3|h4|p|li|td|th|summary|button|option|label|div|ul|ol|table|tr|tbody|thead|section|nav|main|article|details|select|form|header|footer'
_LEAF = re.compile(r'<(h1|h2|h3|h4|p|li|td|th|summary|button|div|b|a|span)((?:\s[^<>]*)?)>((?:(?!</?(?:' + _BLOCK + r')\b|<input|<span class="l-)[\s\S])*?)</\1>')
_PART = re.compile(r'<(a|b|span)((?:\s[^<>]*)?)>((?:(?!</?(?:a|b|span)\b)[\s\S])*?)</\1>')
_TXT = re.compile(r'[A-Za-z]{2}')


def translate(body):
    """adds Hindi to fixed texts; anything between <!--nt--> and <!--/nt--> is left alone"""
    parts = re.split(r'(<!--nt-->[\s\S]*?<!--/nt-->)', body)
    for i in range(0, len(parts), 2):
        parts[i] = _walk(parts[i])
    return ''.join(parts).replace('<!--nt-->', '').replace('<!--/nt-->', '')


def _walk(s):
    def one(m):
        tag, attr, inner = m.groups()
        if 'data-nt' in attr or not _TXT.search(re.sub(r'<[^>]+>', '', inner)):
            return m.group(0)
        # <b>, <a> and <span> count only when they stand for a whole text of their own
        if tag in ('b', 'a', 'span') and not re.search(r'class="(?:t|d|nm|ds|btn[^"]*|ct|tl-g|small)"|class=\'(?:btn[^\']*|nm|d|ds|small)\'', attr) and not (tag == 'span' and not attr):
            return m.group(0)
        # a row of links, or a line with its own marked parts: each part on its own
        if tag not in ('a', 'b', 'span') and re.search(r'<a class=.(?:btn|d)\b|<b class=.best|data-prog|<!--', inner):
            return f'<{tag}{attr}>' + _PART.sub(one, inner) + f'</{tag}>'
        h = hi(inner)
        if not h:
            return m.group(0)
        lead = re.match(r'\s*', inner).group(0)
        return f'<{tag}{attr}>{lead}<span class="l-en">{inner.strip()}</span><span class="l-hi sub" lang="hi">{h}</span></{tag}>'
    return _LEAF.sub(one, s)


def report():
    f = D / 'i18n-missing.json'
    rows = sorted(MISSING.items(), key=lambda x: -x[1])
    if rows:
        f.write_text(json.dumps([k for k, _ in rows], ensure_ascii=False, indent=0), encoding='utf-8')
    elif f.exists():
        f.unlink()
    return len(rows)


# titles of papers, put together from fixed parts
_M = dict(zip('January February March April May June July August September October November December'.split(),
              'जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर'.split()))
_MS = {k[:3]: v for k, v in _M.items()}


def title(s):
    """Hindi for a paper's title, label, sitting or date of holding"""
    t = re.sub(r'\b(' + '|'.join(_M) + r')\b', lambda m: _M[m.group(1)], s)
    t = re.sub(r'\b(' + '|'.join(_MS) + r')\b', lambda m: _MS[m.group(1)], t)
    for a, b in (('UGC NET', 'यूजीसी नेट'), ('MP SET', 'एमपी सेट'), ('SET ', 'सेट '), ('NET ', 'नेट '), ('English', 'अंग्रेज़ी'), ('Paper ', 'प्रश्नपत्र '), ('P1', 'प्र.1'), ('P2', 'प्र.2'), ('P3', 'प्र.3'),
                 (' and ', ' और '), ('first shift', 'पहली पाली'), ('second shift', 'दूसरी पाली'), ('shift ', 'पाली '), ('morning', 'सुबह'), ('evening', 'शाम'), ('afternoon', 'दोपहर'),
                 ('(re-test)', '(दोबारा परीक्षा)'), ('Srinagar', 'श्रीनगर'), (' S1', ' पा.1'), (' S2', ' पा.2')):
        t = t.replace(a, b)
    return t
