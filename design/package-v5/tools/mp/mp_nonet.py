"""Pilot P: refuse every non-loopback network connection in offline modes (AUTH-082 hard rule 1: no network call during the build).
The harness copy calls `block_network()` right after argument parsing when `--mock` or `--dry-run` is given, before AppWorld or any HTTP client is
imported, so a mock run cannot reach a model API even by mistake. Loopback and UNIX sockets stay allowed (AppWorld works locally)."""
import socket
import sys

sys.dont_write_bytecode = True


class NetworkBlocked(RuntimeError):
    """An offline run tried to open a network connection."""


_LOCAL = ("localhost", "127.0.0.1", "::1", "")
_orig = {}


def _is_local(addr):
    if isinstance(addr, (bytes, str)):          # AF_UNIX path
        return True
    host = addr[0] if isinstance(addr, tuple) and addr else None
    return host in _LOCAL or (isinstance(host, str) and host.startswith("127."))


def block_network():
    """Idempotent. After this call, connecting to a non-loopback address or resolving a non-local name raises NetworkBlocked."""
    if _orig:
        return
    _orig.update(connect=socket.socket.connect, connect_ex=socket.socket.connect_ex, getaddrinfo=socket.getaddrinfo)

    def connect(self, addr):
        if not _is_local(addr):
            raise NetworkBlocked(f"offline run: connection to {addr[0] if isinstance(addr, tuple) else addr!r} refused")
        return _orig["connect"](self, addr)

    def connect_ex(self, addr):
        if not _is_local(addr):
            raise NetworkBlocked(f"offline run: connection to {addr[0] if isinstance(addr, tuple) else addr!r} refused")
        return _orig["connect_ex"](self, addr)

    def getaddrinfo(host, *a, **kw):
        if host not in _LOCAL and not (isinstance(host, str) and host.startswith("127.")):
            raise NetworkBlocked(f"offline run: name resolution of {host!r} refused")
        return _orig["getaddrinfo"](host, *a, **kw)

    socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo = connect, connect_ex, getaddrinfo


def unblock_network():
    """For tests only."""
    if _orig:
        socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo = _orig["connect"], _orig["connect_ex"], _orig["getaddrinfo"]
        _orig.clear()
