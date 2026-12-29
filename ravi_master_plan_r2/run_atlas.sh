#!/bin/bash
# Draw every sheet in four parallel groups.
PY=${PY:-venv/bin/python}; mkdir -p r2/atlas; g(){ for n in "$@"; do f=atlas2; case $n in 0*|10|11|12|13|14|15) f=atlas1;; C*) f=atlas_cmp;; esac; $PY r2/src/$f.py ${n#C} > r2/qa/log_sheet_$n.txt 2>&1 || echo "FAILED $n"; done; }
if [ $# -gt 0 ]; then L=("$@"); else L=(MP 25A 25B 25C 22 23 24 21 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 25 26 27 28 29 30 31 32 C1 C2 C3 C4 C5 C6 C7 C8 C9); fi
for k in 0 1 2 3; do S=(); for i in "${!L[@]}"; do [ $((i%4)) = $k ] && S+=("${L[$i]}"); done; g "${S[@]}" & done; wait
