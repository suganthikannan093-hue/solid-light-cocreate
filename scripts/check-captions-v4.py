"""Captions vs audio: every caption's words must be heard (OpenAI transcription of the final MP4 audio, word timestamps)
within 0.5 s of the caption's on-screen window."""
import json, pathlib, re
r = pathlib.Path.cwd()
asr = json.loads((r / 'docs/submission/xr-v4-asr/final-mix.json').read_text())
words = [(re.sub(r'[^a-z0-9]', '', w['word'].lower().replace('two', '2')), w['start'], w['end']) for w in asr['words']]
srt = (r / 'docs/submission/solid-light-xr-demo-v4.srt').read_text().strip().split('\n\n')
def sec(s):
    h, m, rest = s.split(':'); s2, ms = rest.split(','); return int(h) * 3600 + int(m) * 60 + int(s2) + int(ms) / 1000
rows, prev_end = [], 0
for block in srt:
    lines = block.split('\n'); b, e = [sec(x.strip()) for x in lines[1].split('-->')]
    text = re.sub(r'<[^>]+>', '', ' '.join(lines[2:])).replace('LUMA:', '', 1) if lines[2].startswith('<font') else ' '.join(lines[2:])
    toks = [re.sub(r'[^a-z0-9]', '', t.lower().replace('two', '2')) for t in text.split()]
    toks = [t for t in toks if t]
    heard = {w for w, s, en in words if s >= b - 0.5 and en <= e + 0.5}
    hit = sum(1 for t in toks if t in heard or t.replace('recenter', 'recenter') in heard)
    rows.append({'start': b, 'end': e, 'text': text.strip(), 'matched': hit, 'words': len(toks), 'overlapsPrevious': b < prev_end - 1e-3})
    prev_end = e
total = sum(x['words'] for x in rows); hits = sum(x['matched'] for x in rows)
weak = [x for x in rows if x['matched'] / max(1, x['words']) < 0.75]
out = {'captions': len(rows), 'wordMatchRate': round(hits / total, 3), 'captionsBelow75pct': weak, 'overlappingCaptions': sum(x['overlapsPrevious'] for x in rows)}
v = r / 'docs/submission/xr-demo-v4-verification.json'
data = json.loads(v.read_text()); data['captionsVsAudio'] = {**out, 'method': 'OpenAI whisper-1 transcription of the final MP4 audio with word timestamps; a caption word counts when the same word is heard within 0.5 s of that caption being on screen.'}
v.write_text(json.dumps(data, indent=2))
print(json.dumps(out, indent=1))
