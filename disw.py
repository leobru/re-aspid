#!/usr/bin/env python3
"""disw.py IMAGE ZONE FROM TO [BASE]: disassemble words of a zone (all octal).
BASE is added to the printed addresses. Environment:
OS_DUBNA - checkout of os-dubna, BESM6_DECODE - instruction decoder taking --word OCTAL."""
import os, struct, subprocess, sys
sys.path.insert(0, os.path.join(os.environ.get('OS_DUBNA', 'os-dubna'), 'BUILD'))
import libcat
D = os.environ['BESM6_DECODE']
img, z, a, b = sys.argv[1], *(int(x, 8) for x in sys.argv[2:5])
base = int(sys.argv[5], 8) if len(sys.argv) > 5 else 0
d = open(img, 'rb').read()
o = z * 8256 + 64
w = [x & (2**48 - 1) for x in struct.unpack('<1024Q', d[o:o + 8192])]
for k in range(a, b):
    r = subprocess.run([D if os.access(D, os.X_OK) else 'python3', *([] if os.access(D, os.X_OK) else [D]),
                        '--word', '%016o' % w[k]], capture_output=True, text=True)
    print('%05o %016o %-8s %s' % (k + base, w[k], libcat.text(w[k]).strip(),
                                  ' | '.join(' '.join(l.split()) for l in r.stdout.strip().split('\n'))))
