"""Headless DOSBox Staging runner.  The kits are mounted read-only; C: is the work directory."""
import os
import shutil
import subprocess
from pathlib import Path

DEDOS = Path(__file__).resolve().parents[3]
ICO = DEDOS / 'research/dos-ico'
MOUNTS = {
    'b': ICO / 'toolchain/BC45',        # Borland C++ 4.52
    'p': ICO / 'toolchain/PHAR312',     # Phar Lap 286|DOS-Extender SDK 3.12
    'l': ICO / 'toolchain/WG20DLIB',    # Worldgroup 2.00 SDK import libraries
    's': ICO / 'work/wg200/src',        # Worldgroup 2.00 SDK headers
    'i': ICO / 'ico200/inc',            # ICO 2.00 headers
    'm': ICO / 'build/implib',          # import libraries of the ICO 2.00 DLLs, made by Borland's IMPLIB
}
CONF = '[sdl]\noutput=surface\n[dosbox]\nmemsize=32\n[cpu]\ncore=normal\ncpu_cycles=max\n[mixer]\nnosound=true\n'


def run(work, batch, timeout=300):
    home = work / 'home'
    home.mkdir()
    (home / 'dosbox.conf').write_text(CONF)
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', TZ='UTC')
    env.pop('DISPLAY', None)
    env.pop('WAYLAND_DISPLAY', None)
    for kind in ('CONFIG', 'STATE', 'CACHE', 'DATA'):
        env[f'XDG_{kind}_HOME'] = str(home / kind.lower())
        (home / kind.lower()).mkdir()
    args = ['timeout', str(timeout), 'dosbox-staging', '-conf', str(home / 'dosbox.conf'), '-noprimaryconf']
    for drive, path in MOUNTS.items():
        args += ['-c', f'mount {drive} "{path}" -ro']
    args += ['-c', f'mount c "{work}"', '-c', 'c:', '-c', f'call {batch}', '-c', 'exit']
    with (work / 'DOSBOX.LOG').open('w') as log:
        code = subprocess.run(args, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
    shutil.rmtree(home)
    return code
