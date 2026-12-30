"""python3 plan.py <how many computers> <which one, from 0>: its share of the chapters, about the same number of words each."""
import json, sys
from pathlib import Path
import cast
n, me = int(sys.argv[1]), int(sys.argv[2]); L = []
for b in cast.BOOKS:
    for c, v in json.loads((cast.ROOT / f'assets/bible/{b}.json').read_text()).items():
        L.append((sum(len(x.split()) for x in v.values()), b, c))
load = [0] * n; mine = []
for w, b, c in sorted(L, reverse=True):
    i = load.index(min(load)); load[i] += w + 25
    if i == me:
        mine.append((b, c))
print('\n'.join(f'{b} {c}' for b, c in sorted(mine, key=lambda x: (cast.BOOKS.index(x[0]), int(x[1])))))
