"""cast_wall: shadows of strangers on the flat wall behind him, for the trailer look. Bodies: shadow_people (CC0 people in suits).
The wall is z = 0, x to the right, y up from the floor, metres; the lamp stands in front of it, the strangers between lamp and wall and never in the picture.
    m = cast((h, w), people, view=(x, y, height))      people: [(name, pose, density), ...]   view: point of the wall in the middle of the frame, metres seen from top to bottom
-> 0..1, 1 = no light. Softness comes from the lamp: size x (distance to the wall / distance to the lamp). See trailer_look.md for the wall itself."""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shadow_people as SP
LAMP, SIZE = np.float32((0., 1.0, 4.6)), .017


def turn(p, x, z, k=1.):
    """pose at a place: the shadow of a head stands at lamp + (head - lamp) * lamp_z / (lamp_z - z)"""
    return SP.but(p, at=(x, z), k=k)


def cast(size, people, view=(0., 2.1, 4.2), lamp=LAMP, res=.5):
    h, w = int(size[0] * res), int(size[1] * res)
    s = h / view[2]
    if SP._L is None:
        SP._L = SP._lib()
    # wall point = L + (X - L) * Lz / (Lz - Xz)  ->  pixels, as a 3x4 matrix
    L = np.asarray(lamp, float)
    P = np.array([[L[2], 0, -L[0], 0.], [0, L[2], -L[1], 0.], [0, 0, -1., L[2]]])
    V = np.array([[s, 0, w / 2 - view[0] * s], [0, -s, h / 2 + view[1] * s], [0, 0, 1.]])
    M = np.ascontiguousarray(V @ P, np.float32)
    out = np.zeros((h, w), np.float32)
    for name, pose, a in people:
        if a <= .003:
            continue
        v, f, _ = SP.skinned(name, pose)
        Z = np.zeros((h, w), np.float32)
        SP._L.raster(len(v), SP._p(v), len(f), SP._p(f), SP._p(M), w, h, SP._p(Z), SP._p(np.empty_like(v)))
        z = pose['at'][1]
        q = cv2.GaussianBlur((Z > 0).astype(np.float32), (0, 0), max(.6, SIZE * z / (L[2] - z) * s))
        out = np.maximum(out, q * a)                       # one lamp: a second body in the same place takes no more light
    return cv2.resize(out, size[::-1], interpolation=cv2.INTER_CUBIC).clip(0, 1)
