"""One voice model at a time on a machine: each can take tens of gigabytes, and two at once push everything else out. The
lock belongs to the process, so the system gives it up when that process ends, however it ends (DESIGN D122).

The file is shared with tools outside this repo: ~/.cache/voice.lock (VOICE_LOCK_FILE names another). Whoever holds it has
an exclusive flock and has written one line of JSON, {"pid", "cwd", "since", "tool"}, for a waiter to read. Nobody deletes
the file: two jobs could then each hold a lock. The line outlives its writer, so only the lock says it is held."""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import fcntl
except ImportError:      # Windows: no such lock, and neither engine runs there
    fcntl = None

SAY_EVERY, GIVE_UP = 60, 30 * 60      # seconds
_held = []


def lock_file():
    return Path(os.environ.get("VOICE_LOCK_FILE") or Path.home() / ".cache" / "voice.lock")


def holder(f):
    """Who has it, in words, from the line they wrote."""
    try:
        f.seek(0)
        h = json.loads(f.readline())
        return f'pid {h["pid"]} ({h.get("tool", "a voice job")}) in {h["cwd"]}, since {h["since"]}'
    except (ValueError, KeyError, TypeError, AttributeError):
        return "another voice job that did not say which"


def take(tool, say_every=SAY_EVERY, give_up=GIVE_UP, poll=1.0):
    """Wait for this machine's turn to load a voice model, and keep it until the process ends. Asking again is harmless."""
    if not fcntl or _held:
        return
    path = lock_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    f = os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT, 0o600), "r+")      # never emptied before it is held
    began = time.monotonic()
    said = None
    while True:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            waited = time.monotonic() - began
            if waited >= give_up:
                raise SystemExit(f"voice turn: gave up after {waited / 60:.0f} min. Still held by {holder(f)}. One voice model runs at a time on this machine.")
            if said is None or waited - said >= say_every:
                said = waited
                print(f"voice turn: waiting ({waited / 60:.0f} min so far) for {holder(f)}", file=sys.stderr, flush=True)
            time.sleep(poll)
    f.seek(0)
    f.truncate()
    f.write(json.dumps({"pid": os.getpid(), "cwd": os.getcwd(), "since": datetime.now().astimezone().isoformat(timespec="seconds"), "tool": tool}) + "\n")
    f.flush()
    _held.append(f)
