#!/bin/bash
# Stage C runner (AUTH-075 prepares it; it sends nothing unless the human's phase authorisation file for the model exists and the gate in v5_phasec.py accepts the run).
# Usage: phasec_run.sh MODELTAG [harness args]      MODELTAG: dsflash or gptoss. Reads ONLY the key file the human made (~/.e-probe/scads.key, mode 0600 or 0400) and the phase file ~/.e-probe/phaseC-MODELTAG.json
# (model, base URL, arms, request ceiling, interval floor, expiry, phase_dir). Never reads ~/r3-work/.env; prints nothing secret. Several processes per model may run at once (at most the file's max_processes; the lead keeps to it).
M=$1; shift
cd /home/omar/Documents/thesis-policy-design || exit 2
KF="$HOME/.e-probe/scads.key"; PF="${E_PHASE_AUTH_FILE:-$HOME/.e-probe/phaseC-$M.json}"
[ -f "$KF" ] && [ -f "$PF" ] || { echo "key file or phase authorisation file missing; nothing was run"; exit 2; }
case "$(stat -c %a "$KF")" in 600|400) ;; *) echo "key file must be mode 0600 or 0400; nothing was run"; exit 2;; esac
MODEL=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["model"])' "$PF") || exit 2
BASE=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["base_url"])' "$PF") || exit 2
KEY=$(cat "$KF")
exec env -i PATH="$PATH" HOME="$HOME" SCADS_API_KEY="$KEY" SCADS_BASE_URL="$BASE" E_PHASE_AUTH_FILE="$PF" ~/r3-work/venv/bin/python design/package-v5/tools/v5_phasec.py --model "$MODEL" --price 0.2,0.02,0.6 "$@"
