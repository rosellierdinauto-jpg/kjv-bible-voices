"""Listens back to every recording with a second program (Whisper, MIT) and writes how many words it heard differently."""
import json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
from faster_whisper import WhisperModel
import cast
root = Path(sys.argv[1]); m = WhisperModel('base.en', device='cpu', compute_type='int8'); rows = []
norm = lambda t: re.sub(r"[^a-z ]", '', t.lower().replace('-', ' ')).split()
for f in sorted(root.glob('*/*.flac')):
    b, c = f.parent.name, f.stem; t = json.loads((cast.ROOT / f'assets/bible/{b}.json').read_text())[c]
    want = norm(' '.join(t.values())); segs, _ = m.transcribe(str(f), beam_size=1, vad_filter=False, condition_on_previous_text=False, language='en')
    got = norm(' '.join(s.text for s in segs)); same = sum(x.size for x in SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks())
    # the longest run of words that was not heard at all: a sentence left out would show here
    gap = max([j - i for tag, i, j, k, l in SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if tag in ('delete', 'replace')] or [0])
    rows.append((round(100 * same / max(1, len(want)), 1), gap, f'{b} {c}')); print(*rows[-1], flush=True)
Path(sys.argv[2]).write_text('\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
