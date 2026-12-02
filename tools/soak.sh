#!/bin/bash
# One-hour soak of the examples in windows under one display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" tools/soak.sh
# Samples each game's RSS (kB) about once a minute into out/soak/rss.csv.
# SOAK_MINUTES=5 for a short check; GE=path/to/gay-engine for an uninstalled build.
cd "$(dirname "$0")/.."
D=${SOAK_DIR:-out/soak}; rm -rf $D; mkdir -p $D
GE=${GE:-gay-engine}
declare -A PID
for g in sprout foundry nightglow gloamwell thornwake bramblekeep; do
  $GE run $g > $D/$g.log 2>&1 & PID[$g]=$!
  sleep 4
done
win() { xdotool search --name "$1" | head -1; }
key() { W=$(win "$1"); [ -n "$W" ] && xdotool windowfocus --sync $W 2>/dev/null; shift; xdotool key "$@"; }
# Start each: Sprout play level 1; Foundry new factory + stress; Nightglow watch; Gloamwell delve;
# Thornwake watch (its autopilot starts a new run whenever one ends); Bramblekeep watch the
# gardener on the meadow (Return on the results picks Again).
key Sprout Return; sleep 1; key Sprout Return
key Foundry Return; sleep 1; key Foundry b
key Nightglow Down; sleep 0.5; key Nightglow Return
key Gloamwell Return
key Thornwake Down; sleep 0.5; key Thornwake Down; sleep 0.5; key Thornwake Return
key Bramblekeep Down; sleep 0.5; key Bramblekeep Down; sleep 0.5; key Bramblekeep Return
echo "minute,sprout,foundry,nightglow,gloamwell,thornwake,bramblekeep" > $D/rss.csv
for m in $(seq 0 ${SOAK_MINUTES:-60}); do
  row="$m"
  for g in sprout foundry nightglow gloamwell thornwake bramblekeep; do
    r=$(awk '/VmRSS/{print $2}' /proc/${PID[$g]}/status 2>/dev/null); row="$row,${r:-dead}"
  done
  echo "$row" >> $D/rss.csv
  # keep things going: Sprout walks right a bit, Nightglow/Gloamwell/Bramblekeep restart after a run ends
  key Sprout --delay 0 Right Right space
  key Nightglow Return
  key Gloamwell Return
  key Bramblekeep Return
  for i in 1 2; do sleep 25; key Gloamwell --delay 0 Right Down space; done
  sleep 8
done
for g in sprout foundry nightglow gloamwell thornwake bramblekeep; do kill ${PID[$g]} 2>/dev/null; done
wait
echo done >> $D/rss.csv
