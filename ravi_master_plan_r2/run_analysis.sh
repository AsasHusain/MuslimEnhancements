#!/bin/bash
# Analysis chain after data download. Run from the folder that holds data/ and r2/. PY can point to another interpreter.
set -e; PY=${PY:-venv/bin/python}; step(){ echo "== $1"; $PY r2/src/$1.py > r2/qa/log_$1.txt 2>&1 || { tail -20 r2/qa/log_$1.txt; exit 1; }; }
if [ "$1" = all ]; then step flood_v2; step buildings & step planform & step suitability & wait; step network; fi
step plan_r2; step transit_rank; step scenarios
(step access)& a=$!; (step habitat)& b=$!; (step engineering)& c=$!; wait $a; wait $b; wait $c
step finance; step models; step audit_models; tail -1 r2/qa/log_audit_models.txt
