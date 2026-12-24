*     BCD(X,RES,ND) - RES = 6 characters: real X with ND digits after the point.
*     IBCD(N,RES)   - RES = 6 characters: integer N.
*     A number that does not fit gives "    **".
*     M12 = decimal exponent: number of digits before the point.
BCD	старт	1
B	уиа	B(8)
	пб	REAL
	входн	IBCD
IBCD	уиа	B(8)
	пб	INTEG
	употр	B(8)
*     BCD: M9 = address of X, M14 = of RES, M10 = of ND
REAL	уим	10
	уим	14
	уим	9
	мода
	сч	TBLANK
	зп	R
	счрж	'77'	save the mode
	зп	MODE
	ржа	3
	сч	FIVE	6 places less the point
	зп	WIDTH
	сч	(9)
	зп	X
	сл
	по	PLUS
	сч	FOUR	negative: one place less
	зп	WIDTH
	сч	R
	сда	64-8
	или	MINUS	and a minus
	зп	R
*     ND = min(ND,WIDTH)
PLUS	сч	(10)
	и	MANT
	зп	ND
	вчоб	WIDTH
	по	POWER
	сч	WIDTH
	зп	ND
*     10**(-ND) for rounding
POWER	сч	ND
	уи	9
	ржа
	сч	ONE
POW1	пио	ROUND(9)
	умн	TENTH
	пб	POWN
ROUND	зп	EPS
	вчоб	LIMIT	too large?
	вчаб	X
	пе	STARS
	сч	X
	знак	X	abs(X)
	сл	EPS
	зп	X
	пв	SCALE(11)
	ржа
	сч	X
	вч	RONE
	ржа	'27'
	пе	LESS1
	счи	12
	вчоб	WIDTH
	вч	ND
	пе	STARS
	счи	12
	пв	DIGITS(10)
	пв	POINT(9)
	сч	ND
	пв	DIGITS(10)
EXIT	сч	R	RES = R
	зп	(14)
	рж	MODE	restore the mode
	пб	(13)
*     abs(X) < 1: 0, the point, zeros, digits
LESS1	уиа	1(10)
	пв	NUL(9)
	пв	POINT(9)
	счи	12
	уи	10
	вчоб	ND
	по	FRAC
	сч	ND
	уи	10
	пв	NUL(9)
	пб	EXIT
FRAC	пио	ALLZ(10)
	пб	FRACN
ZEROS	пв	NUL(9)
	счи	12
	вчоб	ND
	сл	IONE
	пв	DIGITS(10)
	пб	EXIT
ALLZ	сч	ND
	пв	DIGITS(10)
	пб	EXIT
*     append the point to R
POINT	сч	R
	сда	64-8
	или	DOT
	зп	R
	пб	(9)
*     IBCD: M10 = address of N, M14 = of RES
INTEG	уим	14
	уим	10
	сч	TBLANK
	зп	R
	счрж	'77'
	зп	MODE
	ржа	3
	сч	SIX
	зп	WIDTH
	сч	(10)
	зп	ND
	сл
	по	IPLUS
	сч	FIVE
	зп	WIDTH
	сч	R
	сда	64-8
	или	MINUS
	зп	R
IPLUS	сч	ND
	знак	ND
	пв	SCALE(11)
	счи	12
	вчоб	WIDTH
	пе	STARS
	пино	IDIG(12)
	уиа	1(10)
	пв	NUL(9)
	пб	EXIT
IDIG	счи	12
	пв	DIGITS(10)
	пб	EXIT
*     append M10 characters "0" to R
NUL	сч	R
NUL1	пио	NUL9(10)
	сда	64-8
	или	CHAR0
	пб	NULN
NUL9	зп	R
	пб	(9)
*     append A digits of X to R
DIGITS	уи	9
	сч	EPS
	сл	EXPZ
	слц	EIGHT
	зп	EPS
DIG1	пио	DIG9(9)
	сч	EPS
	умн	TEN	next digit
	уи	11
	слиа	'60'(11)
	счмр	'100'	the rest of the number
	зп	EPS
	пб	DIGN
DIG2	сч	R	put the digit into R
	сда	64-8
	зп	R
	счи	11
	или	R
	зп	R
	пб	DIG1
DIG9	пб	(10)
*     scale X below 1; M12 = its decimal exponent
SCALE	ржа
	сл
	зп	EPS
	и	MANT
	по	ZERO
	сч	EPS
	и	EXPM
	пе	BIG
ZERO	счи
	зп	X
	уи	12
	зп	EPS
	ржа	3
	пб	(11)
BIG	уиа	(12)
	сч	EPS
	слпа	64-1
	по	DOWN
	пб	UPN
UP	слиа	1(12)
	зп	EPS+1
	умн	RTEN
	пе	UP
	сч	EPS+1
	пб	SCALED
DOWN	слиа	1(12)
	умн	TENTHR
	по	DOWN
SCALED	слпа	64+1
	зп	EPS
	ржа	3
	пб	(11)
*     the number does not fit
STARS	сч	TSTARS
	зп	R
	пб	EXIT
*     ends of the loops
POWN	слиа	-1(9)
	пб	POW1
NULN	слиа	-1(10)
	пб	NUL1
DIGN	слиа	-1(9)
	пб	DIG2
UPN	уиа	-1(9)
	пб	UP
FRACN	слиа	-1(10)
	пб	ZEROS
TSTARS	конд	д'    **'
TBLANK	конд	д'      '
LIMIT	конд	в'7757777777777777'
R	пам	1	the result
MODE	пам	1	saved mode of the arithmetic
X	пам	1
WIDTH	пам	1	places for digits
ND	пам	1	digits after the point
EPS	пам	2
TEN	конд	в'4000000000000012'
TENTHR	конд	в'3654631463146317'	a little more than 0.1
FIVE	конд	в'5'
FOUR	конд	в'4'
MINUS	конд	д'-'
MANT	конд	в'37777777777777'
ONE	конд	в'4010000000000000'
TENTH	конд	е'0.1'
RONE	конд	е'1.0'
IONE	конд	в'1'
DOT	конд	д'.'
SIX	конд	в'6'
CHAR0	конд	д'0'
EXPZ	конд	в'4000000000000000'
EIGHT	конд	в'10'
EXPM	конд	в'7740000000000000'
RTEN	конд	е'10.0'
	финиш
