#!/bin/bash
# WS8 orchestrator for one model (AUTH-093): predictor tests -> source sessions -> memory files -> test arms. Resumable; every request goes through run_drive.py and the harness gate.
# usage: ws8_run.sh dsflash|gptoss
set -u
M=$1; cd /home/omar/Documents/thesis-policy-design || exit 1
P=design/package-v5; W=$P/inputs/rq/ws8; L=$W/live; PH=$L/phase-$M; mkdir -p "$PH"
say() { echo "$(date -u +%FT%TZ) [$M] $*"; }
left() { python3 -I - "$1" <<'PY'
import json,sys; sys.path.insert(0,'design/package-v5/tools/rq')
import run_drive as R
p=R.load_plan(sys.argv[1]); m=list(p["models"])[0]; print(sum(len(set(u["ids"])-R.done_all(p,u["tag"])) for u in R.units(p,m)))
PY
}
phase() { # kind
  for try in $(seq 1 15); do
    A=$(left $W/plans/ws8-$M-train-$1.json); B=$(left $W/plans/ws8-$M-dev-$1.json); say "$1: tasks left train $A dev $B (round $try)"
    [ "$A" = 0 ] && [ "$B" = 0 ] && return 0
    for f in "$PH"/STOP-*; do [ -e "$f" ] && { sleep 150; mv "$f" "$PH/cleared-$(date -u +%Y%m%dT%H%M%SZ)-$(basename "$f")"; }; done
    python3 -I $P/tools/rq/run_drive.py run $W/plans/ws8-$M-train-$1.json --models $M >> $L/drive-$M-train.log 2>&1 &
    a=$!; python3 -I $P/tools/rq/run_drive.py run $W/plans/ws8-$M-dev-$1.json --models $M >> $L/drive-$M-dev.log 2>&1 & b=$!
    wait $a $b
  done
  say "$1 not complete after 15 rounds"; return 1
}
say "waiting for the predictor tests"; while pgrep -f "ws8_memory.py screen $M" >/dev/null; do sleep 10; done; sleep 5; while pgrep -f "ws8_memory.py screen $M" >/dev/null; do sleep 10; done
phase source || exit 2
if [ -s $L/mem-$M.sha256 ] && sha256sum --status -c $L/mem-$M.sha256; then say "memory files unchanged, kept (a resume must not redraw the notes)"
else
(cd $P && python3 -I tools/rq/ws8_memory.py build $M && python3 -I tools/rq/ws8_memory.py notes $M) > $L/build-$M.log 2>&1 || { say "building the memory failed"; tail -5 $L/build-$M.log; exit 3; }
sha256sum $W/plans/mem-$M-*.json > $L/mem-$M.sha256; say "memory built"
fi
phase test || exit 4
say "done"
