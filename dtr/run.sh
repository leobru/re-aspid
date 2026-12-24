#!/bin/sh
# run.sh TAG VOL ZONE NAME... : DTRAN every module of personal library VOL:ZONE
# (logical zone, octal) into TAG/NAME.asm; scratch volume 80 is overwritten
tag=$1 vol=$2 zone=$3; shift 3
COSY2TXT=${COSY2TXT:-cosy2txt}     # from monitor80-re/tools
mkdir -p $tag
for n in "$@"; do
    f=$(echo "$n" | tr '*/' '%-')
    cat > job.b6 <<EOF
ШИФР 419999 зс5^
tap 60($vol)^
dis 67(80-wr)^
ЕЕВ1А3
*name
*perso:60$zone
*libra:2
*call dtran($n)
*edit
*r:1
*w:67
*ee
*end file
\`\`\`\`\`\`
ЕКОНЕЦ
EOF
    timeout 60 dispak job.b6 > "$tag/$f.lst" 2>&1
    besmtool dump 80 --length=32 --to-file=/dev/stdout 2>/dev/null | $COSY2TXT > "$tag/$f.asm"
done
rm -f job.b6
