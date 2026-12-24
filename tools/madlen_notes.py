"""Annotations for madlen_gen.py.  Addresses are octal word numbers in the
module; (a, 1) is the right half.  data: T<n> ISO text of n words, B<n> BSS,
I INT, L LOG, O OCT, X TEXT, Z address; in БЕМШ T is
1-5 KOI-7 characters at the right end of a word (six are found without a mark).  ext: numbers of external references."""
CYR = {ord(a): b for a, b in zip('`abcdefghijklmnopqrstuvwxyz{|}~',
                                 'ЮАБЦДЕФГХИЙКЛМНОПЯРСТУЖВЬЫЗШЭЩЧ')}


def L(**k):
    return {int(x[1:], 8): v for x, v in k.items()}


M = {}
M['READ'] = dict(lib='A', head='''
READ - read a card through READ* of the monitor. Called with the address
of the buffer in M8, unlike READ*, which wants it in the accumulator.
Used only by the old GETCH (module IDIC).''',
    decl=['READ*:,SUBP,'], ext={1: 'READ*'}, labels=L(_4='RET'), tail=['RET:,BSS,1'],
    com={0: 'A = return address', (1, 0): 'keep it: READ* uses M13', (1, 1): 'A = M8 = buffer'})

M['SETCH'] = dict(lib='A', head='''
SETCH - put the character SYM into the page buffer KPAGE (/ASP4/, 8000
words, 6 characters each). Does nothing when printing is suppressed (NOPRT,
page outside НСП..КСП). A full buffer stops the job with a message.
REWCHR - start the buffer again and clear it.
PROOF, SLASH - do nothing here (left from another version).''',
    decl=['*ASP4*:,LC,8048        . LINE(48),KPAGE(8000)', '*ASP2*:,LC,1           . SYM',
          '*ASPPAG*:,LC,6         . word 5 = NOPRT', 'IWA:,SUBP,', 'PRINT8:,SUBP,', 'MONCARD*:,LC,0         . current card of the monitor'],
    ext={2: '*ASP2*', 4: 'IWA', 5: 'PRINT8', 6: 'MONCARD*', 7: '*ASPPAG*+4', 8: '*ASP4*+8048', 9: '*ASP4*+48', 10: '-7999'},
    labels=L(_0='B', _11='FULL', _31='CLR', _34='M48', _35='TFULL', _42='BYTE', _43='CH', _44='IAD'),
    base={(1, 1): (8, 0, 'B', True), (0o24, 0): (8, 0, 'B', False)},
    tail=['CH:,BSS,1              . character for IWA', 'IAD:,BSS,3             . descriptor: address, shift'],
    data={0o34: 'I', 0o35: 'T4', 0o41: ('L', 'ЛHEH, end of line'), 0o42: 'L'},
    com={(1, 0): 'NOPRT # 0: return', (2, 0): 'address of the next character', (3, 1): 'is it the end of KPAGE?',
         (4, 1): 'SYM', (5, 1): 'low 8 bits', (0o10, 1): 'IWA(CH,IAD) returns to the caller',
         0o11: 'print the message', (0o15, 0): 'and the current card', (0o21, 0): 'end of the job',
         (0o26, 0): 'before the first character of a word', (0o31, 0): 'clear 8000 words'})
M['SETCH']['base'][(0o24, 0)] = (8, 0, 'B', True)

M['IWA'] = dict(lib='A', head='''
Access to 8-bit characters, 6 in a word, through a descriptor of two words:
D(1) = address of the word, D(2) = shift of the last character taken
(48, 40, ... 0; -48, -40, ... 0 for writing). Both are kept as integers.
IWA(CH,D)  - write CH at the next position.
IRA(D)     - function: the next character.
LADR(X)    - function: address of X as an integer, for D(1).''',
    decl=['A/I0:,LC,1             . exponent of an integer zero'],
    ext={1: 'A/I0', 2: '-48', 3: '-8'}, labels=L(_0='B', _6='WR', _23='RD', _32='BYTE', _33='ONES'),
    base={(0, 0): (10, 0, 'B', True), (0o16, 0): (10, 0, 'B', True)}, data={0o32: 'L', 0o33: 'L'},
    com={(0, 1): 'M14 = address of D', (1, 0): 'M12 = address of CH', (2, 0): 'push CH; A = D(1)', (3, 0): 'shift',
         (4, 0): 'word is not full', (4, 1): 'next word', 6: 'next position', (7, 0): 'CH in its place',
         (7, 1): 'mask of the place', (0o11, 0): 'the word without it', (0o12, 1): 'put D back as integers',
         (0o17, 1): 'M12 = address of the word', (0o21, 0): 'not all characters taken', (0o23, 0): 'next position',
         (0o25, 0): 'push the character', (0o27, 1): 'store and pop it'})

