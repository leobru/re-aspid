# Recovered Fortran of ASPID

Method (from `re-siprod`): write Fortran, compile it under `dubna`, run DTRAN on
the object, normalise the listing, compare with the original listing.
A module counts as recovered only when the two listings are identical.

    tools/roundtrip_all.sh            # all 23 modules
    tools/roundtrip.sh LINE           # one; ORIG=1 side by side, MAX=n diff lines

| Where | Modules |
|---|---|
| `fortran/` (A, same in B) | ASPID BEGPR BILIST(NPAGE) BUFCH ENDPR ERROR GETCH HYPHEN INIT LINE LSPACE MACRO PAGE PRENT PRIM PRINT PTCONS TAB WORD |
| `fortran/ДИMИП.f` | only in B |
| `fortran/lib22/` (C) | GETCH PRINT ASWRIT |

All 23 match, and their object modules are also the same word for word
(`tools/objcmp.py`). The other 15 modules are in assembly: `notes/assembly.md`.

What a match does not prove: names of variables, commons' unused members (`K1`,
`K2`...), statement numbers and comments are ours. Where several texts give the
same code, one was picked.

## Compiler

Fortran-GDR `*FTN` after `*OPTIM`, with `*CALL SETFTN:ONE,LONG`. Exception:
PRINT of library 22 matches only without `*OPTIM` (GETCH and ASWRIT there match
either way). Its reference listing comes from another DTRAN, which prints three
text literals as LOG/OCT, so C is compared with `CONST=1` (constants as words).

## Rules learnt

- `COMMON /ASP1/` makes block `*ASP1*`; `ENTRY` has no parameter list.
- `ASN,64-7` + UZA/U1A: arithmetic IF with two equal labels, `IF(K) 1,2,1`.
  `NTR,22B; U1A; ASN; UZA`: three different labels. `AEX`: `.EQ.`/`.NE.`.
- Text cells must be INTEGER, or a normalising `A+X` appears.
- Constants are pooled in reverse order of first use; a FORMAT goes in at the
  place of its text, even if unused. This fixes the order of statements.
- Locals: typed scalars, then the others by first use, arrays last. Every module
  of the formatter starts with two integers (`LAST`, `KEEP`): a shared deck.
- Any label forces word alignment (`:` in DTRAN) and makes registers reload.
  After `IST=1`, `K=IST` keeps the value but the next `=1` reloads it (BILIST).
- `X.SHIFT.40` shifts right by 40, `X.SHIFT.-40` left; `SHIFT(X,N)` is a call.
- `CALL X` followed by GO TO, RETURN or the end of a loop becomes a tail jump.
- Multiplying by a subscript dimension uses a real constant (`OCT,4213` = 11.0),
  an explicit `22*N` an integer one: this told `KB(1430)` from `KB(22,65)`.
- `(A(I),I=1,20)` in WRITE passes the ends of the range (`IOCONT*`); a list with
  a variable second subscript becomes a loop over `IOAC*`.
- With F/SSTART the real M7 is the shown one minus (parameters - 1).
