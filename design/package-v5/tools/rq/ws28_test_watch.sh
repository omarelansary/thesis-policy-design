#!/bin/bash
# WS28, the real Executor on the second test: starts the runs of the given models and watches the memory. One program needs up to 730 MB; 8 at most, and about 190 MB for each Executor.
# ws28_test_watch.sh trial|run MODEL...   If less than 900 MB are available, the last model started here is stopped (only processes started by this script); finished tasks stay saved and the run can be resumed.
cd /home/omar/Documents/thesis-policy-design || exit 1
A=$1; shift; L=design/package-v5/inputs/rq/ws28/test/live; declare -A P
for m in "$@"; do setsid python3 -I design/package-v5/tools/rq/ws28_test.py "$A" "$m" >> "$L/test-$A-$m.log" 2>&1 & P[$m]=$!; O+=("$m"); sleep 8; done
while :; do
  n=0; for m in "${O[@]}"; do kill -0 "${P[$m]}" 2>/dev/null && n=$((n+1)) && last=$m; done
  [ $n = 0 ] && break
  a=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo); echo "$(date -u +%FT%TZ) available ${a} MB, models running $n" >> "$L/memory-test.log"
  if [ "$a" -lt 900 ]; then echo "$(date -u +%FT%TZ) LOW MEMORY: stopped $last" | tee -a "$L/memory-test.log"; kill -TERM -- "-${P[$last]}"; sleep 20; fi
  sleep 10
done
for m in "${O[@]}"; do tail -n 1 "$L/test-$A-$m.log"; done
