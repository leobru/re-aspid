*     Building the name and the number of a directive.
*     FORBEG - clear CMD.
*     FORIN  - put SYM into CMD as its next character (6 at most).
*     FORNUM - ARG = ARG*10 + digit SYM.
*     OCTDEC - three decimal digits of ARG as characters, into DIG(1..3) of /ASP6/.
FORIN	старт	1
ASP2	опам	429
SYM	вэкв	ASP2
CMD	вэкв	ASP2+424
ARG	вэкв	ASP2+425
ASP6	опам	5
DIG	вэкв	ASP6+1
B	уиа	B(8)
	употр	B(8)
	сч	POS
	уи	9
	сч	SHIFT
	уи	10
	слиа	-1(9)
	мода	SYM	SYM
	сч
	и	BYTE
	сда	64(10)	to its place
	зп	W
	слиа	8(10)
	мода	(9)	mask of this place
	сч	MASKS
	мода	CMD	CMD
	и
	или	W
	мода	CMD
	зп
	мода
	счи	9	keep the position
	зп	POS
	счи	10
	зп	SHIFT
	пб	(13)
	входн	FORNUM
FORNUM	уиа	B(8)
	счрж	'77'	save the mode
	зп	W
	ржа	3
	мода	SYM	SYM
	сч
	и	M4	the digit
	зп	W
	мода	ARG	ARG
	сч
	умн	TEN
	счмр	'100'	low half of the product
	сл	W
	мода	ARG
	зп
	рж	W	restore the mode
	пб	(13)
	входн	FORBEG
FORBEG	уиа	B(8)
	сч	POS0
	зп	POS
	сч	SHIFT0
	зп	SHIFT
	сч	BLANKS
	мода	CMD	CMD
	зп
	пб	(13)
	входн	OCTDEC
OCTDEC	уиа	B(8)
	счрж	'77'
	зп	W
	ржа	3
	уиа	3(11)
	мода	ARG	ARG
	сч
DIGIT	умн	TENTH
	мода	ARG
	зп	0	ARG = ARG/10
	счмр	'100'	the remainder
	умн	TEN
	или	CHAR0
	мода	DIG-1	DIG(M11)
	зп	(11)
	слиа	-1(11)
	мода	ARG
	сч
	пино	DIGIT(11)
	рж	W
	пб	(13)
MASKS	конд	в'7777777777777400'
	конд	в'7777777777600377'
	конд	в'7777777700177777'
	конд	в'7777740077777777'
	конд	в'7760037777777777'
	конд	в'17777777777777'
BLANKS	конд	в'2004010020040100'	six blanks (internal code 100B)
POS	конд	в'6'	places left in CMD
SHIFT	конд	в'7777777777777730'	shift: -40, -32 ... 0
SPARE	пам	2
W	пам	1	saved mode of the arithmetic; work
BYTE	конд	в'377'
M4	конд	в'7760000000000017'
TEN	конд	в'4000000000000012'
POS0	конд	в'6'
SHIFT0	конд	в'7777777777777730'
TENTH	конд	в'4001463146314632'
CHAR0	конд	в'120'
	финиш
