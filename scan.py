#!/usr/bin/env python3
"""Find TEXT-coded words starting with a given prefix in SIMH disk/tape images."""
import struct
import sys
import os

ZONE = 8256
W48 = (1 << 48) - 1
TEXT = " .БЦДФГИ()*ЙЛЯЖ/0123456789Ь,П-+ЫЗABCDEFGHIJKLMNOPQRSTUVWXYZШЭЩЧЮ"


def text(w):
    return ''.join(TEXT[(w >> (42 - 6 * k)) & 0o77] for k in range(8))


def enc(s):
    v = 0
    for k, c in enumerate(s):
        v |= TEXT.index(c) << (42 - 6 * k)
    return v


def scan(path, prefix):
    d = open(path, 'rb').read()
    p = enc(prefix)
    sh = 48 - 6 * len(prefix)
    hits = []
    n = len(d) // 8
    for i in range(n):
        w = struct.unpack_from('<Q', d, i * 8)[0] & W48
        if w >> sh == p >> sh:
            hits.append((i * 8, w))
    return hits


if __name__ == '__main__':
    prefix = sys.argv[1]
    for path in sys.argv[2:]:
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            continue
        hits = scan(path, prefix)
        if hits:
            print('==', path, len(hits))
            for off, w in hits[:60]:
                print('  zone %04o word %04o (off %d) %016o %s' % (
                    off // ZONE, (off % ZONE - 64) // 8, off, w, text(w)))
