"""The alley of the reel `fund_asset` as a solved place. The phone was propped up, the picture never moves (measured: under half a pixel of 960 in all seven takes), so there is nothing for solve.py to see.
One lens is read from the straight edges of the empty alley instead (172 edges, rms 0.49 px of 1920) and holds for every frame of every take: ink nailed to it cannot swim.
    . env.sh fund_asset;  python3 longform/sims/xray_alley.py          -> $LF/world.npz, world.json, stage.json (what world.py and stage.py read)
Units: 1 unit = 24.7 cm. The clinic's wall is the plane x = 3, the lens is at (0, 0, 0), y runs away along the alley, z up. The scale comes from the concrete blocks (40 x 20 cm = 1.62 x .81 units)."""
import json, os, numpy as np
F1920, R = 1116.0992685950941, np.array([[.9951, -.0982, .0110], [.0416, .3148, -.9483], [.0897, .9441, .3173]])      # columns: world x (across), y (away), z (up) as the lens sees them (x right, y down, z forward)
U, _, V = np.linalg.svd(R); R = U @ V
WALL = 3.; JAMB0, JAMB1, HEAD, SOFFIT, FAR = 4.41, 7.89, 4.0, 5.58, 20.85        # the boarded doorway: near edge, far edge, its head; the eave; the far corner of the building
COURSE, BLOCK, Z0, Y0 = .81, 1.62, 3.45, 3.615                                    # block work: a level joint at z = Z0 + k COURSE, upright joints at Y0 + k BLOCK (every other course shifted by half a block)
def px(P):
    """world points -> source pixels (3840x2160)"""
    q = np.asarray(P, float) @ R.T; return np.stack([q[..., 0] / q[..., 2] * F1920 + 960, q[..., 1] / q[..., 2] * F1920 + 540], -1) * 2
def ray(p): """direction in the world of a source pixel"""; q = (np.asarray(p, float) / 2 - (960, 540)) / F1920; return np.concatenate([q, np.ones(q.shape[:-1] + (1,))], -1) @ R
def on(p, axis, v): """world point of a source pixel on the plane axis = v"""; d = ray(p); return d * (v / d[..., axis])[..., None]
if __name__ == '__main__':
    LF = os.environ['LF']; st = json.load(open(LF + '/story.json')); n = st['total']; g = np.random.default_rng(1)
    P = np.concatenate([np.c_[np.full(300, WALL), g.uniform(3.4, FAR, 300), g.uniform(-1, SOFFIT, 300)], np.c_[np.full(300, -2.3), g.uniform(2.5, 40, 300), g.uniform(-4, 3, 300)]])
    np.savez_compressed(LF + '/world.npz', R=np.tile(np.eye(3), (n, 1, 1)), t=np.zeros((n, 3)), K=np.array([[F1920 / 2, 480., 270., 0.]]), run=np.zeros(n, int), ok=np.ones(n, bool), err=np.full(n, .25), pts=P @ R.T, rgb=np.full((len(P), 3), 160, np.uint8), pr=np.zeros(len(P), int), sub=np.array([[0, n]]))
    json.dump({'0': dict(A=R.tolist(), o=[0, 0, 0], s=1.)}, open(LF + '/world.json', 'w')); json.dump(dict(kind='live', foc=round(F1920 * 2, 1), lift=float(os.environ.get('LIFT', 1.5))), open(LF + '/stage.json', 'w'))
    for nm, p in dict(post_l=(500, 408), post_r=(872, 530), fence0=(874, 790), fence1=(1630, 1760), gutter0=(1880, 0), gutter1=(1760, 1300), gate_top_l=(2870, 810), gate_top_r=(3460, 860), gate_hinge=(3830, 640)).items(): d = ray(p); print(f'{nm:11s}', np.round(d / np.linalg.norm(d), 3), 'x/z', round(d[0] / d[2], 3), 'y/z', round(d[1] / d[2], 3))
