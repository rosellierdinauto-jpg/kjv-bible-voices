"""Who speaks each part of every verse, for the dramatised Bible.

Speakers: MACULA Quotation and Speaker Data (c) 2023 Clear Bible, Inc, CC BY 4.0. It marks the Hebrew
and Greek words, so each place is moved to the nearest natural break in the KJV verse. Jesus' own words
come from the KJV red letters in assets/study/verse_styles.json."""
import json, re, sys, zlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USFM = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split()
BOOKS = (Path(__file__).parent / 'books.txt').read_text().split('\n')[:66]
DIVINE = {'God', 'Holy Spirit', 'Holy Spirit, the', 'God (Yahweh)', 'LORD, the', 'Spirit, the', 'angel of the LORD, the', 'angel of the LORD', 'angel of God'}


def make(data, out):
    """One small file: for every verse with speech, [speaker, start, end] as parts of the verse."""
    total = defaultdict(int); place = {}
    for line in open(f'{data}/tsv/alignment-quotations-clear.tsv', encoding='utf-8'):
        a = line.rstrip('\n').split('\t')
        if len(a) < 5 or a[0] == 'depth':
            continue
        v = a[3].split('!')[0]; place[a[2]] = (v, total[v]); total[v] += 1
    who = defaultdict(list)
    for key, x in json.load(open(f'{data}/json/SpeakerProjections-clear.json', encoding='utf-8')).items():
        name = x['SpeakerInstance']['DefaultCharacterId'] or x['SpeakerInstance']['CharacterIds'][0]
        if name.startswith(('narrator', 'inter', 'extra', 'intro')) or x['SpeakerInstance']['QuoteType'] in ('Quotation', 'Indirect', 'Alternate', 'Hypothetical', 'Interruption'):
            continue
        for p in x['Projections']:
            at = defaultdict(list)
            for w in p['Words']:
                if w['Id'] in place:
                    v, i = place[w['Id']]; at[v].append(i)
            for v, i in at.items():
                who[v].append([name, round(min(i) / total[v], 3), round((max(i) + 1) / total[v], 3)])
    for v in who:                                    # the outer speaker; not someone quoted inside a speech
        who[v].sort(key=lambda s: (s[1], -s[2])); keep = []
        for s in who[v]:
            if not keep or s[1] >= keep[-1][2] - .02:
                keep.append(s)
        who[v] = keep
    json.dump(who, open(out, 'w'), ensure_ascii=False, separators=(',', ':')); print(len(who), 'verses with speech')


_data = None


def _load():
    global _data
    if _data is None:
        _data = (json.loads((Path(__file__).parent / 'speakers.json').read_text()), json.loads((ROOT / 'assets/study/verse_styles.json').read_text()), {c['CharacterId']: c for c in json.loads((Path(__file__).parent / 'characters.json').read_text())})
    return _data


NAMES = re.compile(r"(LORD|Lord|God|Jesus|Christ|Israel|Judah|Moses|Aaron|David|Abraham|Abram|Isaac|Jacob|Pharaoh|Egypt|Jerusalem|Zion|Spirit|Ghost|Son|Father|Jordan|Galilee|Simon|Peter|John|James|Mary|Pharisees|Jews|Messias|Rabbi|Joseph|Saul|Samuel|Solomon|King)\b")


def breaks(t):
    """(place, how natural a beginning of speech it is) in a KJV verse, which has no quotation marks."""
    out = [(0, 1.)]
    for m in re.finditer(r'[,:;.?]\s+(?=([A-Z]?))', t):
        i = m.end()
        if i < len(t):
            out.append((i, 1. if t[i].isupper() and not NAMES.match(t[i:]) else .55 if t[i].isupper() else .0))
    return out


SAID = re.compile(r"(saying|said|saith|say|answered|asked|cried|spake|commanded|called|sware|told|prayed|replied)\b[^.;?]{0,60}[,:;]\s*$", re.I)


_fixed = None


def full(book, chapter, name):
    """The whole name in the list for a short one: Ahab is 'Ahab, king of Israel'."""
    if name == '-':
        return 'narrator'
    speakers = _load()[0]; code = USFM[BOOKS.index(book)]
    near = [x[0] for d in (0, 1, -1, 2, -2, 3, -3, 4, -4) for v in range(1, 180) for x in speakers.get(f'{code} {chapter + d}:{v}', [])]
    return next((n for n in near if n.lower().startswith(name.lower())), name)


