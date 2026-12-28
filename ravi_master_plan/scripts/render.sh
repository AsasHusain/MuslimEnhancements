#!/bin/bash
# usage: render.sh 01 02 ... ; four processes at a time
cd "$(dirname "$0")/.."; mkdir -p logs pv out
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 't=$(date +%s); venv/bin/python src/sheets.py {} > logs/s{}.log 2>&1 && n=$(ls -t out/*.png | grep -E "Sheet_{}\.|{}_Compre" | head -1) && venv/bin/python src/finish.py $(basename $n .png) >> logs/s{}.log 2>&1 && venv/bin/python src/pv.py {} 2>/dev/null; echo {} $(( $(date +%s)-t ))s; tail -n 2 logs/s{}.log'
