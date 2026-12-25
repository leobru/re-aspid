# ASPID (АСПИД) library variants: comparison

Numbers are octal for zones, codes and constants in tables. Two numberings of
devices must not be mixed: **units** (LUN) of Fortran are decimal, **channels** of
Диспак are octal and written here with a leading 0. Units 1–15 are channels
041–057, both in Monitor-80 and in OS Dubna (**run**, units 1, 11, 15); units 50 and up are
standard devices and have no channel of the same number. Evidence is marked **run** (seen in an emulator run, decks in
`runs/`), **code** (read from the DTRAN text) or **inferred**.

## 1. Summary

There are three distinct variants of the library, and one formatter in them.

| | Where | Header | Modules | Made for |
|---|---|---|---|---|
| A | volume 2048, logical zone 1470 | `10.02.84 М2 *ASPID*` | 28 | Monitor-80: output through Fortran units, 8-channel punched tape |
| B | volume 2248, logical zone 2733 | `25.10.87 М2 ASPID НА 57` | 32 | as A, but the printout goes to a file on channel 057 |
| C | system library 22 of OS Dubna, tape 9 zone 172 | 31.08.88 | 28 (25 shared with A, 3 own) | called from the system, `*CALL ASPID*D` |

- **B contains A unchanged**: all 28 modules are the same word for word; B adds 4.
- **C and A share 25 module names; 22 modules are the same word for word.** The
  whole formatter proper (directives, words, lines, pages, hyphenation, macros,
  tables) is in those 22. Only the edges differ: `GETCH` (input), `PRINT`
  (output) and one word of the code table `ITC`.
- So the variants accept the same directives and format alike; they differ in
  where the text comes from and where the result goes.

The catalogs were compared on the stored module bodies (`asplib.py cmp`), not
on listings.

## 2. Differences between A and C

| | A (and B) | C |
|---|---|---|
| Start | `*PERSO:601470`, `*MAIN ASPID`, `*EXECUTE` | `*LIBRARY:22,23`, `*CALL ASPID*D` |
| `GETCH` | reads lines with `SREADT` from unit 50 | takes card images through `ASCARD` in `ASPID*W` |
| `PRINT` | `BILIST` writes the lines to unit 51, two pages side by side | prints itself; bold through `ЖИРПЕЧ`/`ЖИРЛИС`, or a page to magnetic tape through `ASWRIT` |
| Tape / overprinted output | `PTCONS`, `PT8BNP` | called but not present |
| `ITC` entry 0116 | `7340 0000 2056 0056` | `7340 0153 0056 0056` |
| Only here | `BILIST` `PTCONS` `PT8BNP` | `ASPID*` `ASPID*W` `ASWRIT` |

Same text, no output directive (**run**): A prints the underlined words of `%ПБ`
as plain text; C prints them three times over, which gives bold.

In all variants the first letter after `.`, `!` or `?` is emphasised as well,
without any directive (`BUFCH`, **code**; seen in the `#ФЛ` and C runs). The
`ССБ` character suppresses this.

## 3. The directives `#ФЛ` and `#FL`

These two select the output driver `PTCONS`. The variable is `*ASP5*`+0, set in
`ENDPR`; `PRINT` calls `LOADGO('PTCONS')` whenever it is not zero.

| Directive | `*ASP5*` | Effect |
|---|---|---|
| none | 0 | normal printout |
| `#ФЛ` | 8 | `PTCONS` writes to unit 51 only: page number at column 80, `КОНЕЦ` at the end, `%ПБ` text underlined by overprinting |
| `#FL` | 16 (decimal) | the same, and a second copy to unit 53 |

What each variant does with them (**run**):

- A, `#ФЛ`: works, output as described.
- A, `#FL`: stops with `НЕТ КАНАЛА LUN 53` unless unit 53 is defined first
  (next paragraph). Then the job ends normally and punches the tape, on an
  emulator that supports punching; stock `dispak` stops at extracode 71.
- C, either one: stops with `ОТСУТСТВУЕТ PTCONS`. Library 22 kept the
  directives and the call, but not the driver.

