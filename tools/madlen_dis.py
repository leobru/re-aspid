#!/usr/bin/env python3
"""madlen_dis.py LIB NAME [r=ADDR...]: draft Madlen text of an object module.

LIB is A, B or C (see objcmp.py).  Unlike DTRAN it decodes every command word,
marks each address with the label or external it refers to, and, given base
registers (8=0), turns `8,XTA,35B` into a reference to a label.  `*` marks words of
the constant part: Madlen also puts trailing code without relocation there.  The output is a working draft, not a source."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import objcmp, asplib
from madlen_dis_ops import S, L  # noqa: E402


def main(a):
    l = asplib.lib(*getattr(objcmp, a[0]))
    m = l.get(a[1])
    p = objcmp.split(l.body(m))
    base = {int(x.split('=')[0]): int(x.split('=')[1], 8) for x in a[2:]}
    des = p['desig']
    for i, w in enumerate(des):
        print('C  desig %02o %016o %s' % (i, w, asplib.libcat.text(w)))
    for i, w in enumerate(p['head'] + p['long']):
        print('C  names %02o %s' % (i, asplib.libcat.text(w)))
    for e, x in sorted(m[4], key=lambda e: e[1]):
        print('C  entry %s %05o' % (e, x))
    code = p['cmd'] + p['const']
    ref = set()
    rows = []
    for i, w in enumerate(code):
        t = []
        for h in (w >> 24, w & 0o77777777):
            r = h >> 20
            if h >> 19 & 1:
                op, ad, long = L[h >> 15 & 15], h & 0o77777, 1
            else:
                op, ad, long = S[h >> 12 & 63], h & 0o7777, 0
                if h >> 18 & 1:
                    ad -= 0o10000
            if long and ad >= 0o74000:
                s = 'EXT%o' % (ad - 0o74000)
            elif long and ad >= 0o40000 and ad < 0o50000:
                s = 'L%o' % (ad - 0o40000); ref.add(ad - 0o40000)
            elif r in base and op not in ('VTM', 'UTM', 'MTJ', 'VLM', 'VZM', 'V1M') and ad >= 0:
                s = 'L%o(%d)' % (ad + base[r], r); ref.add(ad + base[r])
            else:
                if long and ad > 0o70000:
                    ad -= 0o100000
                s = '' if ad == 0 else str(ad) if abs(ad) < 8 else ('-%oB' % -ad if ad < 0 else '%oB' % ad)
            t.append('%s,%s,%s' % (r or '', op, s))
        rows.append((i, w, t))
    n = len(p['cmd'])
    for i, w, t in rows:
        lab = 'L%o:' % i if i in ref else ''
        b = bytes(w >> s & 255 for s in range(40, -1, -8))
        asc = ''.join(chr(c) if 32 <= c < 127 else '.' for c in b)
        if i < n:
            print('%04o %-6s %-18s %-18s . %016o %s' % (i, lab, t[0], t[1], w, asc))
        else:
            print('%04o*%-6s %-18s %-18s . %016o %s' % (i, lab, t[0], t[1], w, asc))


main(sys.argv[1:])
