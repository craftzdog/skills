"""Write subtitles from a Whisper transcript (JSON with word timestamps) of the cut movie.

usage: srt.py <transcript.json> <out.srt> [--keeps keeps.json] [--fixes fixes.json]

--keeps keeps a short cue from being merged across a join of the cut.
--fixes is a list of ["misheard", "correct"] pairs, applied to each cue's text.
"""
import argparse
import json
import re
from fractions import Fraction

MAX_LINE_CHARS = 42
MAX_CUE_CHARS = 76
MAX_CUE_SECONDS = 5.5
SHORT_CUE_CHARS = 18
HOLD_SECONDS = 0.15
BREAK_BEFORE = {'and', 'so', 'that', 'right', 'in', 'of', 'to', 'like', 'while', 'through', 'which'}

parser = argparse.ArgumentParser()
parser.add_argument('transcript')
parser.add_argument('out')
parser.add_argument('--keeps')
parser.add_argument('--fixes')
args = parser.parse_args()

with open(args.transcript) as f:
    words = [word for segment in json.load(f)['segments'] for word in segment['words']]

joins = []
if args.keeps:
    with open(args.keeps) as f:
        data = json.load(f)
    fps, frames = Fraction(*data['fps']), 0
    for keep in data['keeps']:
        frames += keep['frameOut'] - keep['frameIn']
        joins.append(float(frames / fps))

fixes = []
if args.fixes:
    with open(args.fixes) as f:
        fixes = json.load(f)


def text_of(cue):
    return ''.join(word['word'] for word in cue).strip()


def ends_sentence(cue):
    return bool(re.search(r'[.!?]$', text_of(cue)))


def split(cue):
    if len(text_of(cue)) <= MAX_CUE_CHARS and cue[-1]['end'] - cue[0]['start'] <= MAX_CUE_SECONDS:
        return [cue]
    best = None
    for i in range(1, len(cue)):
        score = abs(len(text_of(cue[:i])) - len(text_of(cue[i:])))
        if cue[i - 1]['word'].strip().endswith(','):
            score -= 25
        elif cue[i]['word'].strip().lower() in BREAK_BEFORE:
            score -= 10
        if best is None or score < best[0]:
            best = (score, i)
    return split(cue[: best[1]]) + split(cue[best[1] :])


def crosses_join(a, b):
    return any(a < join - 0.05 <= b for join in joins)


def wrap(text):
    if len(text) <= MAX_LINE_CHARS:
        return text
    best = None
    for space in re.finditer(' ', text):
        first, second = text[: space.start()], text[space.start() + 1 :]
        score = abs(len(first) - len(second)) + 100 * (len(first) > MAX_LINE_CHARS) + 100 * (len(second) > MAX_LINE_CHARS)
        if best is None or score < best[0]:
            best = (score, first + '\n' + second)
    return best[1]


def stamp(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{secs:02},{ms:03}'


sentences, current = [], []
for word in words:
    current.append(word)
    if ends_sentence(current):
        sentences.append(current)
        current = []
if current:
    sentences.append(current)

cues = []
for cue in (part for sentence in sentences for part in split(sentence)):
    previous = cues[-1] if cues else None
    if (
        previous
        and len(text_of(previous)) < SHORT_CUE_CHARS
        and len(text_of(previous + cue)) <= MAX_CUE_CHARS
        and cue[-1]['end'] - previous[0]['start'] <= MAX_CUE_SECONDS
        and not crosses_join(previous[-1]['start'], cue[0]['start'] + 0.1)
    ):
        cues[-1] = previous + cue
    else:
        cues.append(cue)

blocks = []
for n, cue in enumerate(cues):
    text = text_of(cue)
    for wrong, right in fixes:
        text = text.replace(wrong, right)
    if n == 0 or ends_sentence(cues[n - 1]):
        text = text[0].upper() + text[1:]
    end = cue[-1]['end'] + HOLD_SECONDS
    if n + 1 < len(cues):
        end = min(end, cues[n + 1][0]['start'])
    blocks.append(f"{n + 1}\n{stamp(cue[0]['start'])} --> {stamp(end)}\n{wrap(text)}\n")
    print(f"{stamp(cue[0]['start'])}  {wrap(text).replace(chr(10), ' | ')}")

with open(args.out, 'w') as f:
    f.write('\n'.join(blocks))