### Enabling unit 53

The standard table of Monitor-80 has units 1–16, 50, 51, 52 and 54, but no 53.
A disk on channel 053 does not help: that is unit 11. The unit has to be declared
before `*EXECUTE`, as a tape punch (`runs/FL-define-TP.b6`, **run**):

    *perso:671470
    *main aspid
    *define:53,TP
    *execute

The monitor then loads its tape drivers `IOXXPTWT`/`IOXXPTWB`, which punch with
extracode 71. The standard `dispak` emulator does not implement punching to tape
(`e71: unknown op 0`). `tools/dispak-ptape.patch` adds it: the rows go to the
file named by `DISPAK_PTAPE`, and `tools/ptape.py` shows them.

Unit 53 can also be put on a disk, and this works on the standard emulator
(**run**). The second number of `*DEFINE` is a channel, and all of 041–057 belong to
units 1–15, so one of these has to be given up first:

    *refuse:11
    *define:53,53

This is unit 53 on channel 053, in place of unit 11. The guide of `runs/mkb/`
then goes to the disk as Fortran records with the runs of blanks packed: 1233 of its
1242 lines of text are there, the same as on the tape. `PTCONS` never closes the
unit, so the last 9 stay in the buffer, and a short text does not reach the disk at all (`runs/FL-define-disk.b6`, the same with unit 1 and channel 041).

### What is on the tape

(**run** on the patched emulator, `runs/FL-define-TP.pt`, decoded in
`runs/FL-define-TP.txt`)

- 120 rows with the banner **ASPID** drawn in holes, then code 014 and the text.
- The text is in **КОИ-7**, with the shifts 016 before Cyrillic and 017 before
  Latin letters. Letters of the same shape have a code for both registers, so no
  shift is punched inside a mixed run.
- All 186 rows have even parity on the eighth hole. That is added by the
  monitor's driver (`PT8PUN`), not by ASPID: `ITC` holds the bare 7-bit codes.
- **Ordinary text is punched in lower case and emphasised text in capitals.**
  This does come from `ITC`: plain А has the tape code 101 (Cyrillic а),
  emphasised А has 141 (Cyrillic А) or 101 (Latin A) (**code**).

A long text was punched as well (**run**, `runs/mkb/`): the guide to the МКБ-8601
Assembler, written for `*CALL ASPID*D:MACROS`, with the macros of `ASPID*W` put in
front. It gives 44 pages and 72,120 rows. Tape and printout of that run agree in
all 1242 lines of text, and all 5002 capitals on the tape, and no other letters,
are underlined in the printout (`tools/ptcheck.py`).

PTCONS was adapted for library 22 as well (**run**, `dubna/PTCONS.f`,
`runs/lib22-tape/`; new code, not a find). OS Dubna has no tape driver, so parity,
CR LF and filling to a word are done in the module, and the tape is written to a
file on channel 053 (which is unit 11, not 53). The tapes of A and C differ only around the full stop: C's `ITC` gives it no
shift, so fewer shifts are punched, and letters of one shape after it may come out
in the other alphabet.

This suggests what emphasis means in ASPID (**inferred**): the source text has
one case only, and emphasis marks the capital letters. Bold or underlining on the
line printer stands in for them. That would be why the letter after `.`, `!`, `?`
is emphasised by itself. `ПБ` and `КПБ` then read naturally as "(конец) прописных
букв", `СПБ` and `ССБ` as "символ прописной / строчной буквы".

So the tape was meant for a device with upper and lower case in КОИ-7. What
`FL`/`ФЛ` stands for is not known. Flexowriter remains a guess from the name;
the tape code does not support it. An unused column of `ITC` holds, for the
digits, 001 002 023 004 025 026 007 010 031 and 040 for zero, a 7-hole code
with odd parity on hole 020. As far as I know that is the Flexowriter / EIA
RS-244 code, not checked against a published table. It may be left from an
earlier device.

### The `ITC` word

