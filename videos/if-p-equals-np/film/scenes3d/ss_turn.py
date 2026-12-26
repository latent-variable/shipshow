"""One drawing at a time on a machine: the graphics are shared with everything else on it. The lock belongs to the process
that draws, so the system gives it up when that process ends, however it ends. No Blender is needed to import this."""
import json

try:
    import fcntl
except ImportError:      # Windows: no such lock, so drawings there are not queued
    fcntl = None

_held = []


def take(path):
    """Wait for this machine's turn and keep it until the process ends."""
    f = open(path, "a")
    _held.append(f)
    if not fcntl:
        return
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("SS " + json.dumps({"waiting": True}), flush=True)
        fcntl.flock(f, fcntl.LOCK_EX)
