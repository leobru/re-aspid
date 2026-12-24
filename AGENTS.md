# re-aspid: ASPID (АСПИД) text formatter for BESM-6 Monitor Dubna

Goal: find every copy of ASPID kept as an ОБСП library (PERSO libraries of
МС Дубна, plus the system library 22 of OS Dubna), compare the variants and
describe the differences.

## Files here

- `scan.py PREFIX IMAGE...` — find TEXT-coded words starting with PREFIX in
  SIMH images (8256-byte zones: 64-byte header + 1024 words × 8 bytes, LE).
- `asplib.py` — catalog/compare ОБСП libraries on images (wraps
  `os-dubna/BUILD/libcat.py`):
  `ls IMAGE ZONE [SKIP]`, `x IMAGE ZONE NAME [SKIP]`,
  `cmp IMG1 Z1 SKIP1 IMG2 Z2 SKIP2 [NAME...]`.
  ZONE is the *physical* zone in the file when SKIP=0; for tapes of OS Dubna
  use the logical zone with SKIP=4. Catalog zone field counts from 01040.
- `lib22-tape9.txt`, `lib22-disk9.txt` — catalogs of library 22.
- `dtr/run.sh TAG VOL ZONE NAME...` — DTRAN each module of a PERSO library
  under `dispak` (Монитор-80 of volume 2048, `*libra:2`, text written to
  scratch volume 80 via `*edit *r:1 *w:67`, decoded by
  `monitor80-re/tools/cosy2txt`) into `dtr/TAG/NAME.asm`.
- `dtr/p2048/*.asm` — DTRAN of all 28 modules of the 2048 library;
  `dtr/p2248/*.asm` — the 4 extra modules of the 2248 library.
- Library 22 DTRAN texts already exist in
  `os-dubna/besml22/dtran/*.asm` (made from tape 9).

Important: under dispak the logical zone for `*PERSO:60ZZZZ` / `plcatalog`
is physical zone − 4 (as on Dubna tapes). Physical 1474 → `*perso:601470`.

- `tools/objcmp.py [-v] [NAME...]` — the main check: compiles every source and
  compares object modules word for word with the originals (38 of 38 SAME).
- `madlen/*.mad`, `madlen/lib22/*.mad`, `bemsh/*.be` — sources of the 15 assembly
  modules, written by `tools/madlen_gen.py` from the object words and the
  annotations in `tools/madlen_notes.py`: **edit the notes, not the sources**.
  `tools/madlen_dis.py LIB NAME` is a raw disassembly, `tools/origlang.py` tells
  БЕМШ from Madlen. Rules of both assemblers: `notes/assembly.md`.
- `tools/ptape.py FILE` — decode a punched tape; `tools/dispak-ptape.patch` —
  tape punching (Э71) for dispak, output file in `DISPAK_PTAPE`.
- `tools/aspid2tape.py SOURCE OUTDIR` — run an ASPID text through variant A to a
  tape and decode it; adds the macros of ASPID*W for `*CALL ASPID*D:MACROS` texts.
  Needs the patched dispak (`DISPAK=path`). `tools/ptcheck.py NAME` compares the
  tape with the printout. `runs/mkb/` — the Assembler guide done this way.
- `dubna/PTCONS.f`, `dubna/PTE70.mad` — PTCONS (`ФЛ`, `FL`) for library 22, adapted
  from `fortran/PTCONS.f`; not a historical module. The tape goes to the file of
  `*DISC:1/LOCAL` + `*FILE:LENTA,53,W` (channel 053 = Fortran unit 11, not unit 53). `tools/lib22tape.py SOURCE OUTDIR` runs a text
  under `dubna` and decodes the tape; samples in `runs/lib22-tape/`.
- `fortran/*.f`, `fortran/lib22/*.f` — recovered Fortran of all 23 Fortran
  modules (19 of A, ДИMИП of B, 3 of C); each compiles to the original DTRAN
  listing. `tools/roundtrip_all.sh` checks all, `tools/roundtrip.sh NAME` one.
  Compiler settings, FTN rules and limits: `notes/fortran-roundtrip.md`.

Environment of the scripts: `OS_DUBNA` (checkout of os-dubna), `BESM6_PATH`
(directories with volume images), `DISPAK`, `COSY2TXT`, `BESM6_DECODE`.
**No local paths in committed files.**

## Where ASPID is (only these; HYPHEN/BILIST scans found nothing else)

| Variant | Image (physical catalog zone) | Logical | Header |
|---|---|---|---|
| A: PERSO 1984 | volume 2048, 1474 | 1470 | `LIBRARY ОТ 10.02.84 М2 *ASPID*` |
| B: PERSO 1987 | volume 2248, 2737 | 2733 | `LIBRARY ОТ 25.10.87 М2 ASPID НА 57` |
| C: system library 22 of OS Dubna | tape 9 (`os-dubna/BUILD/tapes/9`) zone 172 | 172, SKIP 4 | lib 22 (31.08.88), modules DTRAN-dated |

`os-dubna/BUILD/data/disk9.bin` holds library 22 rebuilt from DTRAN: same code/const/data sizes, only designation
tables differ — a reconstruction of C, not a separate variant.

## Findings

