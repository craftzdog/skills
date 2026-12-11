"""Render the keep ranges of the given sections at 1080p H.264: a pilot, or a preview to check slides on.

usage: render_preview.py <keeps.json> <footage.mov> <preview.mp4> <section> [<section> ...]
"""
import json
import subprocess
import sys
from fractions import Fraction

FADE_SECONDS = 0.008

keeps_path, source, destination, *sections = sys.argv[1:]
with open(keeps_path) as f:
    data = json.load(f)
fps = Fraction(*data['fps'])
keeps = [keep for keep in data['keeps'] if keep['section'] in sections]

command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
filters = []
for i, keep in enumerate(keeps):
    start = float(keep['frameIn'] / fps)
    duration = float((keep['frameOut'] - keep['frameIn']) / fps)
    command += ['-ss', f'{start:.6f}', '-t', f'{duration:.6f}', '-i', source]
    filters.append(f'[{i}:v:0]setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos[v{i}]')
    filters.append(
        f'[{i}:a:0]asetpts=PTS-STARTPTS,afade=t=in:d={FADE_SECONDS},'
        f'afade=t=out:st={duration - FADE_SECONDS:.6f}:d={FADE_SECONDS}[a{i}]'
    )
filters.append(''.join(f'[v{i}][a{i}]' for i in range(len(keeps))) + f'concat=n={len(keeps)}:v=1:a=1[v][a]')
command += [
    '-filter_complex', ';'.join(filters), '-map', '[v]', '-map', '[a]',
    '-r', f'{fps.numerator}/{fps.denominator}',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'aac', '-b:a', '256k', destination,
]
print(sum(keep['frameOut'] - keep['frameIn'] for keep in keeps), 'frames')
sys.exit(subprocess.run(command).returncode)
