"""Wait while anybody else's Blender is running or queued: ours never goes first."""
import subprocess, time
MINE = ('anim.py --', 'notepass.py --', 'oilpass.py --')
n = 0
while True:
    o = [l for l in subprocess.run(['ps', '-Axo', 'command'], capture_output=True, text=True).stdout.splitlines() if 'Blender -b' in l and not any(m in l for m in MINE)]
    n = 0 if o else n + 1
    if n >= 2: break
    time.sleep(6)
