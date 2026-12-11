"""Transcribe a talk one utterance at a time, so retakes show up as near-duplicate lines.

usage: utterances.py <talk.wav (16 kHz mono)> <out.json> [--prompt "product names and jargon"]
                     [--language en]

Needs mlx-whisper, which runs on Apple Silicon.
"""
import argparse
import json
import sys
import wave

import mlx_whisper
import numpy as np

MODEL = 'mlx-community/whisper-large-v3-turbo'
WINDOW_SECONDS = 0.02
VOICE_ABOVE_FLOOR_DB = 12
MERGE_GAP_SECONDS = 0.36
MIN_UTTERANCE_SECONDS = 0.15
PADDING_SECONDS = 0.15

parser = argparse.ArgumentParser()
parser.add_argument('wav')
parser.add_argument('out')
parser.add_argument('--prompt', default='')
parser.add_argument('--language', default='en')
args = parser.parse_args()

with wave.open(args.wav) as w:
    rate = w.getframerate()
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

window = int(rate * WINDOW_SECONDS)
count = len(audio) // window
db = 20 * np.log10(np.sqrt((audio[: count * window].reshape(count, window) ** 2).mean(axis=1) + 1e-12))
voiced = db > np.percentile(db, 10) + VOICE_ABOVE_FLOOR_DB

runs, start = [], None
for i, is_voiced in enumerate(voiced):
    if is_voiced and start is None:
        start = i
    if not is_voiced and start is not None:
        runs.append([start * WINDOW_SECONDS, i * WINDOW_SECONDS])
        start = None
if start is not None:
    runs.append([start * WINDOW_SECONDS, count * WINDOW_SECONDS])

utterances = []
for run in runs:
    if utterances and run[0] - utterances[-1][1] < MERGE_GAP_SECONDS:
        utterances[-1][1] = run[1]
    else:
        utterances.append(run)
utterances = [u for u in utterances if u[1] - u[0] > MIN_UTTERANCE_SECONDS]
print(f'{len(utterances)} utterances', file=sys.stderr)

out = []
for a, b in utterances:
    clip = audio[int(max(0, a - PADDING_SECONDS) * rate) : int((b + PADDING_SECONDS) * rate)]
    result = mlx_whisper.transcribe(
        clip,
        path_or_hf_repo=MODEL,
        language=args.language,
        word_timestamps=True,
        condition_on_previous_text=False,
        initial_prompt=args.prompt or None,
    )
    text = result['text'].strip()
    out.append({'start': round(a, 2), 'end': round(b, 2), 'text': text})
    print(f'{a:7.2f} {b:7.2f} ({b - a:5.2f})  {text}')

with open(args.out, 'w') as f:
    json.dump(out, f, indent=1)
