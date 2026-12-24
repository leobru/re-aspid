#!/usr/bin/env python3
"""Run an ASPID text through library 22 under `dubna` and get a punched tape.

    python3 tools/lib22tape.py SOURCE.txt OUTDIR

Library 22 has no PTCONS, so the deck compiles dubna/PTCONS.f and dubna/PTE70.mad
first.  Makes OUTDIR/NAME.dub (deck), .out (printout), .pt (tape), .txt (decoded).
SOURCE may begin with its own *CALL ASPID*D card and end with `*`; the directive
FL, which switches the tape on, is put in front of the text.
"""
import os, re, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, out = sys.argv[1], os.path.abspath(sys.argv[2])
name = os.path.splitext(os.path.basename(src))[0]
os.makedirs(out, exist_ok=True)
text = [l.rstrip('\r') for l in open(src).read().rstrip('\n').split('\n')]
call = '*call aspid*d'
if re.match(r'\*call +aspid', text[0], re.I):
    call = text.pop(0)
if text[-1].strip() == '*':
    text.pop()
text = [l or ' ' for l in text]
rd = lambda f: open(os.path.join(here, 'dubna', f)).read().rstrip('\n').split('\n')
esc = '#' if ':' in call else '%'       # :MACRO changes the control character
deck = ['*name aspid', '*disc:1/local', '*file:lenta,53,w', '*no list', '*ftn', *rd('PTCONS.f'),
        '*madlen', *rd('PTE70.mad'), '*library:22,23', call, esc + 'FL', *text, '*end file']
p = os.path.join(out, name)
open(p + '.dub', 'w').write('\n'.join(deck) + '\n')
tape = os.path.join(out, 'lenta.bin')
with open(p + '.out', 'w') as f:
    subprocess.run(['dubna', p + '.dub'], cwd=out, stdout=f, stderr=f, timeout=60)
b = open(tape, 'rb').read() if os.path.exists(tape) else b''
if os.path.exists(tape):
    os.remove(tape)
if not b.strip(b'\0'):
    sys.exit('no tape, see ' + p + '.out')
# the last zone is filled up with NULs (blank tape); every record is whole words
n = len(b.rstrip(b'\0'))
open(p + '.pt', 'wb').write(b[:(n + 5) // 6 * 6])
with open(p + '.txt', 'w') as f:
    subprocess.run([sys.executable, os.path.join(here, 'tools/ptape.py'), p + '.pt'], stdout=f)
