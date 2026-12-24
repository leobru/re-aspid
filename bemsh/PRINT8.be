*     PRINT8 - in place of the print routine of the monitor: the printout of ASPID
*     becomes a file of cards on channel 057. BILIST prints two pages side by side;
*     here the left 63 columns of a line go to the file at once, and the right part
*     is kept in *ПPABAЯ* (66 lines of 12 words) and follows as a page of its own.
*     Cards ".." start a page, "..NN" stand for NN empty lines.
*     STOPS - write "*READ OLD", close the file, return by the address in RETS.
*     The first character of a line must be a blank or 1 (new page); any other
*     runs into the privileged command IJ and stops the job.
PRINT8	старт	1
B	счим	14
	уиа	-12(14)
SAVE	счим	13(14)	save M1-M13
	цикл	SAVE(14)
	зп	(15)
	уиа	B(2)
	употр	B(2)
	мод	-17(15)	M1 = address of the line
	уиа	(1)
	сч	(1)
	сда	64+40	its first character
	нтж	C40	blank
	по	LINE
	нтж	C21	1
	по	NEWP
	выпр	0	neither: stop
*     a line: left part to the file
LINE	уиа	-9(14)
LEFT	сч	(1)
	мода	9(14)
	зп	CARD	CARD
	слиа	1(1)
	цикл	LEFT(14)
	сч	(1)
	и	M4CH
	или	FILL2
	зп	CARD+'12'
	счм	ACARD
	пв	OUT(13)
*     right part to *ПPABAЯ*
RIGHT	уиа	-11(14)
	мод	PTR
	уиа	(3)
KEEP	сч	(1)
	зп	(3)
	слиа	1(3)
	слиа	1(1)
	цикл	KEEP(14)
	счи	3
*     restore M1-M13 and return
EXIT	зп	PTR
	уиа	-12(14)
REST	мода	'14'(14)
	сч	-13(15)
	уи	13(14)
	цикл	REST(14)
	слиа	-13(15)
	сч	(15)
	уим	14
	зпм
	зпм
	зпм
	пб	(13)
*     new page: write the kept right parts as a page
NEWP	сч	PTR
	по	FIRST
	уиа	ПРАВАЯ(3)
	пв	PAGE(13)
NEXTR	уиа	-10(14)
SHIFT	сч	(3)
	сда	64-40
	счм	1(3)
	сда	64+8
	или	(15)
	мода	'12'(14)
	зп	CARD
	слиа	1(3)
	цикл	SHIFT(14)
	слиа	1(3)
	сч	CARD+'12'
	и	M3CH
	или	FILL3
	зп	CARD+'12'
	счм	ACARD
	пв	OUT(13)
	счи	3
	нтж	PTR
	пе	NEXTR
	пв	PAGE(13)
	сч	ARIGHT
	зп	PTR
	уиа	BLINE(1)	the first kept line is empty
	пб	RIGHT
FIRST	сч	ARIGHT
	пб	EXIT
*     OUT: write the card at address A; count empty ones
OUT	уи	14
	сч	(14)
	сда	64+32	second character
	и	BYTE
	нтж	C10	end of line
	пе	TEST
EMPTY	сч	NEMPTY
	ржа	7
	сл	C1
	зпм	NEMPTY
	ржа	6
	пб	(13)
TEST	уиа	-10(8)
TEST1	мода	'12'(8)
	сч	(14)
	нтж	BLANK
	пе	FULL
	цикл	TEST1(8)
	пб	EMPTY
FULL	сч	NEMPTY	empty lines before this one
	по	PLAIN
	нтж	C1
	по	ONE
	сч	TNN	..00
	зп	CNN
	ржа	7
TENS	сч	NEMPTY
	вч	C10
	пе	UNITS
	зп	NEMPTY
	сч	TEN16
	слц	CNN
	зп	CNN
	пб	TENS
UNITS	сч	NEMPTY
	сда	64-16	units to their place
	или	CNN
PUT	зп	CNN
	ржа	6
	сч
	зп	NEMPTY
	счи	14
	счим	13
	счм	ACNN
	пв	WRCARD(13)
	уим	13
	уи	14	then the card itself
	пб	WRCARD
PLAIN	счи	14
	пб	WRCARD
ONE	сч	BLANK
	пб	PUT
	входн	STOPS
STOPS	уиа	B(2)
	счм	TREAD
	зп	CNN
	сч	TOLD
	зп	CNN2
	счм	ACNN
	пв	WRCARD(13)
	пв	WRIEND(13)
	мод	RETS
	пб
	входн	RETS
RETS	пам	1	entry RETS: return address for STOPS
*     write the card ".."
PAGE	сч	MIN3	-3: the empty lines of the page head do not count
	зп	NEMPTY
	счм	APAGE
	пб	WRCARD
CARD	пам	10	card: 63 columns of text
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	в'1002001200000000'
CPAGE	конд	д'..    '
BLINE	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
BLANK	конд	д'      '
	конд	в'1002001200000000'
CNN	пам	1
CNN2	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	д'      '
	конд	в'1002001200000000'
TREAD	конд	д'*READ '
TOLD	конд	д'OLD   '
ACARD	конд	а(CARD)
APAGE	конд	а(CPAGE)
ACNN	конд	а(CNN)
PTR	пам	1	place in ПРАВАЯ
NEMPTY	пам	1	empty lines met
ARIGHT	конд	а(ПРАВАЯ)
C40	конд	д' '
M3CH	конд	в'7777777700000000'
M4CH	конд	в'7777777777600000'
C1	конд	в'1'
TEN16	конд	в'100000000'
C21	конд	в'21'
FILL2	конд	д'  '
FILL3	конд	д'   '
BYTE	конд	в'377'
C10	конд	в'12'
TNN	конд	д'..00  '
MIN3	конд	в'37777777777775'
ПРАВАЯ	опам	792
WRCARD	extrd	WRCARD
WRIEND	extrd	WRIEND
	финиш