def fixed(book, chapter, verse, text):
    """Verses put right by hand, in fixes.txt: John 1:21|priests=What then?...|John the Baptist=I am not."""
    global _fixed
    if _fixed is None:
        _fixed = {}
        for l in (Path(__file__).parent / 'fixes.txt').read_text(encoding='utf-8').splitlines():
            if l.strip() and l[0] != '#':
                a = l.split('|'); _fixed[a[0]] = [x.split('=', 1) for x in a[1:]]  # one part without '=' is a rule
    f = _fixed.get(f'{book} {chapter}:{verse}')
    if f is None:
        return None
    if f and f[0][0][:1] == '#':
        # '#A,B': who speaks after each "said", in order ('-' is the narrator); '0' first when the verse opens with speech;
        # '~words': where the narrator takes over again
        who = f[0][0][1:].split(',,'); far = text.find(f[1][0][1:]) if len(f) > 1 else len(text); assert far >= 0, (book, chapter, verse)
        ps = said(text)
        if who[0] == '0':
            who = who[1:]; ps = [(0, 0)] + ps
        assert len(ps) >= len(who), (book, chapter, verse, ps)
        ps = ps[:len(who)]; out, at = [], 0
        for k, (a, _) in enumerate(ps):
            e = min(ps[k + 1][1], far) if k + 1 < len(ps) else far
            if a > at:
                out.append(('narrator', text[at:a]))
            out.append((full(book, chapter, who[k].strip()), text[a:e])); at = e
        if at < len(text):
            out.append(('narrator', text[at:]))
        return out
    out, at = [], 0
    for name, w in f:
        i = text.find(w, at)
        assert i >= 0, (book, chapter, verse, w)
        if i > at:
            out.append(('narrator', text[at:i]))
        out.append((name, w)); at = i + len(w)
    if re.search(r'\w', text[at:]):
        out.append(('narrator', text[at:]))
    return out


def said(text):
    """Every place where the KJV says that somebody speaks: (where the words begin, where that clause began)."""
    out = []
    for i, w in breaks(text)[1:]:
        if w and SAID.search(text[:i]):
            head = text[:i].rstrip(' ,:;')
            m = [x.end() for x in re.finditer(r'[.?:;!](?=\s)|\)(?=\s)', head)]
            out.append((i, m[-1] if m else 0))
    return out


DOUBT = []
_last = {}


def same(a, b):
    """Is the name in the KJV (a) the speaker in the list (b)?"""
    a = a.lower().replace('the lord', 'god')
    if kind(b) == 'divine':
        return a in ('god', 'lord')
    return len(a) > 3 and a[:4] in b.lower()


NAMED = re.compile(r"\b(the LORD|God|[A-Z][a-z]+)( God| his \w+)? (?:also |then |therefore )?(?:said|saith|answered|spake|cried|asked|called)\b[^.?:;]*$")


def parts(book, chapter, verse, text):
    """Call it for the verses in order: what was said in the verse before is remembered."""
    out = _parts(book, chapter, verse, text)
    _last[(book, chapter, verse)] = _last[(book, chapter, 'end')] = 'begin' if SAID.search(text.rstrip()) and out[-1][0] == 'narrator' else out[-1][0]
    return out


def whole(book, chapter):
    """{verse: parts} of one chapter."""
    t = json.loads((ROOT / f'assets/bible/{book}.json').read_text())
    if chapter > 1 and (book, chapter - 1, 'end') not in _last:
        for v, w in t[str(chapter - 1)].items():
            parts(book, chapter - 1, int(v), w)
        del DOUBT[:]
    return {int(v): parts(book, chapter, int(v), w) for v, w in t[str(chapter)].items()}


