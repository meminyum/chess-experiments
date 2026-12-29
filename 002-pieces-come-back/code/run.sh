#!/bin/sh
# Plays all games with 7 engines at a time: code/run.sh DIR [GAMES]. Writes DIR/RULE/games.jsonl
set -e
HERE=$(cd "$(dirname "$0")" && pwd); OUT=${1:?folder for the results}; N=${2:-1000}; S=7; PY=${PYTHON:-python3}
for rule in undead normal normal-history; do
  mkdir -p "$OUT/$rule"; pids=
  for i in 0 1 2 3 4 5 6; do "$PY" "$HERE/match.py" $rule $i $S "$N" "$OUT/$rule/part-$i.jsonl" & pids="$pids $!"; done
  for p in $pids; do wait "$p" || { echo "$rule: a part FAILED"; exit 1; }; done
  "$PY" -c "import json,sys; print(''.join(sorted((l for f in sys.argv[1:] for l in open(f)), key=lambda l: json.loads(l)['game'])), end='')" "$OUT/$rule"/part-?.jsonl > "$OUT/$rule/games.jsonl"
  rm "$OUT/$rule"/part-?.jsonl
  echo "$rule: $(wc -l < "$OUT/$rule/games.jsonl") games"
done
