*     CHTYPE - for HYPHEN: classes of the letters of the last word on the line.
*     T(1) = number of letters, T(2..) = class 1-7 of each, from a table of 3-bit
*     fields: row = low 4 bits of the code, field = high 4 bits. T(1) = 0 when a
*     character is not a letter. Not more than 30 characters.
CHTYPE	старт	1
ASP2	опам	462
NCH	вэкв	ASP2+3
NW	вэкв	ASP2+4
EN	вэкв	ASP2+35
BUF	вэкв	ASP2+65
T	вэкв	ASP2+429
B	уиа	B(8)
	употр	B(8)
	ржа	3
	уиа	(9)	M9 = letters done
	мода	NCH	NCH
	сч
	и	M9
	зп	N
	мод	NW	EN(NW-1): end of the previous word
	мода	EN-2
	сч
	уи	10
NEXT	мода	BUF(10)	BUF(M10+1)
	сч
	и	M4
	уи	11	M11 = row
	мода	BUF(10)
	сч
	сда	64+4
	и	M4
	уи	12	field number
	слиа	1(12)	+ 1
	уии	14(12)	three times that
	сли	12(12)
	сли	12(14)
	счи	12
	вчоб	C64
	уи	12
	мода	TAB(11)
	сч
	сда	64-64(12)
	счмр	0	the field comes out in Y
	и	M3
	пе	LETTER	zero: not a letter
	сч	IZERO
	мода	T	T(1) = 0
	зп
	ржа	6
	пб	(13)
LETTER	или	IZERO
	мода	T+1(9)	T(M9+2)
	зп
	слиа	1(10)
	слиа	1(9)
	счи	9
	вч	N
	по	END	all letters done
	счи	9
	вчоб	MAX
	по	NEXT	not more than 30
END	ржа	6
	счи	9
	или	IZERO
	мода	T	T(1) = M9
	зп
	пб	(13)
TAB	конд	в'12021202'
	конд	в'500011101110'
	конд	в'400022202220'
	конд	в'22202220'
	конд	в'22022200'
	конд	в'11101110'
	конд	в'22002200'
	конд	в'400022002200'
	конд	в'600024222422'
	конд	в'500011011101'
	конд	в'50032003200'
	конд	в'50022262220'
	конд	в'500021002100'
	конд	в'700022252220'
	конд	в'500022002200'
	конд	в'50010101010'
M9	конд	в'777'
M4	конд	в'17'
C64	конд	в'100'
M3	конд	в'7'
IZERO	конд	в'6400000000000000'
MAX	конд	в'30'
N	пам	1	letters on the line
	финиш
