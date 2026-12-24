#!/usr/bin/env python3
"""List and compare ОБСП libraries on disk (Диспак volumes) and tape images.

    asplib.py ls  IMAGE ZONE [SKIP]          catalog with sizes of the parts
    asplib.py x   IMAGE ZONE NAME [SKIP]     module body in octal
    asplib.py cmp IMG1 ZONE1 SKIP1 IMG2 ZONE2 SKIP2 [NAME...]

ZONE is octal; SKIP is the number of zones before zone 0 of the image
(4 for tapes of OS Dubna, 0 for Диспак volumes).
OS_DUBNA in the environment is a checkout of os-dubna (libcat.py is used).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.environ.get('OS_DUBNA', 'os-dubna'), 'BUILD'))
import libcat  # noqa: E402

PARTS = ('cmd', 'const', 'data', 'scat', 'head', 'desig', 'long', 'debug')


def lib(path, zone, skip):
    saved = libcat.Library.__init__

    def init(self, p, z):
        saved(self, p, z)

    l = libcat.Library.__new__(libcat.Library)
    l.data = open(path, 'rb').read()
    l.skip = skip * libcat.ZONE
    l.base = zone
    l.modules = []
    w = l.words(zone, 8 * 1024)
    l.head = w[0]
    i = 2
    while w[i] and w[i] != libcat.W48:
        name, loc = libcat.text(w[i]), w[i + 1]
        if loc >> 15:
            l.modules.append([name, ((loc >> 30) & 0o3777) - 0o1040,
                              (loc >> 41) & 0o37, (loc >> 15) & 0o77777, []])
        else:
            l.modules[-1][4].append((name, loc & 0o77777))
        i += 2
    return l


def sizes(l, m):
    b = l.body(m)
    return libcat.size(b[:3])


def ls(l, names=None):
    print('word 0 %016o, %d modules' % (l.head, len(l.modules)))
    for m in l.modules:
        if names and m[0] not in names:
            continue
        s = sizes(l, m)
        print('%-8s zone %04o rec %02o len %05o  %s  %s' % (
            m[0], l.base + m[1], m[2], m[3],
            ' '.join('%s=%o' % (p, v) for p, v in zip(PARTS, s) if v),
            ' '.join('%s:%o' % e for e in m[4])))


def main(a):
    if a[0] == 'ls':
        ls(lib(a[1], int(a[2], 8), int(a[3]) if len(a) > 3 else 0))
    elif a[0] == 'x':
        l = lib(a[1], int(a[2], 8), int(a[4]) if len(a) > 4 else 0)
        for i, w in enumerate(l.body(l.get(a[3]))):
            print('%05o %016o %s' % (i, w, libcat.text(w)))
    elif a[0] == 'cmp':
        A = lib(a[1], int(a[2], 8), int(a[3]))
        B = lib(a[4], int(a[5], 8), int(a[6]))
        names = a[7:] or [m[0] for m in A.modules]
        for n in names:
            m, k = A.get(n), B.get(n)
            if not m or not k:
                print('%-8s %s' % (n, 'only in B' if k else 'only in A' if m else 'none'))
                continue
            x, y = A.body(m), B.body(k)
            if x == y:
                print('%-8s same (%o words)' % (n, len(x)))
            else:
                d = sum(1 for i in range(min(len(x), len(y))) if x[i] != y[i])
                print('%-8s DIFF len %o/%o, %d words differ; parts %s / %s' % (
                    n, len(x), len(y), d,
                    libcat.size(x[:3]), libcat.size(y[:3])))
        for k in B.modules:
            if not A.get(k[0]) and not a[7:]:
                print('%-8s only in B' % k[0])


if __name__ == '__main__':
    main(sys.argv[1:])
