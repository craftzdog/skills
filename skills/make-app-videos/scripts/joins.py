"""List every join of a cut with how loud the footage is right before and right after it.

usage: joins.py <talk.wav (16 kHz mono)> <keeps.json>

Levels are in dB below the speech level (the 95th percentile). Silence is around -45. A join marked
LOUD has a side above -25: it lands inside a sound, so listen to it or move it.
"""
import json
import sys
import wave

import numpy as np

WINDOW_SECONDS = 0.01
EDGE_SECONDS = 0.04
LOUD_DB = -25

with wave.open(sys.argv[1]) as w:
    rate = w.getframerate()
    talk = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
with open(sys.argv[2]) as f:
    data = json.load(f)
fps = data['fps'][0] / data['fps'][1]
window = int(WINDOW_SECONDS * rate)
envelope = np.array([np.sqrt((talk[i : i + window] ** 2).mean()) for i in range(0, len(talk) - window, window)])
speech_level = np.percentile(envelope, 95)


def level_db(from_seconds, to_seconds):
    first = int(from_seconds / WINDOW_SECONDS)
    last = max(int(to_seconds / WINDOW_SECONDS), first + 1)
    return 20 * np.log10(max(envelope[first:last].mean(), 1e-6) / speech_level)


loud_count = 0
keeps = data['keeps']
for before, after in zip(keeps, keeps[1:]):
    out_seconds, in_seconds = before['frameOut'] / fps, after['frameIn'] / fps
    out_db = level_db(out_seconds - EDGE_SECONDS, out_seconds)
    in_db = level_db(in_seconds, in_seconds + EDGE_SECONDS)
    is_loud = max(out_db, in_db) > LOUD_DB
    loud_count += is_loud
    print(
        f"cut {after['at'] / fps:7.2f}  footage {out_seconds:7.2f} -> {in_seconds:7.2f}  "
        f"removed {in_seconds - out_seconds:5.2f} s  before {out_db:6.1f} dB  after {in_db:6.1f} dB"
        f"{'  LOUD' if is_loud else ''}"
    )
print(f'{len(keeps) - 1} joins, {loud_count} loud')
