"""Shorten long silences inside keep ranges, and write the new keeps, sections and a preview WAV.

usage: trim_pauses.py <talk.wav> <keeps.json> <out-keeps.json> <out-sections.json> <preview.wav>
"""
import json
import sys
import wave
from fractions import Fraction

import numpy as np

WINDOW_SECONDS = 0.01
VOICE_BELOW_PEAK_DB = 27
MIN_PAUSE_SECONDS = 0.55
TAIL_SECONDS = 0.18
LEAD_SECONDS = 0.12

wav_path, keeps_path, out_keeps, out_sections, preview = sys.argv[1:6]
with wave.open(wav_path) as w:
    rate = w.getframerate()
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
window = int(rate * WINDOW_SECONDS)
count = len(audio) // window
db = 20 * np.log10(np.sqrt((audio[: count * window].reshape(count, window) ** 2).mean(axis=1) + 1e-12))
voiced = db > np.percentile(db, 95) - VOICE_BELOW_PEAK_DB
print('threshold', np.percentile(db, 95) - VOICE_BELOW_PEAK_DB)

with open(keeps_path) as f:
    data = json.load(f)
fps = Fraction(*data['fps'])

keeps, position, removed = [], 0, 0
for keep in data['keeps']:
    first, last = int(keep['frameIn'] / fps / WINDOW_SECONDS), int(keep['frameOut'] / fps / WINDOW_SECONDS)
    pieces, piece_in, run_start = [], keep['frameIn'], None
    for i in range(first, last + 1):
        silent = i < last and not voiced[i]
        if silent and run_start is None:
            run_start = i
        if not silent and run_start is not None:
            start, end = run_start * WINDOW_SECONDS, i * WINDOW_SECONDS
            inside = run_start > first and i < last
            if inside and end - start >= MIN_PAUSE_SECONDS:
                frame_out = round((start + TAIL_SECONDS) * fps)
                frame_in = round((end - LEAD_SECONDS) * fps)
                pieces.append((piece_in, frame_out))
                removed += frame_in - frame_out
                piece_in = frame_in
            run_start = None
    pieces.append((piece_in, keep['frameOut']))
    for frame_in, frame_out in pieces:
        keeps.append({'section': keep['section'], 'frameIn': frame_in, 'frameOut': frame_out, 'at': position})
        position += frame_out - frame_in

print(f'{len(data["keeps"])} -> {len(keeps)} keeps, removed {float(removed / fps):.1f}s, total {position} frames, {float(position / fps):.2f}s')
with open(out_keeps, 'w') as f:
    json.dump({'fps': [fps.numerator, fps.denominator], 'keeps': keeps}, f, indent=1)

frames_by_section = {}
for keep in keeps:
    frames_by_section[keep['section']] = frames_by_section.get(keep['section'], 0) + keep['frameOut'] - keep['frameIn']
with open(out_sections, 'w') as f:
    json.dump([{'section': s, 'frames': n} for s, n in frames_by_section.items()], f, indent=2)
    f.write('\n')

cut = np.concatenate([audio[int(k['frameIn'] / fps * rate) : int(k['frameOut'] / fps * rate)] for k in keeps])
with wave.open(preview, 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes((cut * 32767).astype(np.int16).tobytes())
