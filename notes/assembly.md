# Assembly modules of ASPID: Madlen and БЕМШ

    python3 tools/objcmp.py              # all sources against the originals
    python3 tools/objcmp.py -v bemsh/BCD # differences and listing of one
    python3 tools/madlen_gen.py [NAME]   # write sources from tools/madlen_notes.py

The code is taken from the object words, so a match checks the generator, the
declarations and the choice of assembler. It does not check names and comments.

## Which assembler

| Sign in the object | БЕМШ | Madlen |
|---|---|---|
| `VJM` | right half only, empty `,UTC,` before it when needed | also left half, empty `,UTC,` after it |
| jumps relative to the base register | yes, `УПОТР` covers them | no, `BASE` covers short addresses only |
| last code words without relocation | among the constants | among the commands |
| common named with asterisks | added by the translator | written by the author |

The first sign was pointed out by the user, the others were found by assembling.
CHTYPE, FORIN have no VJM and rest on the third sign (plus the second for CHTYPE).
`*ASSEM` is excluded too: in ASPID*W, matched with it, the last code word (045, no
relocation) stays among the commands.
IWA and ITC contain neither: they match as Madlen; IWA's common `A/I0` has no
asterisks, and the return of ITC stays among the commands.

## БЕМШ (`*BEMSH` of Monitor-80, run under dispak by objcmp.py)

- Line: label, operation, operand, comment, separated by blanks. A comment needs
  an operand before it (`счмр 0 text`). Line starting with `*` is a comment.
- Registers in parentheses, decimal; octal numbers `'17'`; shifts `64-8`.
- `NAME старт 1`; `входн L` — entry, L is a label of the program;
  `NAME extrd NAME` — external; `ASP2 опам 429` — common `*ASP2*`;
  `SYM вэкв ASP2+4` — name for an external address (`экв` is refused).
- `употр B(8)` acts from its place on: in BCD it stands after the two first jumps.
- `конд в'17'` octal, `е'0.1'` real, `а(X)` address, `п'..'` GOST, `д'..'` KOI-7
  (up to six characters, one word, at its right end with zeros before them: `д'-'` is
  `в'55'`; the same in Dubna and Monitor-80; pointed out by the user). `пам n` reserves words.
- `пв` is moved to the right half by the translator; do not write the filler.

## Madlen

- `8,BASE,B` generates `8,VTM,B`; short addresses then become relative.
- `*ASSEM` (1.10.72, one pass) wants a name declared before use and numbers the
  designations in that order; `*MADLEN` sorts externals first. ASPID* and
  ASPID*W match only with `*ASSEM`, with one `SUBP` placed next to its use.
- `Z00` takes half a word: two of them make an address word for *64.
