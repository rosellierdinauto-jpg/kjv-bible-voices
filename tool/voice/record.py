"""Reads one or more chapters of the KJV aloud, with a voice for each speaker, and saves a small sound file and
the second at which each verse begins.   python3 record.py out/ "John 3" "Psalms 23" ...

Voices: Kokoro-82M (Apache 2.0). The narrator, God and Jesus sound the same from Genesis to Revelation; everyone else
has one voice for the whole Bible. The melodies and the sounds under the reading are made here, by melody.py and this file."""
import json, os, re, subprocess, sys, time, zlib
from pathlib import Path
import numpy as np, soundfile as sf
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cast
from melody import melody, R
MODEL = Path(os.environ.get('KOKORO', '/home/claude/voice'))
import onnxruntime as ort
from kokoro_onnx import Kokoro
_o = ort.SessionOptions(); _o.intra_op_num_threads = int(os.environ.get('THREADS', os.cpu_count()))
K = Kokoro.from_session(ort.InferenceSession(str(MODEL / 'kokoro-v1.0.onnx'), _o, providers=['CPUExecutionProvider']), str(MODEL / 'voices-v1.0.bin'))
mix = lambda m: sum(K.get_voice_style(v) * w for v, w in m.items())
# style, depth (lower than 1 is deeper), language
MAIN = {'narrator': (dict(bm_fable=.5, bm_george=.5), 1.05, 'en-gb')  # Edmund, chosen by the owner
        , 'divine': (dict(am_onyx=.7, bm_george=.3), .91, 'en-us'), 'jesus': (dict(am_michael=.75, af_heart=.25), .96, 'en-us')}
MEN = json.loads((HERE / 'voices_m.json').read_text()); WOMEN = json.loads((HERE / 'voices_f.json').read_text())
# people who often speak with one another never share a voice; everyone else is given one by name
SET = {n: i for i, l in enumerate(['Moses Peter Ahab Gideon Philip', 'Isaac Aaron Samson Andrew Festus Hezekiah', 'Jacob Joab Nathan Thomas Bildad', 'Esau Goliath Jehu Barnabas', 'Judah Elijah Paul Eliphaz Nehemiah', 'Joseph Jonathan Daniel Stephen', 'Pharaoh Saul Nebuchadnezzar Pilate Naaman', 'Joshua Zophar Rehoboam Cornelius', 'Laban Eli Boaz Haman Caiaphas', 'David Jonah Nathanael Ananias', 'Abraham Samuel Solomon Isaiah Elihu', 'Lot Absalom John Titus Gehazi', 'Balaam Abner Ezekiel Nicodemus', 'Noah Caleb Elisha Jeremiah Zacharias', 'Job Abimelech Xerxes Satan Herod']) for n in l.split()}
GIRL = {n: i for i, l in enumerate(['Sarah Martha', 'Rebekah Mary', 'Rachel Delilah', 'Leah Hannah', 'Ruth Abigail', 'Naomi', 'Eve Esther', 'Deborah Bathsheba', 'Hagar Michal', 'Jezebel Elisabeth']) for n in l.split()}


# chosen one by one: style, depth, language, how loud, how fast
OWN = {'Eve': (dict(af_heart=.6, af_nicole=.4), 1.0, 'en-us', .78, .93)}


def base(name):
    return re.sub(r'\s*\([^)]*\)', '', name).split(',')[0].strip()


_v = {}


def voice(name):
    """[(style, depth, language)]: two for a crowd."""
    if name not in _v:
        k = cast.kind(name); b = base(name); one = lambda x, d=1: (mix(x['mix']), x['depth'] * d, x['lang'])
        lady = k == 'f' or k == 'crowd' and 'Female' in (cast._load()[2].get(name, {}).get('Gender') or '')
        n = zlib.crc32(b.encode())
        if b in OWN:
            m, d, l = OWN[b][:3]; _v[name] = [(mix(m), d, l)]
        elif k in MAIN:
            m, d, l = MAIN[k]; _v[name] = [(mix(m), d, l)]
        elif k == 'child':
            _v[name] = [one(WOMEN[n % 15], 1.09)]
        elif k == 'crowd':
            s = WOMEN if lady else MEN; _v[name] = [one(s[n % 15]), one(s[(n + 4) % 15])]
        else:
            w = b.split()[0].rstrip("'s") if "'s" in b else b.split()[0]
            _v[name] = [one(WOMEN[GIRL.get(b.split()[0], n % 15)] if lady else MEN[SET.get(b, SET.get(b.split()[0] if "'" not in b and ' of ' not in b else '', n % 15))])]
    return _v[name]


