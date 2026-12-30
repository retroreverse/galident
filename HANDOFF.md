# Galacticomm Ident Server, 1996-01-22 (Worldgroup DOS) / galident-dos: HANDOFF (2026-12-23)

**Status: byte-identical.** `GALIDENT.DLL` is TLINK's own output, 7,829 bytes, `cmp -s` exit 0. No post-link step.
SHA-256, built and released: `da483cba9dc27233316ed2a129e8d26673bdf28503440e0d768cf12ef7f0dbde`.

    python3 build.py        # deletes obj/, ref/ and the DLL, rebuilds everything, compares; exit 0 = identical
    python3 compare.py      # whole file against a fresh extraction, then segment by segment

Archive (only read): `2 Modules/Internet & Networking/Ident Server/Ident Server unknown (1996-01-22) DOS.zip`.
The DLL is the one of ICO 2.00 patch 1 (`ico200p1.zip`).

## Where the source comes from

**This is not a from-scratch decompilation.** `SRC/IDENTD.C` and `SRC/IDENTD.H` descend from Galacticomm's own
IDENTD.C (C. Dunn, 12/29/95), whose later version is in the Worldgroup 3.00 source. `research/dos-ico` had already
taken it back to this release and matched the DLL. Here its marker comments and non-DOS branches were removed, the
proxy search was given braces, and the project was made to stand alone.

Places where this release differs from the later source: the entry point is `init__identd`; the time-out uses
`ticker`; `skptwht` is a local function; `getsockname` gets the socket index directly; the message is `IDNUSER`; the
proxy branch is an `else`; the order of the locals in `idnsts`. These were inferred from the DLL. The match proves
code and data, not that Galacticomm wrote them this way.

## Files

- `SRC/`: the module, in C. No inline assembler, no raw byte tables (`prepare.py` checks both).
- `prepare.py` (staging), `dos.py` (DOSBox runner), `ne.py` (NE reader). `obj/` holds the last build and the link map.
- `obj/GALIDENT.H`, the message numbers, is written by `prepare.py` from the release's `GALIDENT.MSG`.
- `GALIDENT.DLL`, `ref/` and `obj/` contain vendor files, and `SRC/` is vendor-derived: do not publish.

## Toolchain

Run in headless DOSBox Staging, kits mounted read-only from `research/dos-ico` (the build needs this workspace).
`build.py` checks the SHA-256 of the tools, start-up object and libraries; the headers are not pinned.

| | |
|---|---|
| Compiler | Borland C++ 4.52 `BCC.EXE` |
| Linker | TLINK 7.00, `/m /Twd /s /n`; `.DEF` file `LIBRARY`, `PROTMODE` |
| Start-up | Phar Lap 286 SDK 3.12 `BC4/LIB/C0PHDLL.OBJ` |
| Libraries, in order | `PHAPI`; `GALTCPIP`, `GALALIAS`, `GALHPAC` (ICO 2.00); `GALIMP`, `GSBLIMP` (Worldgroup 2.00) |
| Headers | ICO 2.00, then Worldgroup 2.00 SDK, Borland, Phar Lap |

Flags: `-2 -P-c -d -mh! -h -Tt -DTSC_C -DPHARLAP -K -c -Ob -Oe -Os -k- -Ol -Op -DPACSOFT -DGCDOS -DGCDOSP`, plus
warning switches. `-v` was tried too and gives the same DLL.

- The three ICO import libraries were made earlier, by Borland's IMPLIB from the export tables of the ICO 2.00 DLLs.
- Some ICO 2.00 headers (`tcpip.h`, `alias.h`, `galhpac.h`, `gcomm.h`) are themselves partly reconstructed.

## Found in the original, and kept

- The proxy search ends at `(nterms*maxpxp)-1`, so the last proxy port is never looked at.
- If the search finds no match, the client gets no reply; the connection is just closed.

Not done: the DLL was not run on a BBS. Nothing outside this directory was changed, apart from scratch files. Nothing
committed.
