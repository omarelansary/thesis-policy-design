#!/bin/bash
# Lead, 2026-12-18 (INT-T-159): the runs reach the university API only through the human's eduVPN session (from 2026-12-18 11:00 UTC the API
# is reachable only inside the TU Dresden network). A broken tunnel would make the harness record timeouts that count toward missing cells
# (PROTOCOL-DRAFT 5.3), so this guard pauses the runs cleanly (watchdog, drivers, harness; interrupted tasks unfinished, not counted) when
#  (a) the route to llm.scads.ai no longer goes through tun0 (checked every 20 s, two checks in a row), or
#  (b) eduvpn-cli reports less than 20 minutes of validity left (checked every 10 min; the human re-authorizes, the lead resumes).
# It sends no request to the API and reads no key. Log: cutoff-free; live/vpn-guard-20261218.log.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live; LOG=$L/vpn-guard-20261218.log; IP=141.76.14.75
pause(){ echo "$(date -u +%FT%TZ) PAUSE: $1" >> $LOG
  for pat in '^python3 -I design/package-v5/tools/rq/auto_resume.py ' '^python3 -I design/package-v5/tools/rq/run_drive.py run .*heldout-' '^/home/omar/r3-work/venv/bin/python .*v5_policy.py'; do
    p=$(pgrep -f "$pat" | tr '\n' ' '); echo "$(date -u +%FT%TZ) stop [$pat]: ${p:-none}" >> $LOG; [ -n "$p" ] && kill $p; sleep 4; done
  sleep 15; left=$(pgrep -f '^/home/omar/r3-work/venv/bin/python .*v5_policy.py' | tr '\n' ' '); [ -n "$left" ] && kill -9 $left
  echo "$(date -u +%FT%TZ) paused; harness left: $(pgrep -fc '^/home/omar/r3-work/venv/bin/python .*v5_policy.py')" >> $LOG; exit 0; }
valid_s(){ eduvpn-cli status 2>/dev/null | sed -n 's/^Valid for: //p' | python3 -c "
import re,sys; s=sys.stdin.read(); t=0
for n,u in re.findall(r'(\d+)([hms])',s): t+=int(n)*{'h':3600,'m':60,'s':1}[u]
print(t if s.strip() else -1)"; }
echo "$(date -u +%FT%TZ) armed; validity now $(valid_s) s" >> $LOG
bad=0; last=0
while true; do
  if ip route get $IP 2>/dev/null | grep -q " dev tun0 "; then bad=0; else bad=$((bad+1)); fi
  [ $bad -ge 2 ] && pause "route to llm.scads.ai not via tun0 (VPN down)"
  now=$(date +%s)
  if [ $((now-last)) -ge 600 ]; then last=$now; v=$(valid_s); echo "$(date -u +%FT%TZ) validity $v s" >> $LOG
    [ "$v" -ge 0 ] 2>/dev/null && [ "$v" -lt 1200 ] && pause "eduVPN validity below 20 min ($v s); re-authorize, then the lead resumes"; fi
  sleep 20
done
