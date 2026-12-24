"""Mnemonics of BESM-6 instructions: S short (Format 1), L long (Format 2)."""
S = ('ATX STX MOD XTS A+X A-X X-A AMX XTA AAX AEX ARX AVX AOX A/X A*X APX AUX ACX ANX '
     'E+X E-X ASX XTR RTE YTA *32 EXT E+N E-N ASN NTR ATI STI ITA ITS MTJ J+M *46 *47').split()
S += ['*%o' % i for i in range(0o50, 0o100)]
L = '*20 *21 UTC WTC VTM UTM UZA U1A UJ VJM IJ STOP VZM V1M *36 VLM'.split()
