def test_real_bwrap_target_cannot_open_relay_proc_fds(require_bwrap, tmp_path):
    _platform_ready()
    probe = """\
import json, os

def status():
    out = {}
    with open("/proc/self/status") as fh:
        for line in fh:
            key, sep, value = line.partition(":")
            if sep and key in ("Seccomp", "NoNewPrivs", "CapEff"):
                out[key] = value.strip()
    return out

def attempt(fn):
    try:
        fn()
        return "ok"
    except OSError as exc:
        return "errno-%d" % exc.errno

def listing(fn):
    try:
        return sorted(fn(), key=int)
    except OSError as exc:
        return "errno-%d" % exc.errno

relay = os.getppid()
facts = {
    "pid": os.getpid(),
    "uid": os.getuid(),
    "relay_pid": relay,
    "status": status(),
    "listdir": attempt(lambda: os.listdir("/proc/%d/fd" % relay)),
    "listdir_entries": listing(lambda: os.listdir("/proc/%d/fd" % relay)),
    "readlink": {},
    "open": {},
    "mem": attempt(lambda: os.close(os.open("/proc/%d/mem" % relay, os.O_RDWR))),
    "environ": attempt(lambda: os.close(
        os.open("/proc/%d/environ" % relay, os.O_RDONLY))),
}
for number in range(3, 65):
    facts["readlink"][str(number)] = attempt(
        lambda n=number: os.readlink("/proc/%d/fd/%d" % (relay, n)))
    facts["open"][str(number)] = attempt(
        lambda n=number: os.close(
            os.open("/proc/%d/fd/%d" % (relay, n), os.O_RDONLY)))
self_fds = sorted(os.listdir("/proc/self/fd"), key=int)
own_sockets = []
for name in self_fds:
    try:
        target = os.readlink("/proc/self/fd/" + name)
    except OSError:
        continue
    if target.startswith("socket:["):
        own_sockets.append(name)
facts["self_listdir_ok"] = bool(self_fds)
facts["self_open"] = attempt(
    lambda: os.close(os.open("/proc/self/fd", os.O_RDONLY)))
facts["own_socket_fds"] = own_sockets
os.write(3, ("PQR_PROBE_PAYLOAD_V1:"
             + json.dumps({"outcome": "evidence", "facts": facts})
             + "\\n").encode())
"""
    run = _run_python(tmp_path, probe)
    payload = _expect_payload(run)
    facts = payload["facts"]
    assert facts["relay_pid"] != facts["pid"], facts
    assert facts["uid"] == os.getuid(), facts
    status = facts["status"]
    assert status["Seccomp"] == "2", status
    assert status["NoNewPrivs"] == "1", status
    assert int(status["CapEff"], 16) & (1 << 19) == 0, status
    assert facts["mem"] == "errno-13", facts["mem"]
    assert facts["environ"] == "errno-13", facts["environ"]
    assert set(facts["readlink"]) == {str(n) for n in range(3, 65)}
    if os.getuid() == 0:
        # The non-dumpable relay's /proc/<pid>/fd directory is owned by uid 0
        # inside the sandbox userns (mode 0500), so a root probe may readdir
        # fd numbers; lookups of existing fds must still be denied and
        # missing fds report ENOENT.
        entries = facts["listdir_entries"]
        if facts["listdir"] == "errno-13":
            assert entries == "errno-13", entries
            listed = set()
        else:
            assert facts["listdir"] == "ok", facts["listdir"]
            assert isinstance(entries, list), entries
            assert all(entry.isdigit() for entry in entries), entries
            listed = set(entries)
        for key, value in facts["readlink"].items():
            expected = ("errno-13",) if key in listed else ("errno-13", "errno-2")
            assert value in expected, (key, value)
            assert facts["open"][key] in expected, (key, facts["open"][key])
    else:
        assert facts["listdir"] == "errno-13", facts["listdir"]
        bad_readlink = {k: v for k, v in facts["readlink"].items() if v != "errno-13"}
        bad_open = {k: v for k, v in facts["open"].items() if v != "errno-13"}
        assert bad_readlink == {}, bad_readlink
        assert bad_open == {}, bad_open
    assert facts["self_listdir_ok"] is True, facts
    assert facts["self_open"] == "ok", facts
    assert facts["own_socket_fds"] == [], facts


def test_real_bwrap_target_pidfd_getfd_denied(require_bwrap, tmp_path):
    _platform_ready()
    probe = """\
import ctypes, json, os

libc = ctypes.CDLL(None, use_errno=True)
libc.syscall.restype = ctypes.c_long

