"""Render the v4 primary XR demo.

Narration clips are placed only in LUMA's silences (from the page-time voice log in
xr-demo-v4-timeline.json), captions are timed from word timestamps of the actual clips,
and the script writes separate stems so verify-xr-demo-v4.py can prove there is no overlap.
Enforces the three-minute cap.
"""
import difflib, hashlib, json, os, pathlib, re, subprocess, wave

import numpy as np

r = pathlib.Path.cwd()
ff = os.environ.get('FFMPEG', 'ffmpeg')
probe = os.environ.get('FFPROBE', 'ffprobe')
fonts = os.environ.get('SL_FONTSDIR', '/usr/share/fonts/truetype/liberation')
font = os.environ.get('SL_FONT', 'Liberation Sans')
doc = r / 'docs/submission'
out = doc / 'recordings'
tmp = r / '.tmp/xr-render-v4'
tmp.mkdir(parents=True, exist_ok=True)
meta = json.loads((doc / 'xr-demo-v4-timeline.json').read_text())
clips = {c['id']: c for c in json.loads((doc / 'xr-voice-timing-v4.json').read_text())}
HEAD = float(os.environ.get('SL_HEAD', min(a['anchor'] for a in meta['anchors']) - 0.8))  # trim dead air before the first narration
TAIL = float(os.environ.get('SL_TAIL', '0.45'))   # trim after the outro has finished
GAME_GAIN = 0.7                                    # LUMA's line ~ -18 LUFS, music bed ~ -38 LUFS
PAD = 0.3                                          # required silence between the two voices
raw = out / 'solid-light-xr-demo-v4-raw.webm'
game = r / '.tmp/xr-demo-v4-game-audio.webm'


def run(args):
    subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-y', *map(str, args)], check=True)


def duration(p):
    return float(subprocess.check_output([probe, '-v', 'error', '-show_entries', 'format=duration', '-of',
                                          'default=noprint_wrappers=1:nokey=1', str(p)], text=True))


