"""Clean build of GALIDENT.DLL (Galacticomm Ident Server, 1996-01-22, Worldgroup DOS), then the comparison.

    python3 build.py        # exit 0 only if the DLL is byte-identical

Deletes obj/, ref/ and GALIDENT.DLL, stages everything again (prepare.py), then runs BCC and TLINK in headless DOSBox
Staging.  TLINK's output is the DLL; nothing is changed after the link and nothing is taken from the original DLL.
"""
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dos
import prepare

HERE, OBJ = prepare.HERE, prepare.OBJ
INPUTS = {
    ('b', 'BIN/BCC.EXE'): 'd9ac724e30c19492ed71ee8edb99cbfc9ecfed934b8d13df0da4fbc89fc163a7',
    ('b', 'BIN/TLINK.EXE'): '9e6a56c81c8fd8b25dca93802f9cdb170c415b7379ba022beb666b47259eeddb',
    ('p', 'BC4/LIB/C0PHDLL.OBJ'): 'dcfbc031cab0ca55e1e23fb7725d46e6f80b897b213ed2c2578924d64b7d21b2',
    ('p', 'BC4/LIB/PHAPI.LIB'): '9a3858381611d55bbdcafa8e3fdb797a759badfca3e0e367dc41cfa618c0ff1c',
    ('l', 'GALIMP.LIB'): 'ca6ef38bf659f1ded02dc8be45d378a2cd426003a7dc60408b9d408dc16c0375',
    ('l', 'GSBLIMP.LIB'): 'dfaffac657aa31836d763fa40a0204298d56767037f955be2a6267eb1e705fe8',
    ('m', 'GALTCPIP.LIB'): '907cf0d371ff4422161dab8f4c20a6766b20bc75cdc38624666b364017487195',
    ('m', 'GALALIAS.LIB'): '87611d5c9dbe6da55644957c4c535e6c7a73ea12512d163b17db40d0df3dbe98',
    ('m', 'GALHPAC.LIB'): 'bc10a41e8b86f0d51dca8647fd6b312d64bd3493e637188a262d003f3f22bdac',
}


def main():
    out = HERE / prepare.DLL
    out.unlink(missing_ok=True)
    for folder in (OBJ, prepare.REF):
        shutil.rmtree(folder, ignore_errors=True)
    for (drive, name), digest in INPUTS.items():
        assert sha256((dos.MOUNTS[drive] / name).read_bytes()).hexdigest() == digest, f'{name} is not the expected file'
    prepare.main()
    code = dos.run(OBJ, 'RUN.BAT')
    for name in ('BCC.LOG', 'TLINK.LOG'):
        if (OBJ / name).exists():
            print((OBJ / name).read_text('cp437').strip())
    if code or not (OBJ / 'DONE').exists():
        print(f'build failed (dosbox exit {code}); see {OBJ}')
        return 1
    shutil.copyfile(OBJ / prepare.DLL, out)
    return subprocess.run([sys.executable, '-B', str(HERE / 'compare.py')]).returncode


if __name__ == '__main__':
    sys.exit(main())
