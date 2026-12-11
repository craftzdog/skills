"""Move slide cues and subtitle times from one cut of the footage to another.

usage: retime.py <old-keeps.json> <new-keeps.json> [--slides slides.tsx] [--srt a.srt b.srt ...]
                 [--at 12.5 80.3 ...]

Each time is taken back to its place in the footage through the old keep ranges, then forward to
its place in the new cut. A time whose footage is no longer kept moves to the next kept frame.

--slides rewrites, in place, the seconds after startSeconds, endSeconds, at and struckAt, and
         every number inside a `cues={{ ... }}` object.
--srt    rewrites the cue times of each file in place.
--at     prints where the given seconds of the old cut are in the new one, e.g. for chapters.
"""
import argparse
import json
import re

SECONDS_KEYS = 'startSeconds|endSeconds|at|struckAt'
NUMBER = r'\d+(?:\.\d+)?'
JOIN_SLACK_FRAMES = 0.5

parser = argparse.ArgumentParser()
parser.add_argument('old_keeps')
parser.add_argument('new_keeps')
parser.add_argument('--slides')
parser.add_argument('--srt', nargs='*', default=[])
parser.add_argument('--at', nargs='*', type=float, default=[])
args = parser.parse_args()

with open(args.old_keeps) as f:
    old = json.load(f)
with open(args.new_keeps) as f:
    new = json.load(f)
fps = old['fps'][0] / old['fps'][1]
new_length = sum(keep['frameOut'] - keep['frameIn'] for keep in new['keeps'])


def retime(seconds):
    frame = seconds * fps
    source = old['keeps'][-1]['frameOut']
    for keep in old['keeps']:
        if keep['at'] <= frame < keep['at'] + keep['frameOut'] - keep['frameIn'] + JOIN_SLACK_FRAMES:
            source = keep['frameIn'] + frame - keep['at']
            break
    for keep in new['keeps']:
        if source < keep['frameOut']:
            return (keep['at'] + max(source, keep['frameIn']) - keep['frameIn']) / fps
    return new_length / fps


def tenths(seconds):
    rounded = round(retime(seconds), 1)
    return str(int(rounded)) if rounded == int(rounded) else str(rounded)


def srt_seconds(stamp):
    hours, minutes, rest = stamp.split(':')
    seconds, milliseconds = rest.split(',')
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(milliseconds) / 1000


def srt_stamp(seconds):
    total = round(seconds * 1000)
    return f'{total // 3600000:02d}:{total // 60000 % 60:02d}:{total // 1000 % 60:02d},{total % 1000:03d}'


if args.slides:
    with open(args.slides, encoding='utf-8') as f:
        source_text = f.read()
    count = 0

    def replace_number(match):
        global count
        count += 1
        return match.group(1) + tenths(float(match.group(2)))

    def replace_cues(match):
        return match.group(1) + re.sub(rf'(:\s*)({NUMBER})', replace_number, match.group(2)) + match.group(3)

    text = re.sub(r'(cues=\{\{)(.*?)(\}\})', replace_cues, source_text, flags=re.S)
    text = re.sub(rf'(\b(?:{SECONDS_KEYS})\b\s*(?::\s*|=\{{))({NUMBER})', replace_number, text)
    with open(args.slides, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{args.slides}: {count} times moved')

for path in args.srt:
    with open(path, encoding='utf-8') as f:
        blocks = f.read().strip().split('\n\n')
    cues = []
    for block in blocks:
        lines = block.split('\n')
        start, end = lines[1].split(' --> ')
        lines[1] = f'{srt_stamp(retime(srt_seconds(start)))} --> {srt_stamp(retime(srt_seconds(end)))}'
        cues.append('\n'.join(lines))
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(cues) + '\n\n')
    print(f'{path}: {len(cues)} cues moved')

for seconds in args.at:
    moved = retime(seconds)
    print(f'{seconds:8.2f} -> {moved:8.2f}  ({int(moved // 60)}:{int(moved % 60):02d})')
