#!/usr/bin/env python3
"""constwords.py: filter a normalised DTRAN listing, replacing text-dependent
constant forms (,LOG, ,OCT, ,ISO,) by the 48-bit words in octal, so that two
DTRAN versions which print the same word differently can be compared.
Use: CONST=1 tools/roundtrip.sh NAME ..."""
import re, sys
for l in sys.stdin:
    l = l.rstrip('\n')
    m = re.match(r'(.*?),(LOG|OCT|ISO),(.*)$', l)
    if not m or l.startswith('/'):
        print(l); continue
    pre, k, v = m.groups()
    if k == 'ISO':
        n, t = re.match(r'(\d+)H(.*)$', v).groups()
        n = int(n); t = t.ljust(n)[:n]
        if n % 6 or not t.isascii():
            print(l); continue
        ws = ['%016o' % int.from_bytes(t[i:i+6].encode(), 'big') for i in range(0, n, 6)]
    else:
        d = v.replace(' ', '')
        ws = [d.ljust(16, '0') if k == 'OCT' else d.rjust(16, '0')]
    for i, w in enumerate(ws):
        print((pre if i == 0 else '') + ',WORD,' + w)
