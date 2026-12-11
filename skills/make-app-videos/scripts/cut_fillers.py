"""Cut "uh" and "um" out of a cut, but only where the footage is quiet on both sides of the filler.

usage: cut_fillers.py <talk.wav> <cut.wav> <keeps.json> <out-keeps.json> <out-sections.json> <preview.wav>
                      [<from>-<to> ...]   windows of the cut, in seconds, to leave alone

<cut.wav> is the preview of <keeps.json>. Whisper drops fillers unless its prompt is full of them,
and the prompt only reaches one window, so the preview is transcribed in short chunks.

A filler that runs straight into the next word has no quiet point, and a cut placed by Whisper's
word times goes through the word. Such fillers are left in and listed.
"""
import json
import re
import sys
import wave
from fractions import Fraction

import mlx_whisper
import numpy as np

MODEL = 'mlx-community/whisper-large-v3-turbo'
FILLER_PROMPT = 'Umm, uh, so, uh, I, um, hmm, I think, uh, that, er, like, um,'
FILLERS = {'uh', 'um', 'umm', 'uhh', 'hmm', 'er', 'ah', 'eh', 'mm', 'uhm', 'hm', 'erm'}
CHUNK_SECONDS = 24
OVERLAP_SECONDS = 2
SENTENCE_REST_SECONDS = 0.17
SEARCH_SECONDS = 0.25
QUIET_DB = -28
STEP_SECONDS = 0.01
MIN_CUT_FRAMES = 5


def read_wav(path):
    with wave.open(path) as w:
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


talk_path, cut_path, keeps_path, out_keeps, out_sections, preview = sys.argv[1:7]
protected = [tuple(float(v) for v in window.split('-')) for window in sys.argv[7:]]
rate, talk = read_wav(talk_path)
_, cut_audio = read_wav(cut_path)
with open(keeps_path) as f:
    data = json.load(f)
fps = Fraction(*data['fps'])


def is_filler(word):
    return re.sub(r'[^a-z]', '', word['word'].lower()) in FILLERS


STEP = int(STEP_SECONDS * rate)
ENVELOPE = np.array([np.sqrt((talk[i : i + STEP] ** 2).mean()) for i in range(0, len(talk) - STEP, STEP)])
SPEECH_LEVEL = np.percentile(ENVELOPE, 95)


def level_db(seconds):
    """Loudness of the 30 ms around a time of the source, relative to the speech level."""
    i = int(seconds / STEP_SECONDS)
    return 20 * np.log10(max(ENVELOPE[max(i - 1, 0) : i + 2].mean(), 1e-6) / SPEECH_LEVEL)


def quietest(from_seconds, to_seconds):
    return float(min(np.arange(from_seconds, max(to_seconds, from_seconds + STEP_SECONDS), STEP_SECONDS), key=level_db))


def keep_at(cut_seconds):
    frame = cut_seconds * fps
    return next((k for k in data['keeps'] if k['at'] <= frame < k['at'] + k['frameOut'] - k['frameIn']), None)


def source_seconds(keep, cut_seconds):
    return float(keep['frameIn'] / fps) + cut_seconds - float(keep['at'] / fps)


gaps = []
total = len(cut_audio) / rate
chunk_start = 0.0
while chunk_start < total:
    chunk = cut_audio[int(chunk_start * rate) : int((chunk_start + CHUNK_SECONDS + OVERLAP_SECONDS) * rate)]
    result = mlx_whisper.transcribe(
        chunk, path_or_hf_repo=MODEL, language='en', word_timestamps=True,
        condition_on_previous_text=False, initial_prompt=FILLER_PROMPT,
    )
    words = [word for segment in result['segments'] for word in segment['words']]
    i = 0
    while i < len(words):
        if not is_filler(words[i]):
            i += 1
            continue
        j = i
        while j < len(words) and is_filler(words[j]):
            j += 1
        if 0 < i and j < len(words):
            start, end = chunk_start + words[i - 1]['end'], chunk_start + words[j]['start']
            # the overlap belongs to the next chunk
            if start < chunk_start + CHUNK_SECONDS:
                gaps.append((start, end, words[i - 1]['word'].strip(), words[j]['word'].strip()))
        i = j
    chunk_start += CHUNK_SECONDS

cuts_by_keep = {}
for start, end, before, after in gaps:
    keep = keep_at(start)
    if keep is None or keep is not keep_at(end) or any(a <= start <= b for a, b in protected):
        continue
    filler_from, filler_to = source_seconds(keep, start), source_seconds(keep, end)
    middle = (filler_from + filler_to) / 2
    out_seconds = quietest(filler_from - 0.03, min(filler_from + SEARCH_SECONDS, middle))
    in_seconds = quietest(max(filler_to - SEARCH_SECONDS, middle), filler_to + 0.03)
    if max(level_db(out_seconds), level_db(in_seconds)) > QUIET_DB:
        print(f'{start:7.2f} {before:>14s} | {after:14s} left in, no quiet point to cut at')
        continue
    if before[-1] in '.?!':
        out_seconds = min(out_seconds + SENTENCE_REST_SECONDS, in_seconds)
    frame_out = round(out_seconds * fps)
    frame_in = round(in_seconds * fps)
    if frame_in - frame_out < MIN_CUT_FRAMES:
        continue
    cuts_by_keep.setdefault(keep['at'], []).append((frame_out, frame_in))
    print(f'{start:7.2f} {before:>14s} | {after:14s} -{float((frame_in - frame_out) / fps):.2f}s')

keeps, position = [], 0
for keep in data['keeps']:
    piece_in = keep['frameIn']
    for frame_out, frame_in in sorted(cuts_by_keep.get(keep['at'], [])):
        if frame_out <= piece_in:
            continue
        keeps.append({'section': keep['section'], 'frameIn': piece_in, 'frameOut': frame_out, 'at': position})
        position += frame_out - piece_in
        piece_in = frame_in
    keeps.append({'section': keep['section'], 'frameIn': piece_in, 'frameOut': keep['frameOut'], 'at': position})
    position += keep['frameOut'] - piece_in

print(f'{len(data["keeps"])} -> {len(keeps)} keeps, total {position} frames, {float(position / fps):.2f}s')
with open(out_keeps, 'w') as f:
    json.dump({'fps': [fps.numerator, fps.denominator], 'keeps': keeps}, f, indent=1)

frames_by_section = {}
for keep in keeps:
    frames_by_section[keep['section']] = frames_by_section.get(keep['section'], 0) + keep['frameOut'] - keep['frameIn']
with open(out_sections, 'w') as f:
    json.dump([{'section': s, 'frames': n} for s, n in frames_by_section.items()], f, indent=2)
    f.write('\n')

result = np.concatenate([talk[int(k['frameIn'] / fps * rate) : int(k['frameOut'] / fps * rate)] for k in keeps])
with wave.open(preview, 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes((result * 32767).astype(np.int16).tobytes())
