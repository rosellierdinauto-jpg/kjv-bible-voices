"""One zip for each book, and index.json: for every chapter its length, size and the second each verse begins."""
import hashlib, json, sys, zipfile
from pathlib import Path
import cast
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True); index = {}; missing = []
for b in cast.BOOKS:
    t = json.loads((cast.ROOT / f'assets/bible/{b}.json').read_text()); z = None
    for c in t:
        a, j = src / b / f'{c}.m4a', src / b / f'{c}.json'
        if not a.exists() or not j.exists():
            missing.append(f'{b} {c}'); continue
        d = json.loads(j.read_text()); assert len(d['verses']) == len(t[c]), (b, c)
        assert all(x < y for x, y in zip(d['verses'], d['verses'][1:])) and d['verses'][-1] < d['long'], (b, c)
        z = z or zipfile.ZipFile(out / (b.replace(' ', '_') + '.zip'), 'w', zipfile.ZIP_STORED)
        z.write(a, f'{b}/{c}.m4a'); raw = a.read_bytes()
        index.setdefault(b, {})[c] = {'long': d['long'], 'size': len(raw), 'sha': hashlib.sha256(raw).hexdigest()[:16], 'verses': d['verses']}
    if z:
        z.close()
(out / 'index.json').write_text(json.dumps(index, separators=(',', ':')))
print(sum(len(x) for x in index.values()), 'chapters,', round(sum(c['long'] for b in index.values() for c in b.values()) / 3600, 1), 'hours; missing', len(missing), missing[:20])
(out / 'missing.txt').write_text('\n'.join(missing) or 'none')
