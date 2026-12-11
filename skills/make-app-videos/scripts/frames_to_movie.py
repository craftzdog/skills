"""Turn the frames of record_page.mjs into a constant-rate H.264 movie for a slide.

usage: frames_to_movie.py <frames-dir> <out.mp4> [--fps 30000/1001]
"""
import argparse
import json
import pathlib
import subprocess
import sys

LAST_FRAME_SECONDS = 0.033

parser = argparse.ArgumentParser()
parser.add_argument('frames_dir', type=pathlib.Path)
parser.add_argument('out')
parser.add_argument('--fps', default='30000/1001')
args = parser.parse_args()

times = json.loads((args.frames_dir / 'times.json').read_text())
ends = times[1:] + [times[-1] + LAST_FRAME_SECONDS]
lines = []
for index, (start, end) in enumerate(zip(times, ends)):
    lines += [f"file 'f{index:05d}.jpg'", f'duration {end - start:.5f}']
lines.append(f"file 'f{len(times) - 1:05d}.jpg'")
frame_list = args.frames_dir / 'list.txt'
frame_list.write_text('\n'.join(lines) + '\n')

longest_gap = max(end - start for start, end in zip(times, ends))
print(f'{len(times)} frames, longest gap {longest_gap * 1000:.0f} ms')
sys.exit(subprocess.run([
    'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
    '-f', 'concat', '-safe', '0', '-i', str(frame_list),
    '-vf', f'fps={args.fps},format=yuv420p',
    '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-movflags', '+faststart', args.out,
]).returncode)
