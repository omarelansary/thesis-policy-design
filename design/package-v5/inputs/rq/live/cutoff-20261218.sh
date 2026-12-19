#!/bin/bash
# Lead, 2026-12-17: clean stop of the phase B held-out runs before the university API (TUD:AI / ScaDS) becomes reachable only from
# inside the TU Dresden network at 2026-12-18 12:00 CET = 11:00 UTC (announcement relayed by the human, INT-T-157). Stops, in order:
# the watchdog (no restarts), the drivers (no new units), then the harness processes. Interrupted tasks have no finished record and
# are not done (process stop, PROTOCOL-DRAFT 5.2); the frozen prefix rule applies to any model that did not finish.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live; LOG=$L/cutoff-20261218.log
CUT=$(date -u -d '2026-12-18T10:45:00Z' +%s)
echo "$(date -u +%FT%TZ) armed; cutoff 2026-12-18T10:45:00Z" >> $LOG
while [ $(date -u +%s) -lt $CUT ]; do sleep 30; done
echo "$(date -u +%FT%TZ) cutoff reached" >> $LOG
for pat in '^python3 -I design/package-v5/tools/rq/auto_resume.py ' '^python3 -I design/package-v5/tools/rq/run_drive.py run .*heldout-' '^/home/omar/r3-work/venv/bin/python .*v5_policy.py'; do
  p=$(pgrep -f "$pat" | tr '\n' ' '); echo "$(date -u +%FT%TZ) stop [$pat]: ${p:-none}" >> $LOG
  [ -n "$p" ] && kill $p; sleep 5
done
sleep 20
left=$(pgrep -f '^/home/omar/r3-work/venv/bin/python .*v5_policy.py' | tr '\n' ' '); [ -n "$left" ] && kill -9 $left
echo "$(date -u +%FT%TZ) done; harness processes left: $(pgrep -fc '^/home/omar/r3-work/venv/bin/python .*v5_policy.py')" >> $LOG