A (28 modules): SETCH(PROOF,SLASH,REWCHR) ITC IWA(IRA,LADR) GETCH
BILIST(NPAGE) PRINT ENDPR BEGPR PRIM LSPACE ERROR BUFCH WORD HYPHEN LINE PAGE
TAB MACRO PRENT INIT ASPID PTCONS PT8BNP IDIC BCD(IBCD) READ CHTYPE
FORIN(OCTDEC,FORBEG,FORNUM).

B = A word for word (all 28 identical) + 4 modules:
- `PROGRAM` (entry PRINT80): new main program — `WBEGIN(57 0000)`, sets
  RETS/STOPS, jumps to ASPID.
- `PRINT8` (RETS, STOPS): replaces system PRINT8; turns printer lines into
  card images written with `WRCARD`/`WRIEND` (COSY file on channel 057 = Fortran unit 15) —
  hence "ASPID НА 57"; common `*ПPABAЯ*` 792 words. Монитор-80 warns
  "исключите из личной библиотеки PRINT8".
- `IДИMДИ` (IДИMДO): small helper (reads/packs words), used only by ДИMИП.
- `ДИMИП` (common `*ДИMИП*` 1436): standalone utility, Fortran-style I/O
  to unit 51, format `(1X,10A6,A3,1X,10A6,A3)` — two 63-char columns side
  by side, page numbers `('1',…I3,61X,I3//)`. Not called by ASPID modules.

C vs A: of 25 common names, 22 identical (SETCH IWA ENDPR BEGPR PRIM LSPACE
ERROR BUFCH WORD HYPHEN LINE PAGE TAB MACRO PRENT INIT ASPID IDIC BCD READ
CHTYPE FORIN; ERROR/BCD DTRAN diffs come only from `.dtr` hints).
- `ITC`: 1 word of the 256-entry code table differs, entry 0116 ('.', internal code = ASCII+040):
  C `7340 0153 0056 0056`, A `7340 0000 2056 0056`.
- `GETCH`: C reads input through `ASCARD` (in ASPID*W, card images after
  `*CALL ASPID*D`) and `IGETS` (library 23); A reads lines with `SREADT`
  (2048 permanent library) + `IRA`/`LADR`.
- `PRINT`: C uses IGETS/IPUTS (lib 23), bold printing through user-supplied
  `ЖИРПЕЧ`/`ЖИРЛИС` (see `dubna/aspsaved.dub`), and `LOADGO('ASWRIT')`
  with a 1452-word buffer (page to magnetic tape via MT9/MT9A); A uses
  ITC/IRA/IWA/LADR, `NPAGE`, `BILIST`. Both call `LOADGO('PTCONS')` with
  modes 1–4 when flag `*ASP5*` is set, but PTCONS exists only in A/B
  (all images and texts of OS Dubna searched: only this reference to it).
- Only in C: `ASPID*` (entry *ASPID, LOADCALL stub), `ASPID*W` (ASPID*D,
  ASCARD; KILNUMPG, LOADANGO 'ASPID', READ*, PRINT8), `ASWRIT`.
- Only in A/B: `BILIST`(NPAGE) — listing on Fortran unit 51, two pages
  side by side, `(1X,10A6,1A2,3X,10A6,1A2)`, right one alone `(66X,10A6,1A2)`; `PTCONS` — Fortran-compiled output driver to unit 51
  (BCDWRIT*/BINWRIT*, IWB1), formats `(2X,20A6/'+',2X,20A6)` (overprint =
  bold), `(1H1,80X,I4)`, `(80X,6HКОНЕЦ)`, message "ДЛИННАЯ СТРОКА PTAPE".
  Selected by directive `#ФЛ` (`*ASP5*`=8, unit 51 only) or `#FL` (=16, also
  unit 53 = 8-channel tape punch);
  `PT8BNP` — wrapper: SAVE*HID, reads 15 words, jumps to PLIKS+4, returns via
  ASAVE*; not referenced by ASPID modules.
- Invocation: C `*LIBRARY:22,23` + `*CALL ASPID*D` + text; A/B
  `*PERSO:60zzzz` (B starts via its own `PROGRAM`).

Texts in PTCONS/ДИMИП constants are КОИ-7/КОИ-8 (DTRAN shows them as LOG/OCT).

## State / next steps

Final report: `REPORT.md`. Tools added: `directives.py` (directive table of
ENDPR), `disw.py` (disassemble words of a zone). `runs/` has decks and outputs:
A without and with `#ФЛ`/`#FL`, B on channel 057, C under `dubna`.

DTRAN notes: negative offsets such as `7,XTA,-24` are decimal, `20B` octal;
in PTCONS the real M7 is 0272, one less than the `7,VTM` shows. `UZA` in
logical mode jumps when A = 0, i.e. on equality after AEX.

Fortran units (decimal) are not Диспак channels (octal): units 1-15 = channels
041-057 in Monitor-80 and Dubna. `*DEFINE:unit,channel`; `*REFUSE:11` +
`*DEFINE:53,53` puts unit 53 on a disk at channel 053.

`#FL`: needs `*DEFINE:53,TP` before `*EXECUTE` (and the dispak patch). The tape is
КОИ-7 (even parity added by the monitor's driver); ordinary text lower case, emphasised text capitals.

Open: code of PLIKS (named only in the catalog at 2148 physical zone 035,
module PLSEL); meaning of `FL`; the published Flexowriter/EIA table to compare
with the unused ITC bits 25-36.
ПВТ НПВТ ТД НО set *ASP6*+6/+9/+13, which nothing reads.
