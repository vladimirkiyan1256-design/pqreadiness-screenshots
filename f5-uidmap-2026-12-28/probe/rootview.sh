#!/bin/bash
set -u
# run as root: prepare root-owned trusted dir and user-owned workdir
BASE=<tmp>/pqr-f5-check
rm -rf "$BASE"
mkdir -p "$BASE/work" "$BASE/trusted"
chown 1000:1000 "$BASE/work"
chmod 755 "$BASE/work"
printf 'work\n' > "$BASE/work/probe.txt"; chown 1000:1000 "$BASE/work/probe.txt"; chmod 644 "$BASE/work/probe.txt"
printf 'trusted-root-0644\n' > "$BASE/trusted/trusted.txt"; chmod 644 "$BASE/trusted/trusted.txt"
printf 'secret-root-0600\n' > "$BASE/trusted/secret.txt"; chmod 600 "$BASE/trusted/secret.txt"
chmod 755 "$BASE/trusted"; chown root:root "$BASE" "$BASE/trusted" "$BASE/trusted/trusted.txt" "$BASE/trusted/secret.txt"
chmod 755 "$BASE"
echo "== outer before: BASE=$BASE =="
ls -ln "$BASE" "$BASE/work" "$BASE/trusted"
cat > <tmp>/pqr-audit-p2-20261228/inner_code.py <<'INNER'
import os, time
print("inside: uid=%d gid=%d" % (os.getuid(), os.getgid()))
print("inside: uid_map=" + " ".join(open("/proc/self/uid_map").read().split()))
print("inside: gid_map=" + " ".join(open("/proc/self/gid_map").read().split()))
print("inside: ns/user=" + os.readlink("/proc/self/ns/user"))
print("inside: uid_line=" + " ".join([l.split(":",1)[1].strip() for l in open("/proc/self/status") if l.startswith("Uid:")]))
print("inside: caps=" + ",".join(l.split(":")[0]+":"+l.split(":",1)[1].strip() for l in open("/proc/self/status") if l.split(":")[0] in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb","NoNewPrivs")))
for p in ("<tmp>/pqr-f5-check/work", "<tmp>/pqr-f5-check/work/probe.txt", "<tmp>/pqr-f5-check/trusted", "<tmp>/pqr-f5-check/trusted/trusted.txt", "<tmp>/pqr-f5-check/trusted/secret.txt", "/etc/hostname"):
    try:
        st = os.lstat(p); print("inside stat %s: uid=%d gid=%d mode=%o" % (p, st.st_uid, st.st_gid, st.st_mode & 0o7777))
    except OSError as e:
        print("inside stat %s: ERR %s" % (p, e))
for p in ("<tmp>/pqr-f5-check/trusted/trusted.txt", "<tmp>/pqr-f5-check/trusted/secret.txt"):
    try:
        print("inside read %s: %r" % (p, open(p).read().strip()))
    except OSError as e:
        print("inside read %s: ERR %s" % (p, e))
try:
    open("<tmp>/pqr-f5-check/trusted/new.txt","w").write("x"); print("inside write trusted: OK (UNEXPECTED)")
except OSError as e:
    print("inside write trusted: ERR errno=%d %s" % (e.errno, e))
try:
    open("<tmp>/pqr-f5-check/work/created.txt","w").write("x"); st = os.stat("<tmp>/pqr-f5-check/work/created.txt")
    print("inside write work: OK uid=%d gid=%d" % (st.st_uid, st.st_gid))
except OSError as e:
    print("inside write work: ERR errno=%d %s" % (e.errno, e))
time.sleep(5)
INNER
chmod 644 <tmp>/pqr-audit-p2-20261228/inner_code.py
run_bwrap() {
  local caller="$1" prefix="$2"
  echo "===== $caller ====="
  $prefix bwrap --unshare-user --cap-drop ALL --die-with-parent --new-session --clearenv \
    --ro-bind / / --dev /dev --proc /proc \
    --bind "$BASE/work" "$BASE/work" --ro-bind "$BASE/trusted" "$BASE/trusted" \
    --unshare-net --unshare-pid --unshare-ipc --unshare-uts --chdir "$BASE/work" \
    -- /usr/bin/python3 -I <tmp>/pqr-audit-p2-20261228/inner_code.py &
  local bg=$!
  local hp=""
  for i in $(seq 1 40); do
    hp=$(pgrep -f "inner_code.py" | head -1 || true)
    [ -n "$hp" ] && break
    sleep 0.1
  done
  echo "host pid of sandboxed python: ${hp:-NOT FOUND}"
  if [ -n "$hp" ] && [ -d "/proc/$hp" ]; then
    echo "outer: comm=$(cat /proc/$hp/comm)"
    echo "outer: /proc/$hp/uid_map = $(tr '\n' ';' < /proc/$hp/uid_map)"
    echo "outer: /proc/$hp/gid_map = $(tr '\n' ';' < /proc/$hp/gid_map)"
    echo "outer: /proc/$hp/uid_line = $(grep '^Uid:' /proc/$hp/status)"
    echo "outer: /proc/$hp/ns/user = $(readlink /proc/$hp/ns/user)"
    echo "outer: /proc/$hp/status caps: $(grep -E '^(CapEff|CapPrm|CapBnd|NoNewPrivs):' /proc/$hp/status | tr '\n' ' ')"
  fi
  wait $bg
  echo "bwrap exit=$?"
}
run_bwrap "NON-ROOT CALLER (uid 1000)" "sudo -n -u user"
run_bwrap "ROOT CALLER (uid 0)" ""
echo "== outer after =="
ls -ln "$BASE/work" "$BASE/trusted"
