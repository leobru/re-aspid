#!/usr/bin/env python3
"""ptape.py FILE: show a punched tape written by the patched dispak
(tools/dispak-ptape.patch, DISPAK_PTAPE=FILE): one byte per row. The banner
is drawn as holes, the rest decoded as КОИ-7 with even parity on hole 8 and
the shifts 016 (Cyrillic) / 017 (Latin)."""
import sys
d = open(sys.argv[1], 'rb').read()
n = d.index(0x0c) if 0x0c in d else 0
for row in range(7, -1, -1):
    print(''.join('#' if b >> row & 1 else ' ' for b in d[:n]).rstrip())
bad = sum(bin(b).count('1') & 1 for b in d[n:])
RUS = dict(zip(range(0x40, 0x80), 'юабцдефгхийклмнопярстужвьызшэщчъЮАБЦДЕФГХИЙКЛМНОПЯРСТУЖВЬЫЗШЭЩЧЪ'))
out, rus, other = '', False, {}
for b in d[n:]:
    c = b & 127
    if c in (14, 15):
        rus = c == 14
    elif c == 12:
        out += '\n---- page ----\n'
    elif c == 10:
        out += '\n'
    elif c >= 32:
        out += RUS[c] if rus and c in RUS else chr(c)
    elif c not in (0, 13):      # NUL (time for the carriage), CR
        other[c] = other.get(c, 0) + 1
print('%d rows of banner, %d rows of text, %d with odd parity' % (n, len(d) - n, bad))
if other:
    print('codes not decoded:', {'%03o' % k: v for k, v in other.items()})
print(out)