def speech_bounds(p):
    """First and last non-silent instants of a clip (-45 dB)."""
    log = subprocess.run([ff, '-hide_banner', '-i', str(p), '-af', 'silencedetect=n=-45dB:d=0.05', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    d = duration(p)
    first = ends[0] if starts and starts[0] < 0.01 and ends else 0.0
    last = starts[-1] if starts and (len(ends) < len(starts) or ends[-1] >= d - 0.01) else d
    return first, last


def stamp(t):
    ms = max(0, round(t * 1000))
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


raw_seconds = float(meta['duration'])  # MediaRecorder WebM has no duration header
end_t = min(raw_seconds, max(a['anchor'] + clips[a['id']]['audioSeconds'] for a in meta['anchors']) + 1.0 + TAIL)
length = end_t - HEAD
luma = [{**v, 'start': v['start'] - HEAD, 'end': v['end'] - HEAD} for v in meta['lumaVoice']]

# Place each clip at its anchor, then make sure its speech keeps PAD seconds from every LUMA line.
placed = []
for a in meta['anchors']:
    c = clips[a['id']]
    s0, s1 = speech_bounds(r / c['audio'])
    start = a['anchor'] - HEAD
    nxt = min([v['start'] for v in luma if v['start'] > start + s0 - PAD] or [1e9])
    if start + s1 + PAD > nxt:
        start = nxt - PAD - s1
    prev = max([v['end'] for v in luma if v['end'] <= start + s1] or [-1e9])
    assert start + s0 - PAD >= prev, (a['id'], start, prev)
    assert start >= 0 and start + s1 < length, (a['id'], start)
    placed.append({'id': a['id'], 'start': round(start, 3), 'speechStart': round(start + s0, 3),
                   'speechEnd': round(start + s1, 3), 'audio': c['audio'], 'text': c['text'],
                   'criterion': c.get('criterion', [])})

SR = 48000


def decode(p, filters='anull'):
    data = subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-i', str(p), '-af', filters, '-ac', '2', '-ar', str(SR),
                           '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(data, dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0


def write(path, x):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def place(items, total):
    """Sum clips into one buffer at exact sample offsets (no filter-graph timestamp surprises)."""
    buf = np.zeros((int(round(total * SR)), 2))
    for start, x in items:
        i = int(round(start * SR))
        j = min(len(buf), i + len(x))
        buf[i:j] += x[: j - i]
    return buf


# Narration stem: each clip loudness-normalised on its own, then placed at its slot.
narr = tmp / 'narration-stem.wav'
write(narr, place([(p['start'], decode(r / p['audio'], 'loudnorm=I=-17:TP=-2:LRA=9')) for p in placed], length))

# Game stem (music + LUMA + effects) as recorded in-app, trimmed and gained like the final mix.
game_stem = tmp / 'game-stem.wav'
g = decode(game, f'volume={GAME_GAIN}')[int(round(HEAD * SR)):]
write(game_stem, place([(0, g)], length))

# Refine each logged LUMA start (10 ms page polling) against the recorded game audio by cross-correlation.
gm = g.mean(axis=1)[::6]  # 8 kHz mono
for v in luma:
    c = decode(cue_dir_ := r / 'src/game/audio' / f"{v['cue']}.m4a").mean(axis=1)[::6]
    lo = max(0, int((v['start'] - 0.4) * 8000)); hi = int((v['start'] + 0.4) * 8000) + len(c)
    corr = np.correlate(gm[lo:hi], c, 'valid')
    v['logged'] = round(v['start'], 3)
    v['start'] = round((lo + int(np.argmax(corr))) / 8000, 3)
    v['end'] = round(v['start'] + len(c) / 8000, 3)

# LUMA-only stem rebuilt from the bundled voice files at the logged start times (for the overlap check),
# at the level they have in the game stem (in-app volume 0.8 x GAME_GAIN).
cue_dir = r / 'src/game/audio'
luma_stem = tmp / 'luma-stem.wav'
write(luma_stem, place([(v['start'], decode(cue_dir / f"{v['cue']}.m4a", f'volume={0.8 * GAME_GAIN}')) for v in luma], length))

# Captions from word timestamps of each clip (OpenAI transcription of the generated audio).
def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower().replace('two', '2'))

LUMA_LINES = {  # what the bundled in-app voice files actually say (checked by transcription)
    'intro': 'Hello, I am LUMA. Your outline gives us length and height. I will find the depth. Pinch and hold, trace a closed loop around the ribbon, then release.',
    'build': 'We found a safe route. Watch our traveler cross the light.',
    'success': 'We made it together. Choose Next level when you are ready.',
    'chapter2': 'First draw around the short ribbon. Let us see how far our light can reach.',
    'length': 'I can add depth, but I cannot add missing length. Extend your cyan outline across the amber marks.',
}


def caption_chunks(text, words, offset):
    script = text.split()
    a = [norm(w) for w in script]
    b = [norm(w['word']) for w in words]
    times = [None] * len(script)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ('equal', 'replace') and j2 > j1:
            for k in range(i1, i2):
                j = j1 + min(k - i1, j2 - j1 - 1)
                times[k] = (words[j]['start'], words[j]['end'])
    for k in range(len(times)):  # fill unmatched words from neighbours
        if times[k] is None:
            prev = next((times[x] for x in range(k - 1, -1, -1) if times[x]), (0, 0))
            nxt = next((times[x] for x in range(k + 1, len(times)) if times[x]), prev)
            times[k] = (prev[1], nxt[0] if nxt[0] > prev[1] else prev[1] + 0.2)
    # Break at sentence punctuation (or a clause after 4+ words); max 7 words / ~40 characters.
    chunk, chunks = [], []
    for k, w in enumerate(script):
        chunk.append(k)
        text_so_far = ' '.join(script[x] for x in chunk)
        last = k == len(script) - 1
        if not last and (w[-1] in '.?!' or (w[-1] in ',:;' and len(chunk) >= 4) or len(chunk) >= 7 or len(text_so_far) >= 40):
            chunks.append(chunk)
            chunk = []
    if chunk:
        chunks.append(chunk)
    result = []
    for ci, ch in enumerate(chunks):
        begin = offset + times[ch[0]][0]
        end = offset + times[ch[-1]][1] + 0.25
        if ci + 1 < len(chunks):
            end = min(end, offset + times[chunks[ci + 1][0]][0] - 0.02)
        result.append([begin, end, ' '.join(script[x] for x in ch)])
    return result


entries = []
for p in placed:
    asr = json.loads((doc / 'xr-v4-asr/narration' / (p['id'] + '.json')).read_text())
    entries += [(b, e, t) for b, e, t in caption_chunks(p['text'].replace('Luma', 'LUMA'), asr['words'], p['start'])]
for v in luma:  # LUMA's own lines, in amber, so viewers can tell the two voices apart
    asr = json.loads((doc / 'xr-v4-asr/luma' / (v['cue'] + '.json')).read_text())
    chunks = caption_chunks(LUMA_LINES[v['cue']], asr['words'], v['start'])
    for i, (b, e, t) in enumerate(chunks):
        label = 'LUMA: ' if i == 0 else ''
        entries.append((b, e, f'<font color="#ffc46b">{label}{t}</font>'))
entries.sort()
srt = doc / 'solid-light-xr-demo-v4.srt'
srt.write_text('\n'.join(f'{i+1}\n{stamp(b)} --> {stamp(e)}\n{t}\n' for i, (b, e, t) in enumerate(entries)))

subfile = str(srt).replace(':', '\\:')
filters = (
    f'[0:v]trim=start={HEAD:.3f}:end={end_t:.3f},setpts=PTS-STARTPTS,fps=30,'
    'scale=1280:720:force_original_aspect_ratio=decrease:flags=lanczos,'
    'pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x06101b,'
    f"subtitles='{subfile}':fontsdir={fonts}:"
    f"force_style='FontName={font},FontSize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BackColour=&H80000000,BorderStyle=4,Outline=1,Shadow=0,Alignment=2,MarginV=22'[v];"
    '[1:a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]'
)
final = out / 'solid-light-xr-demo-v4.mp4'
run(['-i', raw, '-i', narr, '-i', game_stem, '-filter_complex', filters, '-map', '[v]', '-map', '[a]',
     '-t', f'{length:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', final])
# Decoded final mix for the clipping check.
run(['-i', final, '-vn', '-c:a', 'pcm_s16le', tmp / 'final-mix.wav'])
seconds = duration(final)
assert seconds < 180, seconds
render = {'head': HEAD, 'end': round(end_t, 3), 'length': round(length, 3), 'gameGain': GAME_GAIN, 'pad': PAD,
          'narration': placed, 'luma': luma, 'captions': len(entries)}
(tmp / 'render.json').write_text(json.dumps(render, indent=2))
print(json.dumps({'file': str(final.relative_to(r)), 'seconds': seconds,
                  'sha256': hashlib.sha256(final.read_bytes()).hexdigest(), 'captions': len(entries)}))