M['CHTYPE'] = dict(lib='A', be=1, head='''
CHTYPE - for HYPHEN: classes of the letters of the last word on the line.
T(1) = number of letters, T(2..) = class 1-7 of each, from a table of 3-bit
fields: row = low 4 bits of the code, field = high 4 bits. T(1) = 0 when a
character is not a letter. Not more than 30 characters.''',
    decl=[('ASP2', 'опам', '462'), ('NCH', 'вэкв', 'ASP2+3'), ('NW', 'вэкв', 'ASP2+4'), ('EN', 'вэкв', 'ASP2+35'),
          ('BUF', 'вэкв', 'ASP2+65'), ('T', 'вэкв', 'ASP2+429')],
    ext={2: 'NCH', 3: 'NW', 4: 'EN', 5: 'BUF', 6: 'T', 8: 'EN-2', 10: 'T+1'},
    labels=L(_0='B', _6='NEXT', _24='LETTER', _32='END', _35='TAB', _55='M9', _56='M4', _57='C64', _60='M3', _61='IZERO', _62='MAX', _63='N'),
    base={(0, 0): (8, 'B')}, tail=[('N', 'пам', '1', 'letters on the line')],
    data={**{a: 'L' for a in range(0o35, 0o61)}, 0o61: 'L', 0o62: 'L'},
    com={(1, 0): 'M9 = letters done', (1, 1): 'NCH', (3, 1): 'EN(NW-1): end of the previous word',
         (6, 0): 'BUF(M10+1)', (7, 1): 'M11 = row', (0o12, 0): 'field number', (0o12, 1): '+ 1',
         (0o13, 0): 'three times that', (0o17, 1): 'the field comes out in Y', (0o20, 1): 'zero: not a letter',
         (0o21, 1): 'T(1) = 0', (0o24, 1): 'T(M9+2)', (0o27, 1): 'all letters done',
         (0o31, 0): 'not more than 30', (0o33, 1): 'T(1) = M9'})

M['FORIN'] = dict(lib='A', be=1, head='''
Building the name and the number of a directive.
FORBEG - clear CMD.
FORIN  - put SYM into CMD as its next character (6 at most).
FORNUM - ARG = ARG*10 + digit SYM.
OCTDEC - three decimal digits of ARG as characters, into DIG(1..3) of /ASP6/.''',
    decl=[('ASP2', 'опам', '429'), ('SYM', 'вэкв', 'ASP2'), ('CMD', 'вэкв', 'ASP2+424'), ('ARG', 'вэкв', 'ASP2+425'),
          ('ASP6', 'опам', '5'), ('DIG', 'вэкв', 'ASP6+1')], tail=[],
    ext={2: 'SYM', 3: 'CMD', 4: 'ARG', 7: '-1', 9: 'DIG-1'},
    labels=L(_0='B', _37='DIGIT', _46='MASKS', _54='BLANKS', _55='POS', _56='SHIFT', _57='SPARE', _61='W', _62='BYTE', _63='M4',
             _64='TEN', _65='POS0', _66='SHIFT0', _67='TENTH', _70='CHAR0'),
    base={(0, 0): (8, 'B')},
    data={**{a: 'L' for a in (*range(0o46, 0o57), 0o62, 0o63, 0o64, 0o65, 0o66, 0o67, 0o70)}, 0o57: 'B2', 0o61: ('B1', 'saved mode of the arithmetic; work'),
          0o54: ('L', 'six blanks (internal code 100B)'), 0o55: ('L', 'places left in CMD'), 0o56: ('L', 'shift: -40, -32 ... 0'),
          0o64: 'L', 0o67: 'L', 0o70: 'L'},
    com={(3, 0): 'SYM', (4, 1): 'to its place', (6, 0): 'mask of this place', (7, 0): 'CMD', (0o12, 0): 'keep the position',
         (0o15, 1): 'save the mode', (0o17, 0): 'SYM', (0o20, 0): 'the digit', (0o21, 0): 'ARG', (0o22, 1): 'low half of the product',
         (0o24, 1): 'restore the mode', (0o31, 0): 'CMD', (0o35, 1): 'ARG', (0o40, 0): 'ARG = ARG/10',
         (0o40, 1): 'the remainder', (0o42, 0): 'DIG(M11)'})

