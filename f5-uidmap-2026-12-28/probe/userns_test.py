import os, sys, ctypes, time

libc = ctypes.CDLL(None, use_errno=True)
CLONE_NEWUSER = 0x10000000


def write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def show(label):
    print("%s: uid=%d euid=%d" % (label, os.getuid(), os.geteuid()))
    for p in ("/proc/self/uid_map", "/proc/self/gid_map"):
        print("%s: %s=%s" % (label, p, " ".join(open(p).read().split())))


mode = sys.argv[1]

if mode == "single":
    rc = libc.unshare(CLONE_NEWUSER)
    if rc != 0:
        err = ctypes.get_errno()
        print("unshare failed errno=%d" % err)
        sys.exit(1)
    write("/proc/self/setgroups", "deny")
    write("/proc/self/uid_map", "1000 1000 1\n")
    write("/proc/self/gid_map", "1000 1000 1\n")
    show("single inside (map written 1000 1000 1)")
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(str(os.getpid()))
        time.sleep(3)

elif mode == "nested":
    if libc.unshare(CLONE_NEWUSER) != 0:
        print("outer unshare failed errno=%d" % ctypes.get_errno()); sys.exit(1)
    write("/proc/self/setgroups", "deny")
    write("/proc/self/uid_map", "0 1000 1\n")
    write("/proc/self/gid_map", "0 1000 1\n")
    show("P inside (map written 0 1000 1)")
    if libc.unshare(CLONE_NEWUSER) != 0:
        print("inner unshare failed errno=%d" % ctypes.get_errno()); sys.exit(1)
    write("/proc/self/setgroups", "deny")
    write("/proc/self/uid_map", "1000 0 1\n")
    write("/proc/self/gid_map", "1000 0 1\n")
    show("C inside (map written 1000 0 1 in P)")
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(str(os.getpid()))
        time.sleep(3)

elif mode == "bwrap_like":
    if libc.unshare(CLONE_NEWUSER) != 0:
        print("outer unshare failed errno=%d" % ctypes.get_errno()); sys.exit(1)
    write("/proc/self/setgroups", "deny")
    write("/proc/self/uid_map", "0 1000 1\n")
    write("/proc/self/gid_map", "0 1000 1\n")
    show("P inside (0 1000 1)")
    if libc.unshare(CLONE_NEWUSER) != 0:
        print("inner unshare failed errno=%d" % ctypes.get_errno()); sys.exit(1)
    write("/proc/self/setgroups", "deny")
    write("/proc/self/uid_map", "1000 0 1\n")
    write("/proc/self/gid_map", "1000 0 1\n")
    show("C inside (1000 0 1 in P)")
