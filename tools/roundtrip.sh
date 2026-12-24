#!/bin/sh
# roundtrip.sh NAME [SRC]: compile fortran/NAME.f with *FTN (Fortran-GDR) under
# dubna, detranslate with DTRAN, normalise and compare with the original
# listing. Adapted from re-siprod/tools/siprod_roundtrip.sh.
#   REF   reference listing (default: dtr/p2048/NAME.asm, dtr/p2248/NAME.asm)
#   FTN   translator card (default *ftn)   PRE  cards before it (default *optim: ASPID was optimised)
#   CONST=1 compare LOG/OCT/ISO constants as octal words (see constwords.py)
#   ORIG=1  print the normalised original and new listings side by side
PRE=${PRE-*optim}
here=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
n=$1; src=${2:-$here/fortran/$n.f}
ref=${REF:-$here/dtr/p2048/$n.asm}; [ -f "$ref" ] || ref=$here/dtr/p2248/$n.asm
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
{ printf '*name rt\n*disc:1/local\n*libra:23\n*call setftn:one,long\n'
  [ -n "$PRE" ] && printf '%s\n' "$PRE"
  echo "${FTN:-*ftn}"; grep -v '^C' "$src"
  printf '*call dtran(%s)\n*edit\n*r:1\n*ll\n*ee\n*end file\n' "$n"; } > "$w/job"
(cd "$w" && timeout 60 dubna job > out 2>&1)
sed '/,NAME,/,/,END,/!d' "$w/out" > "$w/new"
grep -aE 'ERROR [0-9]+ IN|WARNING [0-9]+ IN' "$w/out" >&2
[ -s "$w/new" ] || { echo "FAIL $n: no listing" >&2; sed -n '/^\*FTN/I,/^\*CALL DTRAN/Ip' "$w/out" | tail -40 >&2; exit 1; }
# dubna shows Cyrillic look-alikes as Latin; the reference comes via cosy2txt
for x in ref new; do
  [ $x = ref ] && f=$ref || f=$w/new
  python3 "$here/tools/normalize_dtran.py" "$f" | sed 's/ *$//' > "$w/$x.n"
  [ -n "$CONST" ] && python3 "$here/tools/constwords.py" < "$w/$x.n" > "$w/t" && mv "$w/t" "$w/$x.n"
done
[ -n "$ORIG" ] && diff -y -W 90 "$w/ref.n" "$w/new.n"
if cmp -s "$w/ref.n" "$w/new.n"; then echo "MATCH $n"; exit 0; fi
echo "DIFF $n: $(diff "$w/ref.n" "$w/new.n" | grep -c '^[<>]') lines"
[ -n "$ORIG" ] || diff -U3 "$w/ref.n" "$w/new.n" | head -${MAX:-80}
exit 1
