#!/usr/bin/env python3
"""objcmp.py [-v] [NAME...]: compile the recovered sources under dubna into a
personal library and compare the object modules with the originals, word for
word (all parts of the standard array: commands, constants, data, scatter
list, header, designations, long names, debug).

Sources: fortran/*.f, fortran/lib22/*.f, madlen/*.mad, madlen/lib22/*.mad.
Originals: volume 2048 zone 1474 (A), volume 2248 zone 2737 (B),
tape 9 zone 172 (C, library 22).
Environment: BESM6_PATH - directories with the images of volumes, OS_DUBNA -
checkout of os-dubna.
bemsh/*.be (БЕМШ) go through *BEMSH of Monitor-80 under dispak, on a private
copy of the volumes' directory: only a temporary file is written."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import asplib
try:
    PATH, OS_DUBNA = os.environ['BESM6_PATH'], os.environ['OS_DUBNA']
except KeyError as e:
    sys.exit('objcmp.py: %s is not set' % e)


def volume(n):
    for d in PATH.split(':'):
        if os.path.exists(os.path.join(d, n)):
            return os.path.join(d, n)
    sys.exit('objcmp.py: no volume %s in BESM6_PATH' % n)


A = (volume('2048'), 0o1474, 0)
B = (volume('2248'), 0o2737, 0)
C = (os.path.join(OS_DUBNA, 'BUILD/tapes/9'), 0o172, 4)
PARTS = asplib.PARTS


def build(cards, src):
    with tempfile.TemporaryDirectory() as t:
        open(t + '/222', 'w').close()
        open(t + '/job', 'w').write(
            '*name obj\n*disc:1/local\n*tape:222/src,66,w\n*libra:23\n'
            '*call setftn:one,long\n' + cards + '\n' + src +
            '*to perso:66000,77\n*end file\n')
        env = dict(os.environ, BESM6_PATH=t + ':' + PATH)
        out = subprocess.run(['dubna', 'job'], cwd=t, env=env, capture_output=True,
                             timeout=60).stdout.decode(errors='replace')
        try:
            l = asplib.lib(t + '/222', 0, 4)
            return {m[0]: (l.body(m), sorted(m[4])) for m in l.modules}, out
        except Exception:
            return {}, out


def bemsh(src):
    with tempfile.TemporaryDirectory() as t:
        open(t + '/81', 'wb').write(bytes(1032000))
        open(t + '/job.b6', 'w').write(
            'ШИФР 419999 зс5^\nлен 41(2048)^\ndis 67(81-wr)^\nЕЕВ1А3\n*name obj\n'
            '*bemsh\nввд$$$\n' + src + 'квч$$$\nтрн$$$\n0-0\nкнц$$$\n'
            '*to perso:670000\n*end file\n``````\nЕКОНЕЦ\n')
        env = dict(os.environ, BESM6_PATH=t + ':' + PATH)
        out = subprocess.run(['dispak', 'job.b6'], cwd=t, env=env, capture_output=True,
                             timeout=60).stdout.decode(errors='replace')
        l = asplib.lib(t + '/81', 0, 4)
        return {m[0]: (l.body(m), sorted(m[4])) for m in l.modules}, out


def split(b):
    r, i = {'struct': b[:3]}, 3
    for p, n in zip(PARTS, asplib.libcat.size(b[:3])):
        r[p] = b[i:i + n]
        i += n
    return r


def main(args):
    v = '-v' in args
    want = [a for a in args if a != '-v']
    libs = {'A': asplib.lib(*A), 'B': asplib.lib(*B), 'C': asplib.lib(*C)}
    bad = tot = 0
    for d in ('fortran', 'fortran/lib22', 'madlen', 'madlen/lib22', 'bemsh'):
        p = os.path.join(HERE, d)
        for f in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            if not f.endswith(('.f', '.mad', '.be')):
                continue
            lines = open(os.path.join(p, f)).read().splitlines(True)
            stem = f.rsplit('.', 1)[0]
            if want and stem not in want and d + '/' + stem not in want:
                continue
            if f.endswith('.f'):
                src = ''.join(x for x in lines if x[0] != 'C')
                cards = '*ftn' if d + stem == 'fortran/lib22PRINT' else '*optim\n*ftn'
                if d == 'fortran/lib22' and stem != 'PRINT':
                    cards = '*ftn'
            else:
                src = ''.join(lines)
                cards = '*assem' if 'C     Assembled by *ASSEM' in src else '*madlen'
            new, out = bemsh(src) if f.endswith('.be') else build(cards, src)
            tot += 1
            if not new:
                print('FAIL  %s/%s: nothing compiled' % (d, stem))
                print(out[-3000:] if v else '')
                bad += 1
                continue
            for name, (body, ent) in new.items():
                o = None
                for k in ('C',) if 'lib22' in d else ('A', 'B'):
                    o = libs[k].get('IDIC' if stem == 'IDIC' else name)
                    if o:
                        break
                if not o:
                    print('FAIL  %s: not in the library' % name); bad += 1; continue
                ob, oe = libs[k].body(o), sorted(o[4])
                if ob == body and oe == ent:
                    print('SAME  %-8s %s  %d words' % (name, k, len(ob)))
                    continue
                x, y = split(ob), split(body)
                diff = [q for q in x if x[q] != y[q]]
                if oe != ent:
                    diff.append('entries')
                print('DIFF  %-8s %s  parts: %s' % (name, k, ' '.join(diff)))
                bad += 1
                if v:
                    for q in diff:
                        if q == 'entries':
                            print(oe, ent); continue
                        for i in range(max(len(x[q]), len(y[q]))):
                            g = lambda z: '%016o %-8s' % (z[i], asplib.libcat.text(z[i])) if i < len(z) else '-' * 25
                            if g(x[q]) != g(y[q]):
                                print('   %-6s %04o  %s  %s' % (q, i, g(x[q]), g(y[q])))
    print('%d sources, %d not the same' % (tot, bad))
    return bad != 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
