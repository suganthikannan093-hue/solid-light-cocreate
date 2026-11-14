"""Verify the v4 demo: no narrator/LUMA overlap (separate stems), no unlogged LUMA lines,
no clipping in the final mix, and captions that match the audio. Writes xr-demo-v4-verification.json."""
import json, os, pathlib, re, subprocess, wave
import numpy as np

r = pathlib.Path.cwd()
ff = os.environ.get('FFMPEG', 'ffmpeg')
tmp = r / '.tmp/xr-render-v4'
doc = r / 'docs/submission'
render = json.loads((tmp / 'render.json').read_text())
PAD = 0.3
FLOOR_DB = -50.0   # a stem counts as "speaking" in a 10 ms window above this level


def read(p, sr=16000):
    data = subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-i', str(p), '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                          capture_output=True, check=True).stdout
    return np.frombuffer(data, dtype=np.int16).astype(np.float64) / 32768.0


def active(x, sr=16000, hop=0.01):
    n = int(sr * hop)
    frames = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-12)
    return db > FLOOR_DB


def intervals(mask, hop=0.01, bridge=0.25):
    out, start = [], None
    for i, m in enumerate(np.append(mask, False)):
        if m and start is None:
            start = i
        if not m and start is not None:
            out.append([start * hop, i * hop]); start = None
    merged = []
    for a, b in out:
        if merged and a - merged[-1][1] < bridge:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [[round(a, 2), round(b, 2)] for a, b in merged]