M['PT8BNP'] = dict(lib='A', head='''
PT8BNP - binary output to 8-channel punched tape, in place of the routine
of the same name in Monitor-80 (module IOXXPTWT). Saves the registers,
reads 15 words at M3 without using them, and enters PLIKS past its beginning.
PLIKS is not in Monitor-80; ASPID does not call PT8BNP.''',
    decl=['SAVE*HID:,SUBP,', 'ASAVE*:,SUBP,', 'PLIKS:,SUBP,'], ext={1: 'SAVE*HID', 2: 'ASAVE*', 4: '-14', 5: 'PLIKS+4'},
    labels=L(_4='COPY'),
    com={(1, 0): 'save the registers', (2, 0): 'M8 = M3', (2, 1): 'M6 = the word at M2', (4, 0): 'read 15 words',
         (5, 1): 'return through ASAVE*'})

M['BCD'] = dict(lib='A', be=1, head='''
BCD(X,RES,ND) - RES = 6 characters: real X with ND digits after the point.
IBCD(N,RES)   - RES = 6 characters: integer N.
A number that does not fit gives "    **".
M12 = decimal exponent: number of digits before the point.''',
    labels=L(_0='B', _2='REAL', _15='PLUS', _21='POWER', _23='POW1', _25='ROUND', _42='EXIT', _44='LESS1', _53='FRAC', _54='ZEROS', _60='ALLZ',
             _62='POINT', _65='INTEG', _77='IPLUS', _105='IDIG', _107='NUL', _110='NUL1', _112='NUL9', _113='DIGITS', _116='DIG1',
             _122='DIG2', _126='DIG9', _127='SCALE', _133='ZERO', _136='BIG', _141='UP', _144='DOWN', _146='SCALED', _150='STARS',
             _152='POWN', _153='NULN', _154='DIGN', _155='UPN', _156='FRACN', _157='TSTARS', _160='TBLANK', _161='LIMIT', _162='R', _163='MODE',
             _164='X', _165='WIDTH', _166='ND', _167='EPS', _171='TEN', _172='TENTHR', _173='FIVE', _174='FOUR', _175='MINUS', _176='MANT',
             _177='ONE', _200='TENTH', _201='RONE', _202='IONE', _203='DOT', _204='SIX', _205='CHAR0', _206='EXPZ', _207='EIGHT', _210='EXPM', _211='RTEN'),
    base={(1, 1): (8, 'B')}, tail=[],
    data={0o157: 'L', 0o160: 'L', 0o162: ('B1', 'the result'), 0o163: ('B1', 'saved mode of the arithmetic'), 0o164: 'B1',
          0o165: ('B1', 'places for digits'), 0o166: ('B1', 'digits after the point'), 0o167: 'B2',
          **{a: 'L' for a in (0o161, *range(0o171, 0o212))}, 0o175: 'T', 0o203: 'T', 0o205: 'T',
          0o211: 'E10.0', 0o200: 'E0.1', 0o201: 'E1.0', 0o171: 'L', 0o172: ('L', 'a little more than 0.1')},
    blocks={2: 'BCD: M9 = address of X, M14 = of RES, M10 = of ND', 0o15: 'ND = min(ND,WIDTH)', 0o21: '10**(-ND) for rounding',
            0o44: 'abs(X) < 1: 0, the point, zeros, digits', 0o62: 'append the point to R', 0o65: 'IBCD: M10 = address of N, M14 = of RES',
            0o107: 'append M10 zeros ("0") to R', 0o113: 'append A digits of X to R', 0o127: 'scale X below 1; M12 = its decimal exponent',
            0o150: 'the number does not fit', 0o152: 'ends of the loops'},
    com={(5, 0): 'save the mode', (6, 1): '6 places less the point', (0o11, 1): 'negative: one place less', (0o13, 1): 'and a minus',
         (0o25, 1): 'too large?', (0o27, 1): 'abs(X)', (0o42, 0): 'RES = R', (0o43, 0): 'restore the mode',
         (0o117, 0): 'next digit', (0o120, 1): 'the rest of the number', (0o122, 0): 'put the digit into R'},
    )
M['BCD']['blocks'][0o107] = 'append M10 characters "0" to R'