SAY = [(r'[\[\]¶]', ''), (r'\bLORD\b', 'Lord'), (r"\bLORD'S\b", "Lord's"), (r'\bGOD\b', 'God'), (r'\bJESUS\b', 'Jesus'), (r'\bJob\b', 'Jobe'), (r'\bSelah\b', 'See-lah'), (r'\bJAH\b', 'Yah'), (r'\bI AM THAT I AM\b', 'I am, that, I am'), (r'\bI AM\b', 'I am')]


def clean(t):
    for a, b in SAY:
        t = re.sub(a, b, t)
    if t.isupper():
        t = t.capitalize()
    return re.sub(r'\b([A-Z]{3,})\b', lambda m: m[1].capitalize(), t).strip()


# how it is said: speed, loudness, tremble
CALM, WONDER, HUSH, TENSE, AWE, CALL = (.90, 1, 0), (.88, 1, 0), (.86, .88, 0), (.95, 1.04, 0), (.87, .82, .35), (.90, 1.18, 0)


def feeling(kind, text, before):
    t = text.lower(); has = lambda w: re.search(r'\b(' + w + r')\b', t)
    loud = re.search(r'\b(cried|loud voice|shouted|crying)\b[^.?;:]*$', before.lower())
    if kind == 'divine':
        return (.87, .98, 0) if has('fear not|comfort|love|loved|mercy|peace|be not afraid') else (.86, 1.14, 0)
    if kind == 'jesus':
        return (.88, 1.18, 0) if loud or has('woe|be still|get thee|come out|hypocrites') else (.87, .97, 0)
    if kind == 'narrator':
        if has('wept|died|dead|buried|mourned|weeping|gave up the ghost|crucified|sepulchre|slew|darkness|tears'):
            return HUSH
        if has('sword|battle|fled|smote|tempest|storm|army|pursued|afraid|terror|wrath|destroy|destroyed'):
            return TENSE
        return WONDER if has('glory|holy|heaven|praise|rejoice|sing|light|blessed|hallelujah|throne') else CALM
    if kind == 'crowd' or loud:
        return CALL if loud or '!' in text else TENSE
    if has('woe|undone|alas|forgive|have mercy|perish|die|afraid|sinned'):
        return AWE
    return CALL if has('hosanna|arise|flee|make haste') else WONDER if has('praise|bless|glory|thank|rejoice') else (.92, 1, 0)


def hall(a, wet, long=1.8, cut=2400):
    g = np.random.default_rng(3); L = int(long * R); ir = g.standard_normal(L) * np.exp(-np.arange(L) / R * 4.0); ir /= np.sqrt(np.sum(ir ** 2))
    n = len(a) + L; w = np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(ir, n), n)[:len(a)]; f = np.fft.rfft(w); q = np.fft.rfftfreq(len(w), 1 / R)
    return a + wet * np.fft.irfft(f / np.sqrt(1 + (q / cut) ** 4), len(w))


def echo(a):
    """Only for God: small and clear, never over the words."""
    o = a.copy(); f = np.fft.rfft(a); q = np.fft.rfftfreq(len(a), 1 / R); s = np.fft.irfft(f / np.sqrt(1 + (q / 1900) ** 4), len(a))
    for i, g in ((1, .44), (2, .25), (3, .13), (4, .06)):
        d = int(.33 * i * R); o[d:] += g * s[:-d]
    return hall(o, .27)


def one(style, speed, depth, gain, shake, lang, text):
    a, _ = K.create(text, voice=style, speed=speed / depth, lang=lang)
    i = np.flatnonzero(abs(a) > .01)
    if not len(i):
        return np.zeros(int(.2 * R))
    a = a[max(0, i[0] - 500):i[-1] + 1600]; pos = np.arange(0, len(a) - 1, depth)
    if shake:
        t = np.arange(len(pos)) / R; pos = np.clip(pos + shake * 5 * np.sin(2 * np.pi * 5.4 * t), 0, len(a) - 1)
    a = np.interp(pos, np.arange(len(a)), a); loud = a[abs(a) > .02]
    return a / (np.sqrt(np.mean(loud ** 2)) if len(loud) else 1) * .115 * gain


