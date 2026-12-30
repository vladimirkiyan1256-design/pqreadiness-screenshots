#!/bin/bash
set -u
BASE=<tmp>/pqr-f5-check
inner_code=<tmp>/pqr-audit-p2-20261228/inner_code.py
scan() {
  echo "-- process table during run (pid ppid comm uid ns/user uid_map_outer_view) --"
  for p in /proc/[0-9]*; do
    pid=${p#/proc/}
    comm=$(cat "$p/comm" 2>/dev/null || true)
    case "$comm" in
      bwrap|python3|sudo)
        ppid=$(awk '/^PPid:/{print $2}' "$p/status" 2>/dev/null)
        uid=$(awk '/^Uid:/{print $2}' "$p/status" 2>/dev/null)
        ns=$(readlink "$p/ns/user" 2>/dev/null)
        map=$(tr '\n' ';' < "$p/uid_map" 2>/dev/null)
        caps=$(awk '/^CapEff:/{print $2}' "$p/status" 2>/dev/null)
        echo "$pid $ppid $comm uid=$uid caps=$caps ns=$ns map=$map"
        ;;
    esac
  done
}
echo "===== NON-ROOT CALLER (uid 1000) ====="
sudo -n -u user bwrap --unshare-user --cap-drop ALL --die-with-parent --new-session --clearenv \
  --ro-bind / / --dev /dev --proc /proc \
  --bind "$BASE/work" "$BASE/work" --ro-bind "$BASE/trusted" "$BASE/trusted" \
  --unshare-net --unshare-pid --unshare-ipc --unshare-uts --chdir "$BASE/work" \
  -- /usr/bin/python3 -I "$inner_code" &
bg=$!
sleep 1.5
scan
wait $bg