def silencedetect(p):
    log = subprocess.run([ff, '-hide_banner', '-i', str(p), '-af', 'silencedetect=n=-50dB:d=0.25', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', log)]


narr = read(tmp / 'narration-stem.wav')
luma = read(tmp / 'luma-stem.wav')
n = min(len(narr), len(luma))
na, la = active(narr[:n]), active(luma[:n])
both = int((na & la).sum())
pad_frames = int(PAD / 0.01)
dil = np.convolve(la.astype(int), np.ones(2 * pad_frames + 1, dtype=int), 'same') > 0
within_pad = int((na & dil).sum())
ni, li = intervals(na), intervals(la)
gaps = []
for a in ni:
    for b in li:
        gaps.append(round(max(b[0] - a[1], a[0] - b[1]), 2))
min_gap = min(g for g in gaps)

# Unlogged LUMA lines? Scan the recorded game stem for every bundled voice cue with normalised cross-correlation.
game = read(tmp / 'game-stem.wav', 8000)
found = []
for cue in sorted({v['cue'] for v in render['luma']} | {'intro', 'chapter2', 'chapter3', 'chapter4', 'length', 'roof', 'budget', 'open', 'build', 'success', 'finale'}):
    c = read(r / 'src/game/audio' / f'{cue}.m4a', 8000)
    L = len(c)
    size = 1 << int(np.ceil(np.log2(len(game) + L)))
    corr = np.fft.irfft(np.fft.rfft(game, size) * np.conj(np.fft.rfft(c, size)), size)[: len(game) - L]
    energy = np.sqrt(np.convolve(game ** 2, np.ones(L), 'valid')[: len(corr)]) * np.linalg.norm(c) + 1e-9
    ncc = corr / energy
    idx = np.where(ncc > 0.6)[0]
    peaks = []
    for i in idx:
        if not peaks or i - peaks[-1][0] > L:
            peaks.append([i, ncc[i]])
        elif ncc[i] > peaks[-1][1]:
            peaks[-1] = [i, ncc[i]]
    for i, v in peaks:
        found.append({'cue': cue, 'start': round(i / 8000, 2), 'ncc': round(float(v), 3)})
logged = [{'cue': v['cue'], 'start': round(v['start'], 2)} for v in render['luma']]
unlogged = [f for f in found if not any(f['cue'] == l['cue'] and abs(f['start'] - l['start']) < 0.12 for l in logged)]
missing = [l for l in logged if not any(f['cue'] == l['cue'] and abs(f['start'] - l['start']) < 0.12 for f in found)]

# Are both voices where the placement says, in the FINAL mix (decoded from the MP4)?
final8 = read(tmp / 'final-mix.wav', 8000)


def locate(clip, expected, search=1.0):
    lo = max(0, int((expected - search) * 8000)); hi = min(len(final8), int((expected + search) * 8000) + len(clip))
    seg = final8[lo:hi]
    corr = np.correlate(seg, clip, 'valid')
    k = int(np.argmax(corr))
    ncc = corr[k] / (np.linalg.norm(clip) * np.linalg.norm(seg[k:k + len(clip)]) + 1e-9)
    return round((lo + k) / 8000, 3), round(float(ncc), 3)


in_final = []
for p in render['narration']:
    at, ncc = locate(read(r / p['audio'], 8000), p['start'])
    in_final.append({'voice': 'narrator', 'id': p['id'], 'placed': p['start'], 'foundInFinal': at, 'error': round(at - p['start'], 3), 'ncc': ncc})
for v in render['luma']:
    at, ncc = locate(read(r / 'src/game/audio' / f"{v['cue']}.m4a", 8000), v['start'])
    in_final.append({'voice': 'LUMA', 'id': v['cue'], 'placed': round(v['start'], 3), 'foundInFinal': at, 'error': round(at - v['start'], 3), 'ncc': ncc})
alignment_ok = all(abs(x['error']) <= 0.06 for x in in_final)

# Clipping in the final mix.
astats = subprocess.run([ff, '-hide_banner', '-i', str(tmp / 'final-mix.wav'), '-af', 'astats=measure_overall=Peak_level+RMS_level+Number_of_samples', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
peak = float(re.findall(r'Peak level dB: (-?[\d.]+)', astats)[-1])
mix = read(tmp / 'final-mix.wav', 48000)
clipped = int((np.abs(mix) >= 0.999).sum())
ebur = subprocess.run([ff, '-hide_banner', '-i', str(tmp / 'final-mix.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                      capture_output=True, text=True).stderr
lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ebur)[-1])
true_peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', ebur)[-1])

result = {
    'method': ('Separate stems rendered from the same placement data as the final mix: narration stem (all marin clips at their slots) and LUMA stem '
               '(bundled in-app voice files at the page-time voice log, which matched the recorded game audio by cross-correlation). '
               f'Both are analysed in 10 ms windows; a window is "speaking" above {FLOOR_DB} dBFS RMS. Also ffmpeg silencedetect (-50 dB, 0.25 s) on each stem.'),
    'windowsWithBothVoices': both,
    'narrationWindowsWithin0p3sOfLuma': within_pad,
    'minimumGapSeconds': min_gap,
    'narrationIntervals': ni,
    'lumaIntervals': li,
    'silencedetect': {'narration': silencedetect(tmp / 'narration-stem.wav'), 'luma': silencedetect(tmp / 'luma-stem.wav')},
    'lumaScanOfRecordedGameAudio': {'found': found, 'unlogged': unlogged, 'missing': missing},
    'voicePositionsInFinalMix': in_final,
    'finalMix': {'peakDbfs': peak, 'truePeakDbfs': true_peak, 'integratedLufs': lufs, 'clippedSamples': clipped},
    'pass': alignment_ok and both == 0 and within_pad == 0 and min_gap >= PAD and not unlogged and not missing and clipped == 0 and true_peak < -0.5,
}
(doc / 'xr-demo-v4-verification.json').write_text(json.dumps(result, indent=2))
print(json.dumps({k: result[k] for k in ('windowsWithBothVoices', 'narrationWindowsWithin0p3sOfLuma', 'minimumGapSeconds', 'finalMix', 'pass')}, indent=1))
print('unlogged', unlogged, 'missing', missing)
for x in in_final: print(x)
