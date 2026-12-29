. /tmp/claude-1000/s/381466899023/scratchpad/ex/env.sh
o=$(timeout 40 $X call "$@" 2>&1); i=$(grep -oE "exec_[0-9a-f-]+" <<<"$o" | head -1)
if grep -q "Execution paused" <<<"$o"; then timeout 60 $X resume --execution-id $i --base-url http://localhost:4811 --action accept --content '{}' 2>&1; else echo "$o"; fi
