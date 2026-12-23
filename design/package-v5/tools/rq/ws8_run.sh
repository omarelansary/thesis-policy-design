#!/bin/bash
# WS8 orchestrator for one model (AUTH-093): predictor tests -> source sessions -> memory files -> test arms. Resumable; every request goes through run_drive.py and the harness gate.
# usage: ws8_run.sh dsflash|gptoss|glmflash [wronglist]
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
online() { # ScaDS needs the university VPN: wait for the route (no key, no model request) instead of burning rounds
  curl -s -o /dev/null -m 10 https://llm.scads.ai/v1/models && return 0
  say "ScaDS not reachable (VPN?), waiting"; until curl -s -o /dev/null -m 10 https://llm.scads.ai/v1/models; do sleep 60; done; say "ScaDS reachable again"
}
phase() { # kind
  local try=1 idle=0 last=-1       # only rounds that finish a task count towards the 15; a model that is down (HTTP 503, 429) is retried after 5, 20, then 60 min for about 24 h (run_drive allows 30 attempts per unit)
  while [ $try -le 15 ]; do
    online
    A=$(left $W/plans/ws8-$M-train-$1.json); B=$(left $W/plans/ws8-$M-dev-$1.json); say "$1: tasks left train $A dev $B (round $try)"
    [ "$A" = 0 ] && [ "$B" = 0 ] && return 0
    if [ $((A+B)) = "$last" ]; then idle=$((idle+1)); [ $idle -gt 28 ] && break; say "no task finished in the last round (model down?), waiting ($idle)"; sleep $((idle<4 ? 300 : idle<8 ? 1200 : 3600)); else try=$((try+1)); idle=0; fi; last=$((A+B))
    for f in "$PH"/STOP-*; do [ -e "$f" ] && { sleep 150; mv "$f" "$PH/cleared-$(date -u +%Y%m%dT%H%M%SZ)-$(basename "$f")"; }; done
    python3 -I $P/tools/rq/run_drive.py run $W/plans/ws8-$M-train-$1.json --models $M >> $L/drive-$M-train.log 2>&1 &
    a=$!; python3 -I $P/tools/rq/run_drive.py run $W/plans/ws8-$M-dev-$1.json --models $M >> $L/drive-$M-dev.log 2>&1 & b=$!
    wait $a $b
  done
  say "$1 not complete, giving up"; return 1
}
say "waiting for the predictor tests"; while pgrep -f "ws8_memory.py screen $M" >/dev/null; do sleep 10; done; sleep 5; while pgrep -f "ws8_memory.py screen $M" >/dev/null; do sleep 10; done
if [ -n "${2:-}" ]; then phase "$2" || exit 4; say "done"; exit 0; fi      # one extra test only, e.g. wronglist (amendment 2)
phase source || exit 2
if [ -s $L/mem-$M.sha256 ] && sha256sum --status -c $L/mem-$M.sha256; then say "memory files unchanged, kept (a resume must not redraw the notes)"
else
(cd $P && python3 -I tools/rq/ws8_memory.py build $M && python3 -I tools/rq/ws8_memory.py notes $M) > $L/build-$M.log 2>&1 || { say "building the memory failed"; tail -5 $L/build-$M.log; exit 3; }
sha256sum $W/plans/mem-$M-*.json > $L/mem-$M.sha256; say "memory built"
fi
phase test || exit 4
say "done"
