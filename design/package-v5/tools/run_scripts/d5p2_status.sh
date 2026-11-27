#!/bin/bash
# Where is D5? Done cells, tasks done in each, the running process, the last progress lines.
cd /home/omar/Documents/thesis-policy-design || exit 2
L=design/package-v5/inputs/pilot/local; T=${D5_TASKFILE:-design/package-v5/inputs/d5/D5-TASKS.json}
echo "now: $(date -u +%FT%TZ)"; echo "running: $(pgrep -fc 'run_scripts/d5p2_plan.sh') driver, $(pgrep -fc 'v5_pilot_scads_d5.py') harness; stop file: $([ -e $L/D5P2-STOP ] && echo SET || echo not set)"
echo "cells complete: $(ls $L/d5p2-done 2>/dev/null | grep -vc missing) of the cells"
for c in $(seq 0 $(( $(python3 -I -c "import json;print(len(json.load(open('$T'))['chunks']))") -1 ))); do for a in ${D5_ARMS:-a1 ps ca}; do cell=d5p2-ds-$a-c$c; ids=$(python3 -I -c "import json,sys;print(' '.join(json.load(open('$T'))['chunks'][$c]))"); r=$(python3 -I design/package-v5/tools/d5_state.py $cell $ids); n=$(echo $r | cut -d' ' -f3- | wc -w); tot=$(echo $ids | wc -w); echo "  $cell: $((tot-n)) of $tot tasks done, last attempt: $(k=$(echo $r | cut -d' ' -f1); [ "$k" = interrupted ] && [ $(pgrep -fc 'v5_pilot_scads_d5.py') -gt 0 ] && echo 'in progress' || echo $k), attempts: $(echo $r | cut -d' ' -f2)$([ -e $L/d5p2-done/$cell ] && echo '  [complete]')"; done; done
echo "last progress lines:"; tail -n 4 $L/d5p2.progress 2>/dev/null | cut -c1-190
