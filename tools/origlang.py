#!/usr/bin/env python3
"""origlang.py [A|B|C]...: where VJM (13,VJM etc.) stands in the words of each
library module, to tell the original language: only in right halves, with an
empty `,UTC,` before it where needed -> БЕМШ; left halves followed by an empty
`,UTC,` -> Madlen/Fortran.  Also counts jumps relative to a base register
(УПОТР of БЕМШ makes them; BASE of Madlen does not) and shows `tail` when the
last words of code that need no relocation stand among the constants (БЕМШ;
Madlen leaves them among the commands)."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, HERE + '/tools']
import asplib, objcmp
print('lib module    VJM: left right  fill+VJM VJM+fill  other fillers L/R  based UZA/U1A/UJ  tail')
for k in sys.argv[1:] or 'ABC':
    lib = asplib.lib(*getattr(objcmp, k))
    for m in lib.modules:
        p = objcmp.split(lib.body(m))
        cmd = p['cmd']
        # a return `13,UJ,` in the constants
        tail = any(0o67000000 in (w >> 24, w & 0o77777777) for w in p['const'][:60])
        l = r = fv = vf = fl = fr = b = 0
        for w in cmd:
            h = (w >> 24, w & 0o77777777)
            v = [x >> 15 & 0o37 == 0o31 for x in h]
            f = [x == 0o2200000 for x in h]
            l += v[0]; r += v[1]
            fv += f[0] and v[1]; vf += v[0] and f[1]
            fl += f[0] and not v[1]; fr += f[1] and not v[0]
            for x in h:
                if x >> 15 & 0o37 in (0o26, 0o27, 0o30) and x >> 20 and 0 < x & 0o77777 < 0o40000: b += 1
        print('%s   %-9s %8d %5d %8d %8d %10d/%d %10d  %s' % (k, m[0], l, r, fv, vf, fl, fr, b, 'tail' if tail else ''))