M['IDIC'] = dict(lib='A', be=1, name='GETCH', head='''
Catalogued as IDIC, but the module calls itself GETCH: the previous version
of GETCH, replaced by the Fortran one. Nothing calls it.
SYM = next character of the card in LINE(3..), 72 columns; the next card is
read with READ and listed by PRENT. TABLE recodes the character: a word has
several internal codes, and /ASP1/ word 5 is the shift that selects one
(ASPID still sets it, to 24, and no other module reads it).''',
    decl=[('ASP1', 'опам', '5'), ('KSHIFT', 'вэкв', 'ASP1+4'), ('ASP2', 'опам', '429'), ('SYM', 'вэкв', 'ASP2'),
          ('ASP4', 'опам', '15048'), ('LINE', 'вэкв', 'ASP4'), ('PRENT', 'extrd', 'PRENT'), ('READ', 'extrd', 'READ')], tail=[],
    ext={2: 'KSHIFT', 4: 'SYM', 7: 'PRENT', 8: 'READ', 9: '-72', 11: 'LINE+2', 12: '-1', 14: 'LINE+1'},
    labels=L(_0='B', _13='SAME', _17='TAKE', _32='COL', _33='BYTE', _34='IZERO', _35='IWORD', _36='LEFT', _37='W', _40='RET', _41='TABLE'),
    base={(0, 0): (8, 'B')},
    data={0o32: ('L', 'columns taken; 72 = read a card'), 0o33: 'L', 0o34: ('L', 'exponent of an integer'), 0o35: ('L', 'word of the card'), 0o36: ('L', 'characters left in W'),
          0o37: 'B1', 0o40: 'B1', **{a: 'L' for a in range(0o41, 0o500)}},
    com={(3, 1): '72 columns taken?', (6, 0): 'READ wants the buffer in M8', (0o15, 0): 'next word of the card',
         (0o20, 1): 'the character comes out in Y', (0o21, 1): 'TABLE(character)', (0o22, 1): 'shift from /ASP1/',
         (0o24, 1): 'SYM', (0o25, 1): 'column + 1'},
    )

IT = {}
M['ITC'] = dict(lib='A', head='''
ITC(K) - function: table entry for the internal code K (0-255).
Fields of an entry, from the right, as PRINT and PTCONS take them:
bits 1-8 character on the printer; 10-12 = 1: underlined; 13-20 character
on the tape, 22-24 its register (1 Latin, 2 Cyrillic, 0 any); 25-32 the
code in the other register, 34-36 that register. Bits 37-48 and, for signs
and digits, 25-36 hold older codes that nothing reads.
Internal codes: 100B-137B signs and digits (ASCII + 40B), 200B-236B and
240B-277B Cyrillic, 300B-336B and 341B-372B Latin and Cyrillic, of these
240B-277B and 300B-336B emphasised.''',
    labels=L(_3='TABLE'), data={a: 'L' for a in range(3, 0o403)},
    com={0: 'address of K', (1, 1): 'TABLE(K)'})
M['ITC/C'] = dict(M['ITC'], lib='C', cat='ITC', name='ITC', file='ITC', head='''
ITC of library 22. One entry differs from variant A: the full stop, 116B,
here 7340 0153 0056 0056, in A 7340 0000 2056 0056. See madlen/ITC.mad.''')

M['PROGRAM'] = dict(lib='B', head='''
PROGRAM - main program of variant B, "ASPID НА 57": open a card file on
channel 057 (Fortran unit 15), run ASPID, close the file with STOPS (module PRINT8).
PRINT80 - the system name of the print routine, directed to PRINT8 here.''',
    decl=['WBEGIN:,SUBP,', 'ASPID:,SUBP,', 'PRINT8:,SUBP,', 'STOPS:,SUBP,', 'RETS:,SUBP,'],
    ext={1: 'WBEGIN', 2: 'ASPID', 3: 'PRINT8', 4: 'STOPS', 5: 'RETS'}, labels=L(_6='CH57'), data={6: 'L'},
    com={(0, 0): 'return address of the job', (0, 1): 'STOPS will use it', (3, 0): 'open channel 057 from zone 0',
         (4, 1): 'ASPID will return to STOPS'})