def say(name, text, before=''):
    k = cast.kind(name); speed, gain, shake = feeling(k, text, before); t = clean(text); x = None; own = OWN.get(base(name))
    if own:
        speed, gain, shake = speed * own[4], min(gain, 1) * own[3], shake * .5
    for j, (s, d, l) in enumerate(voice(name)):
        a = one(s, speed, d, gain * (.8 if k == 'crowd' else 1), shake, l, t)
        if x is None:
            x = a
        else:                                             # the second person of a crowd keeps time with the first
            a = np.interp(np.linspace(0, len(a) - 1, len(x)), np.arange(len(a)), a) if abs(len(a) / len(x) - 1) < .12 else a
            y = np.zeros(max(len(x), len(a) + 900)); y[:len(x)] += x; y[900:900 + len(a)] += a * .8; x = y
    if k == 'divine':
        x = echo(np.concatenate([x, np.zeros(int(1.9 * R))]))
    return x


# ---------- the sounds under a few chapters: from verse, to verse, what, how loud ----------
SOUND = {'Genesis 1': [(1, 10, 'waves', .5)], 'Genesis 7': [(10, 24, 'rain', 1)], 'Genesis 8': [(1, 12, 'waves', .5)], 'Genesis 19': [(24, 28, 'fire', .9)], 'Exodus 3': [(2, 6, 'fire', .8)], 'Exodus 9': [(22, 34, 'thunder', .8)], 'Exodus 10': [(13, 19, 'wind', .7)],
 'Exodus 14': [(19, 31, 'waves', .9)], 'Exodus 19': [(16, 20, 'thunder', 1)], 'Exodus 20': [(18, 21, 'thunder', .8)], 'Leviticus 9': [(23, 24, 'fire', .7)], 'Joshua 3': [(13, 17, 'waves', .7)], '1 Kings 18': [(38, 39, 'fire', 1), (41, 46, 'rain', .9)], '1 Kings 19': [(11, 12, 'wind', 1)],
 '2 Kings 2': [(8, 14, 'wind', .8)], 'Job 38': [(1, 41, 'wind', .5)], 'Psalms 23': [(1, 6, 'water', .5)], 'Psalms 29': [(3, 9, 'thunder', .8)], 'Psalms 46': [(1, 7, 'waves', .5)], 'Psalms 77': [(16, 19, 'thunder', .6)], 'Psalms 93': [(3, 4, 'waves', .8)], 'Psalms 107': [(23, 30, 'waves', .9)],
 'Ezekiel 1': [(4, 28, 'wind', .6)], 'Daniel 3': [(19, 27, 'fire', .8)], 'Jonah 1': [(4, 16, 'storm', 1)], 'Jonah 2': [(1, 10, 'waves', .5)], 'Nahum 1': [(3, 8, 'wind', .6)], 'Matthew 8': [(23, 27, 'storm', .9)], 'Matthew 14': [(22, 33, 'storm', .8)], 'Matthew 27': [(45, 54, 'thunder', .6)], 'Mark 1': [(5, 11, 'water', .5)],
 'Mark 4': [(35, 41, 'storm', .9)], 'Mark 6': [(47, 53, 'storm', .8)], 'Luke 5': [(1, 11, 'waves', .5)], 'Luke 8': [(22, 25, 'storm', .9)], 'John 6': [(16, 21, 'storm', .8)], 'John 21': [(1, 14, 'waves', .5)], 'Acts 2': [(1, 4, 'wind', .9)], 'Acts 27': [(13, 44, 'storm', .8)], 'Acts 28': [(1, 6, 'rain', .5)],
 'Revelation 4': [(5, 6, 'thunder', .7)], 'Revelation 8': [(5, 12, 'thunder', .7)], 'Revelation 11': [(19, 19, 'thunder', .9)], 'Revelation 16': [(17, 21, 'thunder', .9)], 'Revelation 22': [(1, 2, 'water', .6)]}


def band(g, n, lo, hi):
    f = np.fft.rfft(g.standard_normal(n)); w = np.fft.rfftfreq(n, 1 / R); f *= 1 / np.sqrt(1 + (lo / np.maximum(w, 1)) ** 4) / np.sqrt(1 + (w / hi) ** 4); x = np.fft.irfft(f, n); return x / np.sqrt(np.mean(x ** 2))


