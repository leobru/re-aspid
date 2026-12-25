# re-aspid

Reverse engineering of ASPID (АСПИД), a text formatter for the BESM-6 computer:
its surviving library variants compared, and the source texts recovered from the
object code.

| Variant | Where it survives | Date | Modules |
|---|---|---|---|
| A | personal library on volume 2048, Monitor-80 | 1984 | 28 |
| B | personal library on volume 2248, "АСПИД на 57" | 1987 | 32: all of A and 4 more |
| C | system library 22 of OS Dubna | 1988 | 28: 25 names shared with A |

The formatter proper is the same code in all three; they differ in input, output
and one word of a code table. Details are in [REPORT.md](REPORT.md).

## Contents

| Path | What |
|---|---|
| `REPORT.md` | the findings: variants, directives, punched tape |
| `fortran/` | recovered Fortran of 23 modules |
| `madlen/`, `bemsh/` | recovered assembly sources, Madlen and БЕМШ; generated, see below |
| `dubna/` | `PTCONS` adapted for library 22, which refers to it but lacks it (new code) |
| `dtr/` | DTRAN disassembly of the modules |
| `runs/` | decks and their printouts, punched tapes and decoded tapes |
| `notes/` | rules of the FTN, Madlen and БЕМШ translators found on the way |
| `tools/`, `*.py` | comparison, disassembly, tape and catalog tools; each has a usage comment |
| `AGENTS.md` | working notes: exact locations, conventions, open questions |

In `runs/`, `.b6` decks are for `dispak`, `.dub` decks are for `dubna`.

## Running ASPID

How to write texts for it: [notes/tutorial.md](notes/tutorial.md).

Library 22 runs under the [dubna](https://github.com/besm6/dubna) simulator as is:

```
*name aspid
*library:22,23
*call aspid*d
ОДНАЖДЫ, В СТУДЕНУЮ ЗИМНЮЮ ПОРУ.
%ПБ Я ИЗ ЛЕСУ ВЫШЕЛ. БЫЛ СИЛЬНЫЙ МОРОЗ
%KP
*end file
```

To get an 8-channel punched tape as well as the printout:

```
python3 tools/lib22tape.py TEXT.txt OUTDIR     # library 22, under dubna
python3 tools/aspid2tape.py TEXT.txt OUTDIR    # variant A, under dispak
python3 tools/ptcheck.py OUTDIR/TEXT           # compare the tape with the printout
```

The second needs `dispak` built with `tools/dispak-ptape.patch` (give its path in
`DISPAK`) and an image of volume 2048.

## Checking the sources

```
python3 tools/objcmp.py
```

compiles the recovered sources and compares the object modules with the originals
word for word; all 38 are the same. It needs `dubna`, `dispak`,
the images of volumes 2048 and 2248 in one of the directories of `BESM6_PATH`, and a
checkout of os-dubna named by `OS_DUBNA`.

The files in `madlen/` and `bemsh/` are written by `tools/madlen_gen.py`: edit the
annotations in `tools/madlen_notes.py`, not the sources. The code and data come from
the object modules, while names and comments are modern.

## License

[MIT](LICENSE) for the tools, notes and new code. ASPID itself is a historical
program by other authors; its recovered sources and listings are kept here for
study and preservation.