M['PRINT8'] = dict(lib='B', be=1, head='''
PRINT8 - in place of the print routine of the monitor: the printout of ASPID
becomes a file of cards on channel 057. BILIST prints two pages side by side;
here the left 63 columns of a line go to the file at once, and the right part
is kept in *ПPABAЯ* (66 lines of 12 words) and follows as a page of its own.
Cards ".." start a page, "..NN" stand for NN empty lines.
STOPS - write "*READ OLD", close the file, return by the address in RETS.
The first character of a line must be a blank or 1 (new page); any other
runs into the privileged command IJ and stops the job.''',
    tail=[('ПРАВАЯ', 'опам', '792'), ('WRCARD', 'extrd', 'WRCARD'), ('WRIEND', 'extrd', 'WRIEND')],
    ext={1: 'ПРАВАЯ', 2: 'WRCARD', 3: 'WRIEND', 4: '-12', 5: '-17', 6: '-9', 7: '-11', 8: '-13', 9: '-13', 10: '-10'},
    labels=L(_0='B', _1='SAVE', _10='LINE', _11='LEFT', _17='RIGHT', _21='KEEP', _24='EXIT', _25='REST', _33='NEWP', _35='NEXTR', _36='SHIFT',
             _52='FIRST', _53='OUT', _56='EMPTY', _61='TEST', _62='TEST1', _65='FULL', _71='TENS', _75='UNITS', _77='PUT', _105='PLAIN', _106='ONE',
             _115='RETS', _116='PAGE', _120='CARD', _136='CPAGE', _137='BLINE', _152='BLANK', _154='CNN', _155='CNN2', _172='TREAD', _173='TOLD',
             _174='ACARD', _175='APAGE', _176='ACNN', _177='PTR', _200='NEMPTY', _201='ARIGHT', _202='C40', _203='M3CH', _204='M4CH', _205='C1',
             _206='TEN16', _207='C21', _210='FILL2', _211='FILL3', _212='BYTE', _213='C10', _214='TNN', _215='MIN3'),
    base={(2, 1): (2, 'B')},
    data={0o115: ('B1', 'entry RETS: return address for STOPS'), 0o120: ('B10', 'card: 63 columns of text'), **{a: 'L' for a in range(0o132, 0o154)}, 0o154: 'B1', **{a: 'L' for a in range(0o155, 0o174)},
          0o174: 'ACARD', 0o175: 'ACPAGE', 0o176: 'ACNN', 0o177: ('B1', 'place in ПРАВАЯ'), 0o200: ('B1', 'empty lines met'),
          0o201: 'AПРАВАЯ', **{a: 'L' for a in range(0o202, 0o216)}, 0o202: 'T', 0o210: 'T', 0o211: 'T'},
    blocks={0o10: 'a line: left part to the file', 0o17: 'right part to *ПPABAЯ*', 0o24: 'restore M1-M13 and return',
            0o33: 'new page: write the kept right parts as a page', 0o53: 'OUT: write the card at address A; count empty ones',
            0o116: 'write the card ".."'},
    com={(1, 0): 'save M1-M13', (3, 0): 'M1 = address of the line', (4, 1): 'its first character', (5, 0): 'blank', (6, 0): '1', (7, 0): 'neither: stop',
         (0o12, 0): 'CARD', (0o51, 0): 'the first kept line is empty', (0o54, 0): 'second character', (0o55, 0): 'end of line',
         (0o65, 0): 'empty lines before this one', (0o67, 0): '..00', (0o75, 1): 'units to their place', (0o103, 1): 'then the card itself',
         (0o116, 0): '-3: the empty lines of the page head do not count'},
    raw={0o172: 0o1245110520242040, 0o173: 0o2364610410020040})

M['IДИMДИ'] = dict(lib='B', head='''
Reading back the cards written by PRINT8, for ДИMИП.
IДИMДИ(CARD) - function: 0 if the end of the card (words 12, 13) is blank,
               else not 0.
IДИMДO(CARD) - function: -1 for a card of text; 0 for ".. ", NN for "..NN",
               and then these characters are replaced by blanks.''',
    decl=['IДИMДИ:,SUBP,'], ext={1: 'IДИMДИ', 3: '@BLANK', 4: '@ZERO', 5: '@DOTS', 6: '@M4', 7: '@MIN1', 8: '@BLANK4'},
    labels=L(_12='NOT0', _22='TEXT', _23='CLEAR', _26='BLANK', _27='DOTS', _30='MIN1', _31='ZERO', _32='BLANK4', _33='M4'),
    base={(0, 0): (8, 0, 'IДИMДИ', True), (6, 0): (8, 0, 'IДИMДИ', True)},
    data={0o26: 'T1', 0o27: 'T1', 0o30: 'I', 0o31: 'I', 0o32: 'L', 0o33: 'L'},
    com={(1, 0): 'CARD(13)', (2, 0): 'not blank', (2, 1): 'CARD(12)', (3, 1): 'its last 3 characters', (7, 0): 'CARD(1)',
         (0o10, 0): 'the first 3 characters', (0o12, 0): 'the first 2', (0o13, 1): 'first digit', (0o14, 1): 'times 2',
         (0o15, 1): 'times 8', (0o16, 1): 'second digit', (0o23, 0): 'push the result', (0o25, 0): 'store the word, pop the result'})