def sound(what, n, seed):
    g = np.random.default_rng(seed); t = np.arange(n) / R
    slow = lambda s: np.interp(t, np.arange(0, n / R + s + 1, s), g.random(len(np.arange(0, n / R + s + 1, s))))
    wind = lambda: band(g, n, 150, 650) * (.25 + .75 * slow(2.3)); waves = lambda: band(g, n, 90, 900) * (.25 + .75 * np.clip(np.sin(2 * np.pi * t / 6.1) * .6 + np.sin(2 * np.pi * t / 3.7 + 1) * .4, 0, 1) ** 1.4)
    def thunder():
        x = np.zeros(n)
        for a in np.arange(1.5, max(2, n / R - 3), 11):
            i = int((a + g.uniform(0, 4)) * R); m = min(n - i, 5 * R)
            if m > R:
                q = np.arange(m) / R; x[i:i + m] += band(g, m, 25, 130) * np.minimum(1, q / .25) * np.exp(-q * .9) * 1.6
        return x
    if what == 'fire':
        x = band(g, n, 60, 320) * .35
        for i in g.integers(0, max(1, n - 4000), int(n / R * 12)):
            d = int(R * g.uniform(.004, .03)); d = min(d, n - i); x[i:i + d] += g.standard_normal(d) * np.exp(-np.arange(d) / max(d, 1) * 5) * g.uniform(.5, 3)
        return x * .8
    return {'wind': wind, 'waves': waves, 'thunder': thunder, 'rain': lambda: band(g, n, 900, 5200) * (.45 + .2 * slow(3)) + wind() * .3, 'water': lambda: band(g, n, 350, 2400) * (.3 + .35 * slow(.4)), 'storm': lambda: wind() * .7 + waves() * .7 + thunder() * .5}[what]()


def chapter(book, c, out):
    began = time.time(); P = cast.whole(book, c); number = sum(len(json.loads((cast.ROOT / f'assets/bible/{b}.json').read_text())) for b in cast.BOOKS[:cast.BOOKS.index(book)]) + c
    title = {'Psalms': 'Psalm'}.get(book, re.sub('^1 ', 'First ', re.sub('^2 ', 'Second ', re.sub('^3 ', 'Third ', book))))
    if book == 'Job':
        title = 'Jobe'
    if book in ('Obadiah', 'Philemon', '2 John', '3 John', 'Jude'):
        head = title + '.'
    else:
        head = f'{title}, {"" if book == "Psalms" else "chapter "}{c}.'
    pieces = []; at = 1.6; starts = []
    def put(a, gap):
        nonlocal at
        pieces.append((at, a)); at += len(a) / R + gap
    put(say('narrator', head), 1.1); last = 'narrator'
    for v in sorted(P):
        starts.append(round(max(0, at - .15), 2)); before = ''
        for name, w in P[v]:
            if not re.search(r'\w', w):
                continue
            a = say(name, w, before); k = cast.kind(name)
            if k == 'divine':                             # the echo rings on under what follows
                pieces.append((at, a)); at += len(a) / R - 1.9 + 1.05
            else:
                put(a, .30)
            before = w if name == 'narrator' else ''; last = name
        at += .28
    n = int((at + 2.6) * R); x = np.zeros(n)
    for s, a in pieces:
        i = int(s * R); m = min(len(a), n - i); x[i:i + m] += a[:m]
    if os.environ.get('DRY'):                             # the voices alone, for listen.py
        w = Path(os.environ['DRY']) / book; w.mkdir(parents=True, exist_ok=True); sf.write(w / f'{c}.flac', x * min(1, .96 / abs(x).max()), R)
    song = melody(number); song = song / np.sqrt(np.mean(song ** 2)) * .115 * .085; under = np.resize(song, n)
    env = np.convolve(np.abs(x)[::240], np.ones(60) / 60, 'same'); duck = np.interp(np.arange(n), np.arange(len(env)) * 240, 1 - .35 * np.minimum(1, env / .05))
    for a, b, what, loud in SOUND.get(f'{book} {c}', []):
        i = int(starts[a - 1] * R); j = int((starts[b] if b < len(starts) else n / R) * R); m = j - i
        fade = np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / R / 1.8); under[i:j] += sound(what, m, number) * .0125 * loud * fade
    edge = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / R / 2.0)
    y = x + under * duck * edge; y *= min(1, .96 / abs(y).max())
    d = Path(out) / book; d.mkdir(parents=True, exist_ok=True); w = d / f'{c}.wav'; sf.write(w, y, R)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(w), '-ac', '1', '-c:a', 'aac', '-b:a', '48k', '-movflags', '+faststart', '-map_metadata', '-1', str(d / f'{c}.m4a')], check=True); w.unlink()
    (d / f'{c}.json').write_text(json.dumps({'long': round(n / R, 2), 'verses': starts}, separators=(',', ':')))
    took = time.time() - began; print(f'{book} {c}: {n / R / 60:.1f} min in {took / 60:.1f} min', flush=True); return n / R


if __name__ == '__main__':
    for ref in sys.argv[2:]:
        b, c = ref.rsplit(' ', 1); chapter(b, int(c), sys.argv[1])
