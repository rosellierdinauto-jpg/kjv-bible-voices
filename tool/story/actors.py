"""The voices of the talking stories: the same people as in the Bible reading (tool/voice), acting out each line.
say(story, who, kind, line, face, mood) -> sound at 24 kHz, and the seconds of echo after the last word."""
import hashlib, os, re, sys, zlib
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'voice'))
import record as B
R = 24000; CACHE = Path(os.environ.get('LINES', '/home/claude/voice/cache2')); CACHE.mkdir(exist_ok=True)
# the short names used in the scripts, for people who also speak in the Bible reading
FULL = dict(abram='Abraham', gab='Gabriel', hez='Hezekiah', isa='Isaiah', jer='Jeremiah', jez='Jezebel', neb='Nebuchadnezzar', neh='Nehemiah', nic='Nicodemus', sol='Solomon', jeho='Jehoshaphat', eliezer='Eliezer', cleo='Cleopas', meph='Mephibosheth', reho='Rehoboam', sarah='Sarah', zek='Zedekiah', mary='Mary')
LADY = {'woman', 'woman2', 'oldwoman', 'queen', 'girl', 'donkey'}
SAYS = [(r'\bCherith\b', 'Keerith'), (r'\bZarephath\b', 'Zarry-fath'), (r'\bEliab\b', 'Eel-eye-ab'), (r'\bBalaam\b', 'Bay-lum'), (r'\bBalak\b', 'Bay-lack'), (r'\bHoreb\b', 'Hor-eb'), (r'\bshew', 'show'), ('’', "'"), ('[“”]', '')]
_cast = {}


def seat(who, kind):
    """(which list, which place in it, chosen by name for the whole Bible?)"""
    name = FULL.get(who, who.capitalize()); n = zlib.crc32(name.encode())
    if kind in LADY:
        return 'f', B.GIRL.get(name, n % 15), name in B.GIRL
    return 'm', B.SET.get(name, n % 15), name in B.SET


def seats(story, people):
    """Nobody in one story sounds like somebody else in it. People known from the Bible reading choose first."""
    taken = set(); out = {}
    for who, kind in sorted(people.items(), key=lambda p: (not seat(*p)[2], p[0])):
        if kind in ('jesus', 'god', 'whisper', 'n'):
            continue
        g, i, fixed = seat(who, kind); tone = kind in ('boy', 'girl')
        if tone:
            g, i = 'f', zlib.crc32(who.encode()) % 15
        while (g, i) in taken:
            i = (i + 1) % 15
        taken.add((g, i)); out[who] = (g, i)
    _cast[story] = out


# how it is said: speed, loudness, tremble
FACE = dict(angry=(.99, 1.2, 0), sad=(.85, .9, .3), wow=(.97, 1.1, 0), happy=(.98, 1.06, 0), sleep=(.82, .75, 0))
TELL = dict(tender=(.92, .97, 0), drama=(.88, .9, 0), thrilling=(1.0, 1.1, 0), adventure=(.97, 1.04, 0), triumph=(.96, 1.08, 0), funny=(.99, 1.04, 0), mystery=(.89, .9, 0), suspense=(.92, .96, 0))


def say(story, who, kind, line, face=None, mood='tender'):
    t = line
    for a, b in SAYS:
        t = re.sub(a, b, t)
    t = B.clean(t); tail = 0.; hall = 0.; more = 1.
    if kind == 'n':
        s, d, l = B.voice('narrator')[0]; speed, gain, shake = TELL[mood]
    elif kind in ('god', 'whisper'):
        s, d, l = B.voice('God')[0]; speed, gain, shake = B.feeling('divine', t, ''); tail = 1.9
        if kind == 'whisper':
            speed, gain = .82, .6
        elif face == 'angry':
            gain *= 1.08
    elif kind == 'jesus':
        s, d, l = B.voice('Jesus')[0]; speed, gain, shake = B.feeling('jesus', t, ''); speed *= 1.03
    else:
        g, i = _cast[story][who]; x = (B.WOMEN if g == 'f' else B.MEN)[i]; s, d, l = B.mix(x['mix']), x['depth'], x['lang']
        speed, gain, shake = FACE.get(face) or ((.99, 1.14, 0) if '!' in line else B.feeling('m', t, '')); speed *= 1.03
        if kind in ('boy', 'girl'): d *= 1.09
        elif kind == 'young': d *= 1.03
        elif kind in ('old', 'oldwoman'): speed *= .93; shake = max(shake, .12)
        elif kind == 'king': speed *= .97; hall = .05
        elif kind == 'giant': d *= .84; speed *= .80; gain *= 1.15; hall = .12
        elif kind == 'angel': hall = .10; speed *= .96
        elif kind == 'donkey': d *= .88
        elif kind == 'bad': d *= .96
    f = CACHE / (hashlib.md5(repr((kind, story if kind not in ('n', 'god', 'jesus', 'whisper') else '', who, d, round(speed, 3), round(gain, 3), shake, hall, t, 1)).encode()).hexdigest() + '.flac')
    if not f.exists():
        a = B.one(s, speed, d, gain, shake, l, t)
        if tail: a = B.echo(np.concatenate([a, np.zeros(int(tail * R))]))
        elif hall: a = B.hall(np.concatenate([a, np.zeros(int(.5 * R))]), hall, 1.2)
        q = f.with_suffix(f'.{os.getpid()}.flac'); sf.write(q, np.clip(a, -.97, .97), R); q.rename(f)
    return sf.read(f)[0], tail or (.5 if hall else 0.)
