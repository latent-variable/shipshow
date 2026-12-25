"""01-lock. Walk down a corridor and stop at a lock: the distance from a building to a thing the size of a coin is the
point, and only a camera moving through a real space shows it."""
from ss3d import *
from place import DOOR_W, LOCK_Z, corridor


def build(shot):
    corridor(shot)
    world((0.10, 0.16, 0.26), 0.12)
    softbox((70, -520, 230), (0, -60, 90), 90, 0.22, (0.55, 0.70, 1), seen=0)
    softbox((-40, -70, 150), (DOOR_W / 2 - 8, 0, LOCK_Z), 40, 1.6, (1, 0.80, 0.58), seen=0.7)
    softbox((DOOR_W / 2 + 105, -32, 88), (DOOR_W / 2 - 8, 0, LOCK_Z), 34, 0.6, (0.6, 0.78, 1), seen=1)      # far to the side: the door mirrors it out of frame
    softbox((DOOR_W / 2 + 18, -110, 94), (DOOR_W / 2 - 8, 0, LOCK_Z), 90, 0.22, (1, 0.92, 0.82), seen=0.8)      # behind us: what the lock's flat face shows
    cam = camera(32, blur=0.35)
    lock = Vector((DOOR_W / 2 - 8, -1, LOCK_Z))
    done = min(shot.length, shot.beat("lock") + 0.6)

    def frame(t):
        k = ease(t / done)
        away = math.exp(lerp(math.log(560), math.log(12.5), k))      # equal shares of the way left: the walk never seems to stop
        near = 1 - away / 560
        eye = lock + Vector((-46 * (1 - near) - 3.2 * near, -away, 34 * (1 - near) + 1.6 * near))
        look(cam, eye, mix((-6, 0, 118), lock + Vector((0, 0, -1.3)), near ** 3), focus=lock)

    shot.animate(frame)