Entry 0116 is the **full stop**, not the letter N (ASPID's internal code here is
ASCII + 040). In A the stop is marked as existing only in the Cyrillic register,
so `PTCONS` punches a shift before it when needed; in C it is free of register,
like the other punctuation marks. Only `PTCONS` reads these fields, so the
change matters for the tape alone and is invisible in C (**code**). 
C's 0153 fits the odd-parity column described above, while A's stop is the only
character from the space to `?` with no code there. So A's word looks like the
later edit (**inferred**). This says nothing about the age of other modules.

### `PT8BNP`

The name is that of the system routine for binary output to 8-channel tape,
which `BINWRIT*` calls for unit 53. A's 7-word version saves the registers,
reads 15 words without using them, and jumps to `PLIKS`+4, past the start of `PLIKS`.

`PLIKS` does not exist in Monitor-80 on volume 2048. Apart from this library, on
the volumes searched (2048, 2148, 2248, tape 9) the name occurs only in two
catalogs on 2148: the resident library at zone 035, inside module `PLSEL`, next
to `PRIKS` (printer) and `TTIKS` (terminal), and another at zone 040. So `PT8BNP` was written for a monitor of that kind, where `PLIKS`
was the tape routine (**inferred** from the names; its code was not found).
In Monitor-80 `PT8BNP` is not used even for `#FL`: with unit 53 defined, the load
map shows the monitor's own `IOXXPTWT` (entry `PT8PUN`) and `IOXXPTWB` instead.

## 4. What B adds

- `PROGRAM` — a main program: opens a file on channel 057 and starts ASPID, so
  `*MAIN ASPID` is not needed.
- `PRINT8` (`RETS`, `STOPS`) — replaces the system print routine and writes the
  lines as card images (COSY) to channel 057 (unit 15), hence "ASPID НА 57". Monitor-80
  warns that it should be removed from a personal library; it still works.
- `ДИМИП` and its helper `IДИMДИ` — a separate utility that prints two
  63-character columns side by side with page numbers. ASPID does not call it.

**Run**: with a scratch disk on channel 057 the printout contains no text, and
the formatted text is read back from the disk with `cosy2txt`.

## 5. Directives

Names decoded from the table in `ENDPR` with `directives.py`; `ENDPR` is the same
in all variants. Meanings come from the handlers (**code**), and where marked, from
a **run** of A. `KP` and `KK` etc. may be typed with Latin or Cyrillic letters of the
same shape. The samples are `runs/dir-*.b6`; every directive with an effect also has a
sample for C in `runs/tutorial/`, explained in `notes/tutorial.md`. A character argument
(`c`) needs a blank before it: `%СК #`.

The empty lines of C (`БС`, `П`) show only with a `dubna` that obeys the line count in
the first byte of a print record; older builds, used for `runs/C-*.out`, drop them.

| Directive | Meaning |
|---|---|
| `А`n | new paragraph with indent n |
| `ПБ` / `КПБ` | begin / end of emphasised text (capitals on tape, section 3) |
| `В` / `НВ` | right justification on / off |
| `ДСК`n | line length, limited to 30–80; C prints only the first 62 columns and drops the rest (**run**) |
| `ДСЦ`n | page length |
| `П`n | line spacing, 1–3 |
| `СК`c | control character, `%` at start |
| `СНП`c | set the hard space character, `$` at start (**run**) |
| `СПБ`c | set the character that emphasises the next letter, `&` at start (**run**) |
| `ССБ`c | set the character that cancels emphasis for the next letter, `>` at start (**run**) |
| `ТАБ`n c | put n copies of the character that follows into the line, no further than its end (**run** of C) |
| `ЛА`n | paragraph moved n columns left of the margin (**run**) |
| `СГ`n | left margin |
| `БС`n | n blank lines |
| `ВС`n | keep together: new page if fewer than n lines are left (**run**) |
| `Ц` | centre the line |
| `РП` / `НП` | hyphenation on / off |
| `НОВСЦ` | new page |
| `НСЦ`n | set the page number |
| `ОНСЦ` / `ВНСЦ` | page numbering off / on |
| `НСП`n / `КСП`n | first / last page to print |
| `ЭКЗ`n | number of copies |
| `К` / `КК` | text as is, begin / end (**run**). Inside `К` the space and the hard space swap roles, so write `КК$`; `КК` and a blank works but reports `НЕКОР. КОМ.` |
| `МАКРО` | define a macro, ended by `КОНМАК` |
| `ФЛ` / `FL` | output through `PTCONS`, see section 3 |
| `KP` | end of text (Latin letters in the table) |
| `ПВТ` / `НПВТ`, `ТД`, `НО` | no effect: they set `*ASP6*`+6, +9, +13, which no module reads |

