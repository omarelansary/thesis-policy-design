#!/bin/bash
# Where is D4 pass 2? Done cells, tasks done in each, the running process, the last progress lines.
cd /home/omar/Documents/thesis-policy-design || exit 2
L=design/package-v5/inputs/pilot/local; T=design/package-v5/inputs/main/MAIN-TASKS.json
echo "now: $(date -u +%FT%TZ)"; echo "running: $(pgrep -fc 'run_scripts/d4p2_plan.sh') driver, $(pgrep -fc 'v5_pilot_scads_glm.py') harness; stop file: $([ -e $L/D4P2-STOP ] && echo SET || echo not set)"
echo "cells complete: $(ls $L/d4p2-done 2>/dev/null | grep -vc missing) of 9"
for c in 0 1 2; do for a in a1 ps ca; do cell=d4p2-glm-$a-c$c; ids=$(python3 -I -c "import json,sys;print(' '.join(json.load(open('$T'))['chunks'][$c]))"); r=$(python3 -I design/package-v5/tools/d4_state.py $cell $ids); n=$(echo $r | cut -d' ' -f3- | wc -w); tot=$(echo $ids | wc -w); echo "  $cell: $((tot-n)) of $tot tasks done, last attempt: $(k=$(echo $r | cut -d' ' -f1); [ "$k" = interrupted ] && [ $(pgrep -fc 'v5_pilot_scads_glm.py') -gt 0 ] && echo 'in progress' || echo $k), attempts: $(echo $r | cut -d' ' -f2)$([ -e $L/d4p2-done/$cell ] && echo '  [complete]')"; done; done
echo "last progress lines:"; tail -n 4 $L/d4p2.progress 2>/dev/null | cut -c1-190
