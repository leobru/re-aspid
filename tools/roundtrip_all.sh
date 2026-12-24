#!/bin/sh
# Round trip of every recovered Fortran module (see notes/fortran-roundtrip.md).
# Variant A and ДИMИП (B): *OPTIM. Library 22 (C): PRINT without *OPTIM, its
# reference listing comes from another DTRAN, so constants are compared as words.
cd "$(dirname "$0")/.." || exit 1
C=${LIB22:-${OS_DUBNA:?checkout of os-dubna}/besml22/dtran}; bad=0; export MAX=0
for f in fortran/*.f; do tools/roundtrip.sh "$(basename "$f" .f)" || bad=$((bad+1)); done
for n in GETCH PRINT ASWRIT; do
  CONST=1 PRE= REF=$C/$(echo $n | tr A-Z a-z).asm tools/roundtrip.sh $n fortran/lib22/$n.f || bad=$((bad+1))
done
echo "not matched: $bad"; [ $bad = 0 ]
