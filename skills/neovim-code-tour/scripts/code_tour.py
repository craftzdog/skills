#!/usr/bin/env python3
"""Load a code tour into the quickfix list of a running Neovim.

usage: code_tour.py --cwd <project root> --title <title> --stops <stops.json>

stops.json is a list of {"file": <path relative to the project root>, "line": <number>,
"text": <one line that says what to look at>}, in the order to read them.
"""

import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

REMOTE_TIMEOUT_SECONDS = 5


def remote_expr(socket, expression):
    """Evaluate a Vimscript expression in the Neovim behind a socket and return its output."""
    result = subprocess.run(
        ['nvim', '--server', socket, '--remote-expr', expression],
        capture_output=True,
        text=True,
        timeout=REMOTE_TIMEOUT_SECONDS,
        check=True,
    )
    return result.stdout.strip()


def vim_string(text):
    """Quote text as a Vimscript single-quoted string."""
    return "'" + text.replace("'", "''") + "'"


def list_sockets():
    """The sockets of the Neovim instances that may be running, stale ones included."""
    roots = [tempfile.gettempdir(), os.environ.get('XDG_RUNTIME_DIR', '')]
    patterns = ['nvim.*/*/nvim.*.0', 'nvim.*.0']
    return sorted(
        {
            path
            for root in roots
            if root
            for pattern in patterns
            for path in glob.glob(os.path.join(root, pattern))
        }
    )


def working_directories():
    """Map each live Neovim's socket to its working directory."""
    directories = {}
    for socket in list_sockets():
        try:
            directories[socket] = os.path.realpath(remote_expr(socket, 'getcwd()'))
        except (subprocess.SubprocessError, OSError):
            continue
    return directories


def read_stops(path, project_root):
    """Read the stops and check that each one points at a line that exists."""
    with open(path, encoding='utf-8') as stops_file:
        stops = json.load(stops_file)
    if not stops:
        sys.exit('The tour has no stops.')
    for number, stop in enumerate(stops, start=1):
        file_path = os.path.join(project_root, stop['file'])
        if not os.path.isfile(file_path):
            sys.exit(f"Stop {number}: {stop['file']} is not a file under {project_root}")
        with open(file_path, encoding='utf-8', errors='replace') as source:
            line_count = sum(1 for _ in source)
        if not 1 <= stop['line'] <= max(line_count, 1):
            sys.exit(f"Stop {number}: {stop['file']} has {line_count} lines, not {stop['line']}")
    return stops


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--cwd', required=True, help='the project root the Neovim was started in')
    parser.add_argument('--title', required=True, help='the title of the quickfix list')
    parser.add_argument('--stops', required=True, help='a JSON file with the stops')
    args = parser.parse_args()

    project_root = os.path.realpath(args.cwd)
    stops = read_stops(args.stops, project_root)

    directories = working_directories()
    sockets = [socket for socket, directory in directories.items() if directory == project_root]
    if len(sockets) != 1:
        found = '\n'.join(f'  {directory}' for directory in sorted(set(directories.values())))
        problem = 'No Neovim' if not sockets else 'More than one Neovim'
        sys.exit(f'{problem} has {project_root} as its working directory. Running in:\n{found}')
    socket = sockets[0]

    items = [
        {
            'filename': os.path.join(project_root, stop['file']),
            'lnum': stop['line'],
            'text': f"{number}. {stop['text']}",
        }
        for number, stop in enumerate(stops, start=1)
    ]
    quickfix = json.dumps({'title': args.title, 'items': items}, ensure_ascii=False)
    remote_expr(socket, f"setqflist([], ' ', json_decode({vim_string(quickfix)}))")
    for command in [
        'copen',
        # Enter must open the entry even when the user's config maps <C-m>, which is the same key.
        'nnoremap <buffer> <CR> <CR>',
        'cfirst',
        'copen',
    ]:
        remote_expr(socket, f'execute({vim_string(command)})')

    size = remote_expr(socket, 'getqflist({"size": 0}).size')
    print(f'Loaded {size} stops into the Neovim at {project_root}')


if __name__ == '__main__':
    main()
