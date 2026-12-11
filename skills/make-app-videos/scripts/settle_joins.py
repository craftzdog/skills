"""Move each join that lands in loud audio to the nearest quiet point inside the removed part.

usage: settle_joins.py <talk.wav> <keeps.json> <out-keeps.json> <out-sections.json> <preview.wav>
"""
import json
import sys
import wave
from fractions import Fraction

import numpy as np

LOUD_DB, QUIET_DB, REACH_SECONDS, STEP_SECONDS = -25, -35, 0.3, 0.01
talk_path, keeps_path, out_keeps, out_sections, preview = sys.argv[1:6]
with wave.open(talk_path) as w:
    rate = w.getframerate()
    talk = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
data = json.load(open(keeps_path))
fps = Fraction(*data['fps'])
step = int(STEP_SECONDS * rate)
envelope = np.array([np.sqrt((talk[i:i + step] ** 2).mean()) for i in range(0, len(talk) - step, step)])
speech = np.percentile(envelope, 95)


def level_db(seconds):
    i = int(seconds / STEP_SECONDS)
    return 20 * np.log10(max(envelope[max(i - 1, 0):i + 2].mean(), 1e-6) / speech)


keeps = [dict(k) for k in data['keeps']]
for a, b in zip(keeps, keeps[1:]):
    out_s, in_s = float(a['frameOut'] / fps), float(b['frameIn'] / fps)
    room = min(REACH_SECONDS, (in_s - out_s) / 2 - 0.03)
    if room <= 0:
        continue
    if level_db(out_s - 0.02) > LOUD_DB:
        later = next((t for t in np.arange(out_s, out_s + room, STEP_SECONDS) if level_db(t) < QUIET_DB), None)
        if later is not None:
            frame = round(Fraction(float(later) + 0.03) * fps)
            print(f'out {out_s:7.2f} -> {float(frame / fps):7.2f}')
            a['frameOut'] = frame
    if level_db(in_s + 0.02) > LOUD_DB:
        earlier = next((t for t in np.arange(in_s, in_s - room, -STEP_SECONDS) if level_db(t) < QUIET_DB), None)
        if earlier is not None:
            frame = round(Fraction(float(earlier) - 0.03) * fps)
            print(f'in  {in_s:7.2f} -> {float(frame / fps):7.2f}')
            b['frameIn'] = frame
position = 0
for k in keeps:
    k['at'] = position
    position += k['frameOut'] - k['frameIn']
print(position, 'frames', float(position / fps))
json.dump({'fps': data['fps'], 'keeps': keeps}, open(out_keeps, 'w'), indent=1)
sections = {}
for k in keeps:
    sections[k['section']] = sections.get(k['section'], 0) + k['frameOut'] - k['frameIn']
with open(out_sections, 'w') as f:
    json.dump([{'section': s, 'frames': n} for s, n in sections.items()], f, indent=2)
    f.write('\n')
result = np.concatenate([talk[int(k['frameIn'] / fps * rate):int(k['frameOut'] / fps * rate)] for k in keeps])
with wave.open(preview, 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes((result * 32767).astype(np.int16).tobytes())