M['ASPID*'] = dict(lib='C', assem=1, head='''
ASPID* (*ASPID) - call by *CALL ASPID*: load the program ASPID and run it.''',
    inline={(1, 1): ['LOADCALL:,SUBP,']}, ext={1: 'NAME', 2: 'LOADCALL'}, labels=L(_0='B', _2='NAME'), data={2: 'X'},
    com={(0, 0): 'push A; name of the program'})

M['ASPID*W'] = dict(lib='C', assem=1, head='''
ASPID in library 22 of OS Dubna: start and input.
*CALL ASPID*W - pages go to magnetic tape (/REGIM/ word 2 = 1).
*CALL ASPID*D - to the printer. With *CALL ASPID*D:MACRO the built-in
macros below are read before the text.
ASCARD(BUF)   - next card for GETCH: a line of the macros or READ*.
/REGIM/: 1 bold flag 200B, 2 tape, 3 records written, 4 next macro line.''',
    decl=['*REGIM*:,LC,4', 'TAPE:,EQU,*REGIM*+1', 'NREC:,EQU,*REGIM*+2', 'NEXTL:,EQU,*REGIM*+3',
          'PRINT8:,SUBP,', 'READ*:,SUBP,', 'LOADANGO:,SUBP,', 'KILNUMPG:,SUBP,'],
    inline={(0o40, 0): ['OCTTDEC:,SUBP,']},
    ext={1: '*REGIM*', 2: 'TAPE', 3: 'NREC', 4: 'NEXTL', 13: 'TEXT', 14: 'TEXT', 5: 'PRINT8', 6: 'READ*', 7: 'LOADANGO', 8: 'KILNUMPG', 10: '-13', 11: '-1', 12: 'OCTTDEC'},
    labels=L(_4='B1', _7='NOMAC', _14='NAME', _17='B2', _20='COPY', _25='PAD', _33='LAST', _36='B3', _44='INFO', _46='TEXT', _50='NUM',
             _51='TEXT2', _53='MACROS', _167='BOLD', _170='C2', _171='DIGITS', _172='BLANK', _173='TMACRO', _174='IONE', _175='TMACR', _176='ADDR'),
    base={(4, 0): (14, 4, 'B1', True), (0o17, 1): (8, 0o17, 'B2', True), (0o36, 0): (3, 0o36, 'B3', True)},
    data={0o14: 'X', 0o44: ('P', [',Z00,TEXT', ',Z00,TEXT                . text for *64']), 0o45: ('P', [',002,', '8,000,']), **{a: 'L' for a in range(0o46, 0o53)}, 0o50: 'B1', 0o53: 'T75', 0o166: ('L', 'end of the macros'),
          0o167: 'L', 0o170: 'L', 0o171: ('L', 'blanks (GOST) and digits'), 0o172: 'T1', 0o173: 'T1', 0o174: 'I', 0o175: 'T1', 0o176: 'L'},
    com={(2, 0): 'M3 = the control card', (3, 0): 'M1 = return address', (4, 1): 'its third word', (5, 0): 'is it :MACR?', (0o10, 0): 'macros or 0',
         (0o11, 0): 'flag of bold characters', (0o12, 0): 'return to B3', (0o13, 0): 'load ASPID and run it', (0o16, 0): 'no macros: read a card',
         (0o20, 0): 'copy a line', (0o23, 0): 'end of the macros', (0o23, 1): 'next line begins with MAKPO', (0o25, 0): 'blanks up to 14 words',
         (0o35, 1): 'print the line', (0o36, 1): 'records written', (0o37, 1): 'none', (0o42, 0): 'print ЗАПИСАНО nn ЛИСТОВ'})
