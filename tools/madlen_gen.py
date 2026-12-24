#!/usr/bin/env python3
"""madlen_gen.py [NAME...]: write commented assembly sources from the original
object modules and the annotations in madlen_notes.py: Madlen (madlen/*.mad)
or, for modules marked be=1, БЕМШ (bemsh/*.be).

Every instruction comes from the module itself; the notes give only names of
labels, forms of constants and comments.  tools/objcmp.py then checks that the
sources assemble to the same object modules."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, HERE + '/tools']
import asplib, objcmp
from madlen_dis_ops import S, L
import madlen_notes as N


def log(w):
    d = '%016o' % w
    g = [d[i:i + 4] for i in range(0, 16, 4)]
    while len(g) > 1 and g[0] == '0000':
        g.pop(0)
    g[0] = g[0].lstrip('0') or '0'
    return ' '.join(g)


def num(v):
    return '' if v == 0 else str(v) if abs(v) < 8 else ('-%oB' % -v if v < 0 else '%oB' % v)


def gen(key):
    n = N.M[key]
    lib = asplib.lib(*getattr(objcmp, n['lib']))
    mod = lib.get(n.get('cat', key))
    p = objcmp.split(lib.body(mod))
    code = p['cmd'] + p['const']
    lab = dict(n.get('labels', {}))
    base = n.get('base', {})            # word -> (register, address, name)
    data = n.get('data', {})            # word -> form
    com = n.get('com', {})
    ext = n.get('ext', {})
    des = p['desig']

    def raw(i):
        """Constant among the commands: undo the coding of long numbers."""
        r = []
        for h in (code[i] >> 24, code[i] & 0o77777777):
            if i < len(p['cmd']):
                if h >> 19 & 1 and h & 0o77777 >= 0o74000:
                    h = h & ~0o77777 | des[(h & 0o77777) - 0o74001] & 0o77777
                elif not h >> 19 & 1 and h & 0o7777 >= 0o4000 and h & 0o1777777 != 0:
                    v = des[(h & 0o7777) - 0o4001]
                    if v >> 15 == 0o400:
                        h = h & ~0o7777 | v & 0o7777
            r.append(h)
        return r[0] << 24 | r[1]

    out = ['C' + '=' * 71] + ['C     ' + x if x else 'C' for x in n['head'].strip('\n').split('\n')]
    if n.get('assem'):
        out.append('C     Assembled by *ASSEM (the one-pass Madlen of 1.10.72).')
    out += ['C' + '=' * 71, ' %s:,NAME,' % n.get('name', key)]
    out += [' ' + x for x in n.get('decl', [])]
    ent = {a: e for e, a in mod[4]}
    cur = {}
    name = lambda a: lab[a] if a in lab else sys.exit('%s: no label for %o' % (key, a))

    def near(a):
        """label or label+n for a data address"""
        if a in lab:
            return lab[a]
        b = max(x for x in lab if x <= a)
        return '%s+%s' % (lab[b], num(a - b))

    def operand(h, i):
        r = h >> 20
        const = i >= len(p['cmd'])
        if h >> 19 & 1:
            op, ad = L[h >> 15 & 15], h & 0o77777
            if const:
                if r in cur and op not in ('VTM', 'UTM', 'MTJ', 'VLM', 'VZM', 'V1M'):
                    return r, op, near(ad + cur[r][0]) + '-' + cur[r][1]
                return r, op, num(ad - 0o100000 if ad > 0o70000 else ad)
            if ad >= 0o74000:
                return r, op, ext[ad - 0o74000]
            if ad >= 0o40000:
                return r, op, near(ad - 0o40000)
            if r in cur and op not in ('VTM', 'UTM', 'MTJ', 'VLM', 'VZM', 'V1M') and ad + cur[r][0] in lab:
                return r, op, near(ad + cur[r][0]) + '-' + cur[r][1]
            return r, op, num(ad - 0o100000 if ad > 0o70000 else ad)
        op, ad = S[h >> 12 & 63], h & 0o7777
        if h >> 18 & 1:
            ad -= 0o10000
        if op in ('ATI', 'STI', 'ITA', 'ITS', 'MTJ', 'J+M') and not r or op in ('MTJ', 'J+M'):
            return r, op, str(ad) if ad else ''
        if op in ('ASN', 'E+N', 'E-N'):
            return r, op, '64' + ('%+d' % (ad - 64) if ad != 64 else '')
        if op in ('NTR', 'RTE', 'YTA') or op[0] == '*':
            return r, op, num(ad)
        if not const and ad >= 0o4000:
            e = ext[ad - 0o4000]
            return (0, op, e[1:]) if e[0] == '@' else (r, op, e)
        if r in cur and ad >= 0:
            return 0 if cur[r][2] else r, op, near(ad + cur[r][0]) + ('' if cur[r][2] else '-' + cur[r][1])
        return r, op, num(ad)

    i = 0
    align = False
    while i < len(code):
        for x in n.get('blocks', {}).get(i, '').strip('\n').split('\n') if i in n.get('blocks', {}) else []:
            out.append('C     ' + x if x else 'C')
        if i in ent:
            out.append(' %s:,ENTRY,' % ent[i])
        l = lab.get(i, '')
        l = l + ':' if l else ''
        if i in data:
            f = data[i]
            k, c = (f[0], f[1:]) if isinstance(f, tuple) else (f, ())
            c = c[0] if c else ''
            if k[0] == 'T':
                m = int(k[1:])
                t = ''.join(bytes(raw(j) >> s & 255 for s in range(40, -1, -8)).decode('latin1') for j in range(i, i + m))
                t = t.translate(N.CYR)
                for j in range(0, m, 8):
                    x = t[6 * j:6 * j + 48]
                    out.append(' %s,ISO,%dH%s' % (l if j == 0 else '', len(x), x))
                i += m; continue
            if k[0] == 'B':
                m = int(k[1:]); assert not any(code[i:i + m])
                t = ',BSS,%d' % m
                out.append(' %s%-22s. %s' % (l, t, c) if c else ' ' + l + t); i += m; continue
            if k == 'I':
                v = raw(i) & (1 << 41) - 1
                t = ',INT,%d' % (v - (1 << 41) if v >> 40 else v)
            elif k == 'O':
                t = ',OCT,' + ' '.join(('%016o' % raw(i))[j:j + 4] for j in range(0, 16, 4))
            elif k == 'Z':
                t = ',Z00,' + c; c = f[2] if len(f) > 2 else ''
            elif k == 'P':              # one word, written as given lines
                out += [' %s%s' % (l if y == 0 else '', x) for y, x in enumerate(c)]
                i += 1; continue
            elif k == 'ZZ':
                out.append(' %s,Z00,%s' % (l, c)); t, l = ',Z00,' + c, ''; c = ''
            elif k == 'X':
                t = ',TEXT,8H' + asplib.libcat.text(raw(i)).ljust(8)
            else:
                t = ',LOG,' + log(raw(i))
            out.append((' %s%s' % (l, t)).ljust(30) + ('. ' + c if c else ''))
            i += 1
            continue
        w = code[i]
        if align and not l and i not in ent:
            l = ':'
        align = False
        for j, h in enumerate((w >> 24, w & 0o77777777)):
            if h == 0o2200000 and (i, j) not in n.get('keep', ()) and (j == 1 or not (w & 0o3700000) == 0o3100000):
                if j == 1:
                    f = w >> 24
                    align = not (f >> 19 & 1 and f >> 15 & 15 in (8, 9)) and not (not f >> 19 & 1 and (f >> 12 & 63) >= 0o50)
                    continue
            out += [' ' + x for x in n.get('inline', {}).get((i, j), ())]
            if (i, j) in base:          # BASE generates the VTM itself
                reg, ad, nm, auto = base[(i, j)]
                cur[reg] = (ad, nm, auto)
                r, op, a = reg, 'BASE', nm
            else:
                r, op, a = operand(h, i)
            t = ' %s%s,%s,%s' % (l if j == 0 else '', r or '', op, a)
            c = com.get((i, j)) or (com.get(i) if j == 0 else None)
            out.append(t.ljust(26) + '. ' + c if c else t)
        i += 1
    for x in n.get('tail', []):
        out.append(' ' + x)
    out.append(' ,END,')
    path = os.path.join(HERE, 'madlen', 'lib22' if n['lib'] == 'C' else '', n.get('file', key).replace('*', '%') + '.mad')
    open(path, 'w').write('\n'.join(x if ',ISO,' in x else x.rstrip() for x in out) + '\n')
    print(path[len(HERE) + 1:], len(out), 'lines')


# ---------------------------------------------------------------- БЕМШ
BE = dict(zip(S[:0o46], '''зп зпм рег счм сл вч вчоб вчаб сч и нтж слц знак или дел умн сбр рзб чед нед
слп вчп сд рж счрж счмр э32 увв слпа вчпа сда ржа уи уим счи счим уии сли'''.split()))
BE.update(zip(L, 'э20 э21 мода мод уиа слиа по пе пб пв выпр стоп пио пино э36 цикл'.split()))


def bemsh(key):
    '''УПОТР makes every address of the module relative to the base register
    when the instruction has no register of its own; ПВ is moved by the
    translator into the right half, so the empty МОДА are not written.'''
    n = N.M[key]
    lib = asplib.lib(*getattr(objcmp, n['lib']))
    mod = lib.get(n.get('cat', key))
    p = objcmp.split(lib.body(mod))
    code, des, ncmd = p['cmd'] + p['const'], p['desig'], len(p['cmd'])
    lab, data, com, ext = n['labels'], n.get('data', {}), n.get('com', {}), n.get('ext', {})
    ent = {a: e for e, a in mod[4]}
    out = ['*' + ' ' * 5 + x if x else '*' for x in n['head'].strip('\n').split('\n')]
    row = lambda l, o, a='', c='': out.append(('%s\t%s\t%s' % (l, o, a if a != '' or not c else '0')).rstrip() + ('\t' + c if c else ''))
    q = lambda v: '' if v == 0 else str(v) if abs(v) < 10 else ('-' if v < 0 else '') + "'%o'" % abs(v)

    def near(a):
        b = max(x for x in lab if x <= a)
        return lab[b] + ('+%s' % q(a - b) if a > b else '')

    def raw(i):
        w = code[i]
        return w

    row(n.get('name', key), 'старт', '1')
    for x in n.get('decl', []):
        row(*x)
    cur = None
    i = 0
    while i < len(code):
        for x in n.get('blocks', {}).get(i, '').split('\n') if i in n.get('blocks', {}) else []:
            out.append('*     ' + x)
        l = lab.get(i, '')
        if i in ent:
            row('', 'входн', ent[i])
            l = ent[i]
        if i in data:
            f = data[i]
            k, c = f if isinstance(f, tuple) else (f, '')
            if k[0] == 'B':
                row(l, 'пам', int(k[1:]), c); i += int(k[1:]); continue
            if k[0] == 'A':
                row(l, 'конд', 'а(%s)' % k[1:], c)
            elif k[0] == 'E':
                row(l, 'конд', "е'%s'" % k[1:], c)
            else:
                r = n.get('raw', {}).get(i, code[i])
                t = r.to_bytes(6, 'big')
                if k == 'T':                # up to 5 characters, at the right end of the word
                    t = t.lstrip(b'\0')
                    assert all(32 <= x < 127 and x != 39 for x in t), (l, oct(r))
                    row(l, 'конд', "д'%s'" % t.decode(), c)
                elif all(32 <= x < 127 and x != 39 for x in t) and t != b'@' * 6:
                    # six KOI-7 characters; '@' * 6 is blanks in the internal code
                    row(l, 'конд', "д'%s'" % t.decode(), c)
                else:
                    row(l, 'конд', "в'%o'" % r if r >> 47 == 0 or r != (1 << 48) - 1 else "в'-1'", c)
            i += 1
            continue
        w = code[i]
        done = False
        for j, h in enumerate((w >> 24, w & 0o77777777)):
            if h == 0o2200000:
                f = w >> 24
                nxt = code[i + 1] >> 24 if i + 1 < len(code) else 0
                ends = f >> 19 & 1 and f >> 15 & 15 in (8, 9)
                if j == 1 and not ends and not lab.get(i + 1) and i + 1 not in ent and i + 1 not in data:
                    row(l if not done else '', 'мода')
                continue
            r, c = h >> 20, com.get((i, j)) or (com.get(i) if j == 0 else '') or ''
            if h >> 19 & 1:
                op, ad = L[h >> 15 & 15], h & 0o77777
                idx = op in ('VTM', 'UTM', 'VLM', 'VZM', 'V1M', 'VJM')
                if i < ncmd and ad >= 0o74000:
                    a = ext[ad - 0o74000]
                elif i < ncmd and ad >= 0o40000:
                    a = near(ad - 0o40000)
                elif cur and r == cur and not idx:
                    a, r = near(ad), 0
                elif i >= ncmd and op == 'VJM':
                    a = near(ad)
                else:
                    a = q(ad - 0o100000 if ad > 0o70000 else ad)
            else:
                op, ad = S[h >> 12 & 63], h & 0o7777
                if op in ('ASN', 'E+N', 'E-N'):
                    a = '64' + ('%+d' % (ad - 64) if ad != 64 else '')
                elif op in ('ATI', 'STI', 'ITA', 'ITS', 'MTJ', 'J+M'):
                    a = str(ad) if ad else ''
                elif i < ncmd and ad >= 0o4000:
                    a = ext[ad - 0o4000]
                else:
                    if h >> 18 & 1:
                        ad -= 0o10000
                    a = q(ad)
                    if cur and r == cur:
                        a, r = near(ad), 0
            row(l if not done else '', BE[op], a + ('(%d)' % r if r else ''), c)
            done = True
            if (i, j) in n['base']:
                cur, nm = n['base'][(i, j)]
                row('', 'употр', '%s(%d)' % (nm, cur))
        i += 1
    for x in n['tail']:
        row(*x)
    row('', 'финиш')
    path = os.path.join(HERE, 'bemsh', key + '.be')
    open(path, 'w').write('\n'.join(out) + '\n')
    print(path[len(HERE) + 1:], len(out), 'lines')


for k in sys.argv[1:] or N.M:
    (bemsh if N.M[k].get('be') else gen)(k)
