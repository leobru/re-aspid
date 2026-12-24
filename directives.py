#!/usr/bin/env python3
"""List the ASPID directives: directives.py ENDPR.asm
Pairs the name table (DATA of ENDPR, 38 words, 6 chars) with the computed-GOTO
jump table at *0016B and prints name -> handler label.
Internal character code of ASPID: ASCII+0240 for letters shared with Latin
(0341 = A), 0200 + low 5 bits of KOI-8 for the Cyrillic-only letters
(0202 = Б), ASCII+040 for the rest (0100 = space)."""
import re, sys

def dec(b):
    if b >= 0o300:
        return chr(b - 0o240)
    if 0o200 <= b < 0o240:
        return bytes([b + 0o140]).decode('koi8-r')
    if 0o100 <= b < 0o200:
        return chr(b - 0o40)
    return '<%o>' % b

t = open(sys.argv[1]).read().split('\n')
i = next(k for k, l in enumerate(t) if l.startswith(' /0356B:'))
names = []
while not t[i].startswith(' 38,SET'):
    m = re.search(r',(OCT|LOG),([0-7 ]*)', t[i])
    d = m.group(2).replace(' ', '')
    w = int(d.ljust(16, '0') if m.group(1) == 'OCT' else d or '0', 8)
    names.append(''.join(dec(w >> s & 255) for s in range(40, -1, -8)))
    i += 1
i = next(k for k, l in enumerate(t) if l.startswith(' *0016B:'))
jumps = re.findall(r',UJ,\*(\d+)B', '\n'.join(t[i + 1:]))[1:len(names) + 1]
for k, (n, j) in enumerate(zip(names, jumps), 1):
    print('%2d %-8s *%sB' % (k, n, j))
