C     FIND HYPHENATION POINTS OF A WORD
      SUBROUTINE HYPHEN
      INTEGER LAST,KEEP
      INTEGER T,HY
      COMMON /ASP1/ K1(5)
      COMMON /ASP2/ K2(429),T(25),HY(8)
      COMMON /ASP3/ K3(20)
      COMMON /ASP4/ K4(1548)
      COMMON /ASP5/ K5(9)
      COMMON /ASP6/ K6(13)
      CALL CHTYPE
      N=T(1)+1
      K=2
      IF(N-4) 90,90,1
    1 J=2
    2 DO 5 I=J,N
      IF(T(I)-2) 10,5,3
    3 IF(T(I)-5) 5,90,4
    4 IF(I-2) 90,5,90
    5 CONTINUE
      GO TO 90
   10 IF(N-I-1) 90,90,11
   11 IF(T(I+2)-5) 12,90,90
   12 IF(T(I+1)-2) 13,20,50
   13 IF(I-3) 17,14,15
   14 IF(T(2)-2) 17,15,17
   15 HY(K)=I-1
      IF(K-8) 16,90,90
   16 K=K+1
   17 I=I+1
      GO TO 10
   20 IF(T(I+2)-2) 21,22,70
   21 L=I+2
      IF(I-2) 42,42,40
   22 I=I+1
   23 M=I+1
      DO 33 L=M,N
      IF(T(L)-2) 24,33,30
   24 IF(L-I-1) 25,25,40
   25 IF(N-L-1) 90,26,27
   26 IF(T(L+1)-2) 90,40,90
   27 IF(T(L+1)-4) 40,90,90
   30 IF(T(L)-7) 31,60,31
   31 IF(N-L-1) 34,34,52
   33 CONTINUE
   34 HY(1)=K-2
      GO TO 90
   40 HY(K)=I-1
      IF(K-8) 41,90,90
   41 K=K+1
   42 I=L
      GO TO 10
   50 IF(T(I+1)-4) 51,52,53
   51 I=I+1
      GO TO 23
   52 HY(1)=-2
      GO TO 90
   53 IF(T(I+1)-6) 52,52,54
   54 I=I+1
      GO TO 61
   60 I=L
   61 HY(K)=-I+1
      IF(K-8) 62,90,90
   62 K=K+1
      J=I+1
      IF(T(J)-2) 63,2,2
   63 J=J+1
      GO TO 2
   70 IF(T(I+2)-4) 52,71,72
   71 I=I+2
      GO TO 23
   72 IF(T(I+2)-6) 74,52,73
   73 I=I+2
      GO TO 61
   74 IF(N-I-3) 52,90,90
   90 HY(1)=K-2
      RETURN
      END
