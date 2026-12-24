#!/usr/bin/env python3
"""aspid2tape.py SOURCE.txt OUTDIR: format an ASPID text on Monitor-80
(variant A) with output to punched tape.  Writes OUTDIR/NAME.b6 (deck), .out
(printout), .pt (tape), .txt (decoded tape).

A text for OS Dubna that starts with `*CALL ASPID*D:MACROS` gets the built-in
macros of ASPID*W (madlen/lib22/ASPID%W.mad) in front, since variant A has none.
Needs dispak with tools/dispak-ptape.patch; its path in DISPAK, if not in PATH."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, outdir = sys.argv[1:3]
name = os.path.join(os.path.abspath(outdir), os.path.splitext(os.path.basename(src))[0])
text = open(src).read().split('\n')
cards = ['%FL']
if text[0].upper().startswith('*CALL ASPID'):
    if ':MACRO' in text[0].upper():
        mad = open(HERE + '/madlen/lib22/ASPID%W.mad').read()
        mad = mad[mad.index(' MACROS:'):]
        mad = mad[:mad.index(',LOG,0 ')]
        deck = ''.join(re.findall(r',ISO,\d+H(.*)\n', mad))
        cards += [x.rstrip() for x in re.split(r'(?=#MAKPO)', deck)]
        assert len(cards) == 11, 'macro deck not found'
    text = text[1:]
while text and text[-1].strip() in ('', '*'):
    text.pop()
cards += [x if x.strip() else ' ' for x in text]      # dispak drops empty lines
long = [x for x in cards if len(x) > 72]
if long:
    print('%d lines longer than 72 columns' % len(long), long[:3])
open(name + '.b6', 'w').write('\n'.join(
    ['ШИФР 419999 ЗС5^', 'лен 67(2048)^', 'врем 1000^', 'ацп 999^', 'EEB1A3', '*name', '*perso:671470',
     '*main aspid', '*define:53,TP', '*execute'] + cards + ['*end file', '``````', 'ЕКОНЕЦ', '']))
if os.path.exists(name + '.pt'):
    os.remove(name + '.pt')
with open(name + '.out', 'w') as f:
    subprocess.run([os.environ.get('DISPAK', 'dispak'), name + '.b6'], stdout=f, stderr=subprocess.STDOUT,
                   env=dict(os.environ, DISPAK_PTAPE=name + '.pt'), cwd=os.path.dirname(name))
if not os.path.exists(name + '.pt'):
    sys.exit('no tape was punched: see %s.out; is this the patched dispak?' % name)
with open(name + '.txt', 'w') as f:
    subprocess.run([sys.executable, HERE + '/tools/ptape.py', name + '.pt'], stdout=f)
