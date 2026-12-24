#!/usr/bin/env python3
"""ptcheck.py NAME: check the tape decoder on NAME.pt / NAME.out of one ASPID
run (tools/aspid2tape.py, tools/lib22tape.py).  Compares the text of the tape with the printout
line by line (letters of one shape and case folded), and the capitals on the
tape with the underlining on the printer.  Blank lines and page heads are skipped."""
import re, subprocess, sys, os
name = sys.argv[1]
me = os.path.dirname(os.path.abspath(__file__))
tape = subprocess.run([sys.executable, me + '/ptape.py', name + '.pt'], capture_output=True, text=True).stdout
tape = tape[tape.index('---- page ----'):].split('\n')
tape = [x.rstrip() for x in tape if x.strip() and x != '---- page ----']
FOLD = str.maketrans('АВЕКМНОРСТХУ’′↑°≠∧', "ABEKMHOPCTXY''@@#&")    # and the glyphs of the printer
fold = lambda s: s.upper().translate(FOLD)
# printout: each line is followed by its row of underlining, 2 columns further
out = open(name + '.out').read()
out = out[re.search(r'(?<=[\n\f]) {60,}1\n', out).start():].split('\n')
out = [x.replace('\f', '') for x in out]
prn, i = [], 0
dubna = '*LIBRARY:22' in open(name + '.out').read()
stray = []
while i < len(out):
    a = out[i].rstrip()
    if a.strip() in ('КОНЕЦ', 'KOHEЦ') or a.startswith(' КОНЕЦ ЗАДАЧИ'):
        break
    if re.fullmatch(r' {60,}\d+', a) or not a.strip():
        i += 1; continue
    if a.startswith('******') or a.startswith(' ******'):
        stray += out[i:i + 2]; i += 2; continue
    b = out[i + 1].rstrip() if i + 1 < len(out) else ''
    i += 2
    if dubna:       # underlining is merged into the blanks of the line; if some of it falls
                    # on letters, the line ends with `\` and the rest is in the next one
        if not a.endswith('\\'):
            i -= 1; b = ''
        a = a.removesuffix('\\')
        t = tape[len(prn)] if len(prn) < len(tape) else ''
        m = {k for k, c in enumerate(a) if c == '_' and t[k - 1:k] in ('', ' ')}
        w = max(len(a), len(b))
        b = ''.join('_' if k in m or b[k:k + 1] == '_' else ' ' for k in range(w))
        a = ''.join(' ' if k in m else c for k, c in enumerate(a)).rstrip()
    prn.append((a[1:], b[3:] if set(b) <= {' ', '_'} else ''))
bad = under = letters = caps = 0
diff = []
for n, (t, (a, b)) in enumerate(zip(tape, prn)):
    if fold(t) != fold(a):
        bad += 1; diff.append((n, t, a))
        continue
    for k, c in enumerate(t):
        if c.isalpha():
            letters += 1; caps += c.isupper()
            if c.isupper() != (b[k:k + 1] == '_'):
                under += 1; diff.append((n, 'case', k, t, b)) if len(diff) < 20 else None
print('%d lines on tape, %d in print; %d differ in text' % (len(tape), len(prn), bad))
print('%d letters, %d capitals; %d where capital and underlining disagree' % (letters, caps, under))
for d in stray + diff[:int(sys.argv[2]) if len(sys.argv) > 2 else 12]:
    print(d)
