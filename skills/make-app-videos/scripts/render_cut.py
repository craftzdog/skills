"""Render the keep ranges of the footage into one ProRes 422 movie, with short audio fades at each join.

usage: render_cut.py <keeps.json> <footage.mov> <cut.mov>
"""
import json
import subprocess
import sys
from fractions import Fraction

FADE_SECONDS = 0.008

keeps_path, source, destination = sys.argv[1:4]
with open(keeps_path) as f:
    data = json.load(f)
fps = Fraction(*data['fps'])
keeps = data['keeps']

command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-stats', '-y']
filters = []
for i, keep in enumerate(keeps):
    start = float(keep['frameIn'] / fps)
    duration = float((keep['frameOut'] - keep['frameIn']) / fps)
    command += ['-ss', f'{start:.6f}', '-t', f'{duration:.6f}', '-i', source]
    filters.append(f'[{i}:v:0]setpts=PTS-STARTPTS[v{i}]')
    filters.append(
        f'[{i}:a:0]asetpts=PTS-STARTPTS,afade=t=in:d={FADE_SECONDS},'
        f'afade=t=out:st={duration - FADE_SECONDS:.6f}:d={FADE_SECONDS}[a{i}]'
    )
filters.append(''.join(f'[v{i}][a{i}]' for i in range(len(keeps))) + f'concat=n={len(keeps)}:v=1:a=1[v][a]')
command += [
    '-filter_complex', ';'.join(filters), '-map', '[v]', '-map', '[a]',
    '-r', f'{fps.numerator}/{fps.denominator}',
    '-c:v', 'prores_videotoolbox', '-profile:v', 'standard',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'pcm_s24le', destination,
]
sys.exit(subprocess.run(command).returncode)
