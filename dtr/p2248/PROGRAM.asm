 PROGRAM:,NAME,DTRAN  /01.06.84/
 WBEGIN:,SUBP,
 ASPID:,SUBP,
 PRINT8:,SUBP,
 STOPS:,SUBP,
 RETS:,SUBP,
 ,ITA,13
 ,ATX,RETS
 13,VTM,STOPS
 14,VTM,*0006B.=57 0000
 ,ITA,13
 ,ITS,14
 13,VJM,WBEGIN
 ,ATI,13
 ,UJ,ASPID
C===========================================
 PRINT80:,ENTRY,
C===========================================
 ,UJ,PRINT8
 *0006B:,LOG,57 0000
 ,END,
