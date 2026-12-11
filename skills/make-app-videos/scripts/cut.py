"""Turn a list of takes to keep into frame-exact keep ranges, a preview WAV and the overlay's timing.

usage: cut.py <talk.wav (16 kHz mono)> <takes.json> <keeps.json> --fps 30000/1001
              [--preview cut.wav] [--sections talk-sections.json]

takes.json is a list, in the order of the final video:
  {"section": "intro", "start": 8.3, "end": 11.0}
  "start" and "end" are any time inside the first and the last word to keep. The script walks
  out to where the voice starts and stops. Give "end" as [a, b] to cut inside one breath instead:
  the cut goes to the longest pause between a and b. "trimStartFrames" drops frames from the
  start of a take, for a click or a breath right before the first word.
"""
import argparse
import json
import wave
from fractions import Fraction

import numpy as np

WINDOW_SECONDS = 0.01
VOICE_ABOVE_FLOOR_DB = 12
LEAD_SECONDS = 0.10
TAIL_SECONDS = 0.20
BRIDGE_WINDOWS = 3

parser = argparse.ArgumentParser()
parser.add_argument('wav')
parser.add_argument('takes')
parser.add_argument('keeps')
parser.add_argument('--fps', required=True, help="the footage's frame rate, as ffprobe prints it")
parser.add_argument('--preview')
parser.add_argument('--sections')
args = parser.parse_args()
fps = Fraction(args.fps)

with wave.open(args.wav) as w:
    rate = w.getframerate()
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

window = int(rate * WINDOW_SECONDS)
count = len(audio) // window
db = 20 * np.log10(np.sqrt((audio[: count * window].reshape(count, window) ** 2).mean(axis=1) + 1e-12))
voiced = np.concatenate([db > np.percentile(db, 10) + VOICE_ABOVE_FLOOR_DB, np.zeros(BRIDGE_WINDOWS + 1, dtype=bool)])


def index(seconds):
    return int(seconds / WINDOW_SECONDS)


def speech_start(hint):
    i = index(hint)
    while not voiced[i]:
        i += 1
    while i > BRIDGE_WINDOWS and voiced[i - BRIDGE_WINDOWS : i].any():
        i -= 1
    return i * WINDOW_SECONDS


def speech_end(hint):
    i = index(hint)
    while voiced[i : i + BRIDGE_WINDOWS + 1].any():
        i += 1
    return i * WINDOW_SECONDS


def longest_pause(a, b):
    best, start = (a, a), None
    for i in range(index(a), index(b) + 1):
        if not voiced[i] and start is None:
            start = i
        if (voiced[i] or i == index(b)) and start is not None:
            if (i - start) * WINDOW_SECONDS > best[1] - best[0]:
                best = (start * WINDOW_SECONDS, i * WINDOW_SECONDS)
            start = None
    return best


with open(args.takes) as f:
    takes = json.load(f)

keeps, position = [], 0
for take in takes:
    start = speech_start(take['start'])
    if isinstance(take['end'], list):
        pause = longest_pause(*take['end'])
        end, tail = pause[0], min(TAIL_SECONDS, (pause[1] - pause[0]) * 0.6)
    else:
        end, tail = speech_end(take['end']), TAIL_SECONDS
    frame_in = round((start - LEAD_SECONDS) * fps) + take.get('trimStartFrames', 0)
    frame_out = round((end + tail) * fps)
    keeps.append({'section': take['section'], 'frameIn': frame_in, 'frameOut': frame_out, 'at': position})
    print(
        f"{take['section']:20s} source {float(frame_in / fps):7.2f}-{float(frame_out / fps):7.2f}"
        f"  ({float((frame_out - frame_in) / fps):5.2f}s)  at {float(position / fps):6.2f}"
    )
    position += frame_out - frame_in
print(f'total {position} frames, {float(position / fps):.2f}s')

with open(args.keeps, 'w') as f:
    json.dump({'fps': [fps.numerator, fps.denominator], 'keeps': keeps}, f, indent=1)

if args.sections:
    frames_by_section = {}
    for keep in keeps:
        frames_by_section[keep['section']] = frames_by_section.get(keep['section'], 0) + keep['frameOut'] - keep['frameIn']
    with open(args.sections, 'w') as f:
        json.dump([{'section': s, 'frames': n} for s, n in frames_by_section.items()], f, indent=2)
        f.write('\n')

if args.preview:
    cut = np.concatenate([audio[int(k['frameIn'] / fps * rate) : int(k['frameOut'] / fps * rate)] for k in keeps])
    with wave.open(args.preview, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((cut * 32767).astype(np.int16).tobytes())
