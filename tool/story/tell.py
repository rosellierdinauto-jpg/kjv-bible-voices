"""python3 tell.py 3 20 : speaks every line of the talking children's stories (part 3 of 20). The stories themselves are
read from thekingdomstewards.org and are © 2026 The Kingdom Stewards; only the casting is kept here."""
import json, re, sys, time, urllib.request
from pathlib import Path
import actors
FACE = 'happy sad angry wow sleep'.split(); a, b = map(int, sys.argv[1:3]); t0 = time.time(); sec = 0
CAST = json.loads((Path(__file__).parent / 'casting.json').read_text())
get = lambda n: json.loads(urllib.request.urlopen(urllib.request.Request(f'https://thekingdomstewards.org/stories/films/{n}.json', headers={'User-Agent': 'kjv-bible-voices'}), timeout=60).read())


def face(l, s):
    for x in l.get('acts', []):
        if x['n'] == l['w'] and 'face' in x: return x['face']
    m = re.search(r';\s*' + l['w'] + r' ([^;]*)', s['scene']); return next((w for w in (m[1].split() if m else []) if w in FACE), None)


for id in sorted(CAST, key=lambda x: x)[a::b]:
    d = get(id); P = CAST[id]; actors.seats(id, P)
    for s in d['slides']:
        for l in s['lines']:
            x = s['text'][l['c'][0]:l['c'][1]]; w = l['w']
            if w != 'n': x = x[1:-1]
            for who, k in ([('all1', 'man'), ('all2', 'man3'), ('all3', 'old')] if w == 'all' else [(w, 'n' if w == 'n' else P[w])]):
                sec += len(actors.say(id, who, k, x, face(l, s), s['mu'])[0]) / 24000
    print(f'{id}: {sec / 60:.0f} min of speech in {(time.time() - t0) / 60:.0f}', flush=True)