## 6. Recovered source

All modules now have a source: 38 files, 23 in Fortran, 10 in Madlen, 5 in БЕМШ.
Each one was compiled and gives **the same object module as the original, word
for word**, with commands, constants, designations and names (**run**,
`tools/objcmp.py`, 38 of 38). Names of labels and variables, and all comments,
are ours.

| Language | Modules |
|---|---|
| Fortran, `fortran/` | 19 of A (the same in B), `ДИМИП` of B; `GETCH`, `PRINT`, `ASWRIT` of C |
| Madlen, `madlen/` | `SETCH` `IWA` `ITC` `READ` `PT8BNP`; `PROGRAM` `IДИMДИ` of B; `ITC` `ASPID*` `ASPID*W` of C |
| БЕМШ, `bemsh/` | `BCD` `IDIC` `CHTYPE` `FORIN`; `PRINT8` of B |

How the assembly language was told (`tools/origlang.py`, `notes/assembly.md`):
БЕМШ puts every `ПВ` in the right half of a word and fills the left half with an
empty `МОДА`. That gives `BCD`, `IDIC` and `PRINT8`. `CHTYPE` and `FORIN` contain
no `ПВ` and are less certain; there the tail of the code stands among the constants, and parts of
commons are named one by one (`ВЭКВ`), as in the other БЕМШ modules.

What the assembly source shows:

- `IDIC` is an older `GETCH`: the module calls itself `GETCH`, reads cards with
  `READ` and recodes them with its own table. Nothing calls it. `READ`, and the
  value 24 that `ASPID` puts into `*ASP1*`+4, serve only this module.
- `ASPID*W` of C contains a deck of macros, read before the text when the call is
  `*CALL ASPID*D:MACRO` (**run**, `runs/C-MACRO.dub`): `Г` and `ГГ` around a chapter
  heading, `НА`, `ПЕРН`, `ПЕР`, `ПАР`, `ПОД`, `Б`, `М`. The deck also changes the control
  character to `#`. Both start modules of C match only with `*ASSEM`,
  the one-pass Madlen of 1972, not with `*MADLEN`.
- `PRINT8` of B writes the left 63 columns of a sheet at once and keeps the
  right ones, so the two pages of `BILIST` come out one after the other. A card
  `..` starts a page, `..NN` stands for NN empty lines, `*READ OLD` ends the file.
  `IДИMДИ` reads the same marks back for `ДИМИП`.

What the Fortran source shows:

- A was compiled with `*OPTIM`. `PRINT` of C matches only without it, so it was
  probably compiled separately from the common modules (**inferred**).
- `BILIST` keeps up to 66 lines of the first page, prints each beside a line of
  the second (`1X,10A6,1A2,3X,10A6,1A2`), and `NPAGE` ends the page.
- `PTCONS` starts the punched tape with a dot-matrix banner: five words that,
  read as 30 rows of 8 holes, spell **ASPID**. Each page after that starts with
  code 014.
- `ДИМИП` buffers two columns of 65 lines and starts a new sheet on a card
  `*READ OLD`. It calls its second parameter, a routine, with the
  card on every call; what that routine did is not known.

## 7. Not settled

- The code of `PLIKS`, and for which monitor `PT8BNP` was written.
- What device read the tape, and what `FL` stands for.
- What `ПВТ`, `НПВТ`, `ТД`, `НО` were meant to do; they are unfinished or obsolete.
- Which of A and C is closer to the original. The dates in the headers are dates
  of the libraries, not of the modules.
