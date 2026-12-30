#!/bin/bash
set -u
BASE=<tmp>/pqr-f5-check
inner_code=<tmp>/pqr-audit-p2-20261228/inner_code.py
scan() {
  echo "-- outer scan of processes running inner_code.py --"
  for p in /proc/[0-9]*; do
    pid=${p#/proc/}
    cmd=$(tr '\0' ' ' < "$p/cmdline" 2>/dev/null || true)
    case "$cmd" in
      *inner_code.py*)
        echo "pid=$pid comm=$(cat "$p/comm" 2>/dev/null) ns/user=$(readlink "$p/ns/user" 2>/dev/null) ns/pid=$(readlink "$p/ns/pid" 2>/dev/null)"
        echo "   uid_line=$(grep '^Uid:' "$p/status" 2>/dev/null)"
        echo "   uid_map_outer_view=$(tr '\n' ';' < "$p/uid_map" 2>/dev/null)"
        echo "   gid_map_outer_view=$(tr '\n' ';' < "$p/gid_map" 2>/dev/null)"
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
echo "bwrap exit=$?"
echo "===== ROOT CALLER (uid 0) ====="
bwrap --unshare-user --cap-drop ALL --die-with-parent --new-session --clearenv \
  --ro-bind / / --dev /dev --proc /proc \
  --bind "$BASE/work" "$BASE/work" --ro-bind "$BASE/trusted" "$BASE/trusted" \
  --unshare-net --unshare-pid --unshare-ipc --unshare-uts --chdir "$BASE/work" \
  -- /usr/bin/python3 -I "$inner_code" &
bg=$!
sleep 1.5
scan
wait $bg
echo "bwrap exit=$?"
