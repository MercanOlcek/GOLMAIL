"""Cache a verified Gmail login in the Linux session keyring."""

import ctypes
import os
from pathlib import Path

SESSION_RING = -3
OWNER_ONLY = 0x003F0000
LIFETIME = 12 * 60 * 60


def terminal_key():
    if not hasattr(os, "getsid") or not os.isatty(0):
        return None
    try:
        sid = os.getsid(0)
        # Field 22 distinguishes new sessions after a process ID is reused.
        start = Path(f"/proc/{sid}/stat").read_text().rsplit(")", 1)[1].split()[19]
        return f"golmail:{os.getuid()}:{sid}:{start}:{os.ttyname(0)}".encode()
    except OSError:
        return None


try:
    keys = ctypes.CDLL("libkeyutils.so.1")
except OSError:
    keys = None


def lookup():
    name = terminal_key()
    if keys and name:
        return keys.keyctl_search(SESSION_RING, b"user", name, 0)
    return -1


def load():
    key = lookup()
    if key > 0:
        buf = ctypes.create_string_buffer(512)
        size = keys.keyctl_read(key, buf, ctypes.c_size_t(len(buf)))
        if 0 < size <= len(buf):
            address, _, password = buf.raw[:size].decode("ascii", "ignore").partition("\n")
            if address and password:
                return address, password
    return "", ""


def save(address, password):
    name = terminal_key()
    if not keys or not name:
        return False
    data = f"{address}\n{password}".encode()
    key = keys.add_key(b"user", name, data, ctypes.c_size_t(len(data)), SESSION_RING)
    if key < 0:
        return False
    if keys.keyctl_setperm(key, OWNER_ONLY) or keys.keyctl_set_timeout(key, LIFETIME):
        keys.keyctl_revoke(key)
        return False
    return True


def clear():
    key = lookup()
    if key > 0:
        keys.keyctl_revoke(key)
