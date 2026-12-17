#!/bin/bash
# Throwaway probe: summary of a hwut.run output file. $1 tag, $2 file, $3 exit
tag=$1; f=$2
echo "$tag exit=$3 lines=$(wc -l < "$f") ok=$(grep -c '\[OK\]' "$f") fail=$(grep -c '\[FAIL\]' "$f")"
head -12 "$f" | cut -c1-220 | sed "s/^/$tag HEAD /"
grep -E 'REFUSED|Error|Traceback|\[FAIL\]|NOTE' "$f" | cut -c1-220 | sed -E 's/[0-9]+\.[0-9]+ \[sec\]//g' | sort | uniq -c | sort -rn | head -60 | sed "s/^/$tag KIND /"
grep -E '^RESULTS|^DIRECTORIES' "$f" | sed "s/^/$tag /"
tail -8 "$f" | cut -c1-220 | sed "s/^/$tag TAIL /"