def _parts(book, chapter, verse, text):
    """[(speaker or 'narrator', words)] in order; together they are the whole verse."""
    f = fixed(book, chapter, verse, text)
    if f is not None:
        return f
    speakers, styles, _ = _load()
    code = USFM[BOOKS.index(book)]; n = len(text); spans = []
    red = styles.get(f'{book}|{chapter}|{verse}'); marks = [False] * n
    if red and ''.join(p['text'] for p in red) == text:
        i = 0
        for p in red:
            if p.get('red'):
                marks[i:i + len(p['text'])] = [True] * len(p['text'])
            i += len(p['text'])
    told = [list(x) for x in speakers.get(f'{code} {chapter}:{verse}', [])]
    for x in told:
        if x[0] == 'Jesus' and BOOKS.index(book) < 39:       # the angel of the LORD: God's voice
            x[0] = 'God'
    told = [x for i, x in enumerate(told) if not i or x[0] != told[i - 1][0] or len(said(text)) >= len(told)]
    before = _last.get((book, chapter, verse - 1)) or _last.get((book, chapter - 1, 'end')) if verse == 1 else _last.get((book, chapter, verse - 1))
    if len(told) == 1 and told[0][1] > .02 and not said(text) and not any(marks):
        # nobody is introduced: either the speech runs on from the verse before, or it is not certain
        told = [[told[0][0], 0, told[0][2]]] if before in (told[0][0], 'begin') else []
    places = ([(0, 0)] if told and told[0][1] <= .02 else []) + said(text)
    even = len(told) > 1 and len(places) == len(told)
    if even and len(told) == 2 and told[0][0] != told[1][0]:
        for k in (0, 1):                                     # the KJV names one of them: put each in his place
            m = NAMED.search(text[places[k][1]:places[k][0]].rstrip(' ,:;') + ' ') if places[k][0] else None
            if m and same(m[1], told[1 - k][0]) and not same(m[1], told[k][0]):
                told[0][0], told[1][0] = told[1][0], told[0][0]; break
    if (len(told) > 1 or any(marks) and any(x[0] != 'Jesus' for x in told)) and not even:
        DOUBT.append((book, chapter, verse, 'people answer each other'))
    if len(told) == 1 and told[0][1] > .02 and not any(marks) and not said(text):
        DOUBT.append((book, chapter, verse, 'no word such as said'))
    for k, (name, a, b) in enumerate(told):
        if any(marks) and name == 'Jesus':
            continue
        if even:
            s = places[k][0]; after = places[k + 1][1] if k + 1 < len(places) else n
            ends = [m.end() for m in re.finditer(r'[,:;.?](?=\s|$)', text)] + [n]
            e = after if k + 1 < len(places) else n if b >= .93 else min((x for x in ends if x > s) or [n], key=lambda x: abs(x / n - b))
            spans.append((s, e, name)); continue
        if a <= .02:
            s = 0
        else:
            s = min(breaks(text)[1:] or [(0, 1)], key=lambda x: abs(x[0] / n - a) - .22 * x[1] - (.18 if SAID.search(text[:x[0]]) else 0))[0]
        ends = [m.end() for m in re.finditer(r'[,:;.?](?=\s|$)', text)] + [n]
        near = [p for p, _ in said(text) if p < s and s - p < 45 and len(told) == 1]
        if near:                                             # "said, Tarry here, I pray thee": from the first word
            s = near[0]
        e = n if b >= .97 else min((x for x in ends if x > s) or [n], key=lambda x: abs(x / n - b))
        if e < n and k + 1 == len(told):
            if text[e - 1] == ',':                           # never stops at a comma
                e = min([x for x in ends if x > e and text[x - 1] != ','] or [n])
            following = speakers.get(f'{code} {chapter}:{verse + 1}', [])
            if following and following[0][0] == name and following[0][1] <= .02 and not SAID.search(text[e:] + ',') and not re.match(r'\s*(And|So|But|Then) (he|she|they|the)', text[e:]):
                e = n                                        # the same person is still speaking in the next verse
        spans.append((s, e, name))
    i = 0
    while i < n:                                      # Jesus, exactly
        if marks[i]:
            j = i
            while j < n and marks[j]:
                j += 1
            if re.search(r'\w', text[i:j]):
                spans.append((i, j, 'Jesus'))
            i = j
        else:
            i += 1
    who = ['narrator'] * n
    for s, e, name in sorted(spans, key=lambda x: x[2] == 'Jesus'):
        who[s:e] = [name] * (e - s)
    out = []; i = 0
    while i < n:
        j = i
        while j < n and who[j] == who[i]:
            j += 1
        w = text[i:j]
        if not re.search(r'\w', w) and out:
            out[-1] = (out[-1][0], out[-1][1] + w)
        else:
            out.append((who[i], w))
        i = j
    before = ''
    for name, w in out:                               # the verse may name who is speaking: it must be the same person
        if name != 'narrator':
            m = re.search(r"\b(the LORD|God|[A-Z][a-z]+|woman|man)( God| his \w+)? (?:also |then |therefore )?(?:said|saith|answered|spake|cried|asked|called)\b[^.?:;]*$", before)
            if m:
                x, k = m[1], kind(name)
                if x in ('the LORD', 'God'):
                    bad = k != 'divine'
                elif x == 'Jesus':
                    bad = k != 'jesus'
                elif x == 'woman':
                    bad = k != 'f'
                else:
                    bad = k == 'divine' and x not in ('He', 'And', 'Then') or x[0].isupper() and x not in ('He', 'She', 'And', 'Then', 'They', 'Some', 'Others', 'Jews', 'Pharisees', 'Lord') and x.lower()[:4] not in name.lower()
                if bad:
                    DOUBT.append((book, chapter, verse, f'{x} speaks, but the voice is {name}'))
        before = w if name == 'narrator' else ''
    return out


def kind(name):
    """divine, jesus, narrator, m, f, child, crowd"""
    if name == 'narrator':
        return 'narrator'
    if name == 'Jesus':
        return 'jesus'
    if name in DIVINE or name.lower().startswith(('god', 'the lord', 'angel of the lord')):
        return 'divine'
    c = _load()[2].get(name, {}); sex = c.get('Gender') or ''
    if 'Child' in (c.get('Age') or ''):
        return 'child'
    many = c.get('MaxSpeakers', 1)
    if many == -1 or many > 2:
        return 'crowd'
    return 'f' if 'Female' in sex else 'm'


def pick(name, sex, count):
    """The same person always has the same voice."""
    return zlib.crc32(name.encode()) % count


if __name__ == '__main__':
    if sys.argv[1] == 'make':
        make(sys.argv[2], Path(__file__).parent / 'speakers.json')
    else:
        b, c = sys.argv[1], sys.argv[2]; t = json.loads((ROOT / f'assets/bible/{b}.json').read_text())[c]
        for v, w in t.items():
            p = parts(b, int(c), int(v), w)
            if len(sys.argv) < 4 or DOUBT and DOUBT[-1][:3] == (b, int(c), int(v)):
                print(f'{b} {c}:{v}', ' '.join(f'[{a}] {x.strip()}' for a, x in p), DOUBT[-1][3] if len(sys.argv) > 3 else '')
