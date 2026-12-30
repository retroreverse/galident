"""Stage the GALIDENT.DLL build: ref/ from the release archive, obj/ from SRC/ plus the generated files.

The compiler options are those of the Worldgroup 2.00 SDK's MAKDLL.CFG, with the DOS platform defines added.
"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, OBJ, REF = HERE / 'SRC', HERE / 'obj', HERE / 'ref'
ARCHIVE = Path.home().joinpath('Claude/ibw/bbs/software/MAJORBBS-WORLDGROUP/2 Modules/Internet & Networking/'
               'Ident Server/Ident Server unknown (1996-01-22) DOS.zip')
DLL, MSGFILE = 'GALIDENT.DLL', 'GALIDENT.MSG'
SHA = 'da483cba9dc27233316ed2a129e8d26673bdf28503440e0d768cf12ef7f0dbde'
FLAGS = ['-2 -P-c -d -mh! -h -Tt -DTSC_C -DPHARLAP -K -c -Ob -Oe -Os -k- -Ol -Op',
         '-weas -wpin -wamb -wamp -wdef -wnod -w-pro -wstv -wuse -wcln -wsig -wucp -g255',
         '-DPACSOFT -DGCDOS -DGCDOSP',
         r'-IC:\;I:\;S:\;B:\INCLUDE;P:\INC']
LINK = [r'P:\BC4\LIB\C0PHDLL +', 'IDENTD', 'GALIDENT', 'GALIDENT /m',
        r'P:\BC4\LIB\PHAPI M:\GALTCPIP M:\GALALIAS M:\GALHPAC L:\GALIMP L:\GSBLIMP /Twd /s /n', 'NODEF']
RUN = ['@echo off', r'set PATH=B:\BIN', 'BCC @BUILD.CFG IDENTD.C > BCC.LOG', 'if errorlevel 1 goto end',
       'TLINK @BUILD.LNK > TLINK.LOG', 'if errorlevel 1 goto end', 'echo ok > DONE', ':end']


def member(name):
    """One file of the release archive, which is only ever read."""
    return subprocess.run(['unzip', '-p', str(ARCHIVE), name], check=True, capture_output=True).stdout


def crlf(path, lines):
    path.write_bytes(('\r\n'.join(lines) + '\r\n').encode('ascii'))


def message_numbers(msg):
    """Names and numbers of the messages in a .MSG file.

    A message is NAME {text}, with ~ escaping the next character of the text.  They count up from 0; LEVELn
    markers use a number but need no name, and the LANGUAGE line uses none.
    """
    names = [m[1] for m in re.finditer(r'(\w+)\s*\{(?:~.|[^}~])*\}', msg, re.S) if m[1] != 'LANGUAGE']
    return [(name, n) for n, name in enumerate(names) if not re.fullmatch(r'LEVEL\d+', name)]


def check_source():
    """No assembler, and no data written as raw bytes."""
    for path in sorted(SRC.iterdir()):
        text = path.read_text('ascii')
        assert not re.search(r'\b(asm|_asm|__asm|__emit__)\b', text), f'{path.name}: assembler'
        assert not re.search(r'\\x[0-9a-fA-F]{2}', text), f'{path.name}: raw byte in a string'
        assert not re.search(r'(\b0x[0-9a-fA-F]+[uUlL]*\s*,\s*){2}0x', text), f'{path.name}: raw byte table'


def main():
    check_source()
    REF.mkdir()
    OBJ.mkdir()
    for name in (DLL, MSGFILE):
        (REF / name).write_bytes(member(name))
    for path in SRC.iterdir():
        crlf(OBJ / path.name, path.read_text('ascii').splitlines())
    numbers = message_numbers((REF / MSGFILE).read_text('latin1'))
    crlf(OBJ / 'GALIDENT.H', [f'#define {name:<8} {n}' for name, n in numbers])
    crlf(OBJ / 'NODEF.DEF', ['LIBRARY', 'PROTMODE'])
    crlf(OBJ / 'BUILD.CFG', FLAGS)
    crlf(OBJ / 'BUILD.LNK', LINK)
    crlf(OBJ / 'RUN.BAT', RUN)
    for name in ('TURBOC.CFG', 'TLINK.CFG'):
        crlf(OBJ / name, [''])
