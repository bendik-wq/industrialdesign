"""shadow_people: people who are only shadows on his real wall.
They are real bodies (skinned, in suits, 25,000 triangles each: ../longform/sims/shadow_people_cast.py) that walk, sit and gesture in a true copy of the room in metres. One lamp throws them on the real planes: wall, corner, skirting, floor. Nobody is ever drawn, so nothing has to be faked: walk toward the lamp and the shadow grows and goes soft, touch the wall and it is small and sharp.

ROOM     metres. x right, y up, z toward the lens (the walls are at z < 0). The lens stands over (0, 0). A figure with yaw 0 looks into the lens, +90 degrees looks to the right of the picture.
SCENE    @SP.scene(t0, t1)  def f(T): return [SP.person('max', pose), ..., SP.lamp(...)]     pure function of the reel second. Everything stays behind him, he is never touched.
POSE     SP.pose(at=(x, z), yaw=, lean=, side=, twist=, head=(yaw, pitch, roll), sit=, L=, R=, ...): hands are targets, elbows and knees solve themselves
           a hand target is (frame, x, y, z): 'b' from the hips, 'c' chest, 'h' head, 'w' the room.   SP.blend(a, b, p)   SP.keys(t, (t0, pose), (t1, pose), ...)
"""
import ctypes, hashlib, json, math, os, subprocess as sp, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../longform']
import motion as M
from motion import cl, ease, lerp
LF = M.LF; F = M.F; rad = math.radians
# ---------------------------------------------------------------- the small fast core
SRC = r"""
#include <math.h>
#include <stdint.h>
void skin(int n,const float*v,const uint8_t*bi,const float*bw,const float*M,float*o){for(int i=0;i<n;i++){float x=0,y=0,z=0;const float a=v[3*i],b=v[3*i+1],c=v[3*i+2];for(int k=0;k<4;k++){float w=bw[4*i+k];if(w<=0)continue;const float*m=M+12*bi[4*i+k];x+=w*(m[0]*a+m[1]*b+m[2]*c+m[3]);y+=w*(m[4]*a+m[5]*b+m[6]*c+m[7]);z+=w*(m[8]*a+m[9]*b+m[10]*c+m[11]);}o[3*i]=x;o[3*i+1]=y;o[3*i+2]=z;}}
/* project by the 3x4 P, fill: Z keeps for every texel the blocker that is nearest to the wall (largest distance from the lamp) */
void raster(int n,const float*v,int nt,const int32_t*f,const float*P,int W,int H,float*Z,float*q){for(int i=0;i<n;i++){const float a=v[3*i],b=v[3*i+1],c=v[3*i+2];float w=P[8]*a+P[9]*b+P[10]*c+P[11];q[3*i]=(P[0]*a+P[1]*b+P[2]*c+P[3])/(w>1e-3f?w:1e-3f);q[3*i+1]=(P[4]*a+P[5]*b+P[6]*c+P[7])/(w>1e-3f?w:1e-3f);q[3*i+2]=w;}
 for(int t=0;t<nt;t++){const float*a=q+3*f[3*t],*b=q+3*f[3*t+1],*c=q+3*f[3*t+2];if(a[2]<.05f||b[2]<.05f||c[2]<.05f)continue;float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));int X0=(int)ceilf(x0-.5f),X1=(int)floorf(x1+.5f),Y0=(int)ceilf(y0-.5f),Y1=(int)floorf(y1+.5f);if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>=W)X1=W-1;if(Y1>=H)Y1=H-1;if(X0>X1||Y0>Y1)continue;
  float A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(A)<1e-6f)continue;float s=A>0?1.f:-1.f,z=(a[2]+b[2]+c[2])/3;
  float e0x=(c[0]-b[0])*s,e0y=(c[1]-b[1])*s,e1x=(a[0]-c[0])*s,e1y=(a[1]-c[1])*s,e2x=(b[0]-a[0])*s,e2y=(b[1]-a[1])*s;float t0=-.5f*(fabsf(e0x)+fabsf(e0y)),t1=-.5f*(fabsf(e1x)+fabsf(e1y)),t2=-.5f*(fabsf(e2x)+fabsf(e2y));
  for(int y=Y0;y<=Y1;y++){float*r=Z+(long)y*W;for(int x=X0;x<=X1;x++){if(e0x*(y-b[1])-e0y*(x-b[0])>=t0&&e1x*(y-c[1])-e1y*(x-c[0])>=t1&&e2x*(y-a[1])-e2y*(x-a[0])>=t2&&r[x]<z)r[x]=z;}}}}
"""
def _lib():
    h = hashlib.md5(SRC.encode()).hexdigest()[:10]; o = f'{LF}/sims/shadow_people_{h}.so'
    if not os.path.exists(o): c = o[:-3] + f'.{os.getpid()}.c'; open(c, 'w').write(SRC); sp.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', o + '.tmp', c, '-lm'], check=True); os.replace(o + '.tmp', o); os.remove(c)
    return ctypes.CDLL(o)
_L = None; _p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
# ---------------------------------------------------------------- bodies
nz = lambda v: v / (math.sqrt(float(v @ v)) + 1e-9)
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def axang(k, a): k = nz(np.asarray(k, float)); c, s = math.cos(a), math.sin(a); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def frame(a, n): a = nz(a); n = nz(n - a * (n @ a)); return np.stack([a, n, np.cross(a, n)], 1)
class Body:
    def __init__(s, name):
        d = np.load(LF + '/sims/shadow_people.npz'); s.v, s.f, s.i, s.w, s.h, s.t = (np.ascontiguousarray(d[f'{name}_{k}']) for k in 'vfiwht'); s.b = {n: i for i, n in enumerate(d['bones'])}; H = s.h.astype(float); b = s.b; s.H = H
        s.tall = float(s.v[:, 1].max()); s.hip = H[b['hips']]; s.len = {k: float(np.linalg.norm(H[b[k[1]]] - H[b[k[0]]])) for k in (('uarmL', 'farmL'), ('farmL', 'handL'), ('thighL', 'shinL'), ('shinL', 'footL'))}; s.ank = float(H[b['footL']][1]); s.sho = float(H[b['uarmL']][1]); s.eye = s.H[b['head']] + (0, .10, .09)
_B = {}
def body(name):
    if name not in _B: _B[name] = Body(name)
    return _B[name]
def pose(**k):
    """defaults = standing at ease. at (x, z) on the floor, yaw degrees, h = metres the hips are higher or lower, sit = height of the seat (None stands), lean forward, side, twist, head (yaw, pitch down +, roll) in degrees.
    L, R = (frame, x, y, z) where the left / right WRIST is (its own left); eL, eR = where the elbow points (body frame); dL, dR = (finger direction, palm direction) in the body frame or None; fL, fR = curl of thumb, index, middle, ring, little 0..1; footL, footR = (x, y, z) of the ankle from the spot he stands on; walk = phase in steps (None = feet stay), stride"""
    p = dict(at=(0., -3.), yaw=0., h=0., sit=None, lean=0., side=0., twist=0., head=(0., 0., 0.), hipx=0., L=('b', .22, -.06, .05), R=('b', -.22, -.06, .05), eL=(.5, -.3, -.8), eR=(-.5, -.3, -.8), dL=None, dR=None, fL=(.25, .3, .35, .4, .45), fR=(.25, .3, .35, .4, .45), footL=(.10, 0., .0), footR=(-.10, 0., .0), toeL=8., toeR=-8., walk=None, stride=.62, gait=None, arms=0., a=1., k=1., shrug=0.); p.update(k); p['gait'] = (0. if p['walk'] is None else 1.) if p['gait'] is None else p['gait']; return p
def _tg(v): return v if isinstance(v, list) else [(1., v[0], tuple(float(x) for x in v[1:]))]
def blend(a, b, p):
    """between two poses; hand targets in different frames slide from one to the other"""
    if p <= 0: return a
    if p >= 1: return b
    o = {}
    for k in a:
        x, y = a[k], b[k]
        if k in ('L', 'R'): o[k] = [(w * (1 - p), f, v) for w, f, v in _tg(x)] + [(w * p, f, v) for w, f, v in _tg(y)]
        elif k in ('dL', 'dR'): o[k] = x if y is None and p < .5 else y if x is None and p >= .5 else (None if x is None or y is None else tuple(tuple(lerp(i, j, p) for i, j in zip(q, r)) for q, r in zip(x, y)))
        elif k == 'sit': o[k] = (x, y, p) if x != y else x
        elif k == 'walk': o[k] = y if x is None else x if y is None else lerp(x, y, p)
        elif isinstance(x, (tuple, list)): o[k] = tuple(lerp(i, j, p) for i, j in zip(x, y))
        elif x is None or y is None or isinstance(x, str): o[k] = x if p < .5 else y
        else: o[k] = lerp(x, y, p)
    return o
def keys(t, *k):
    """keys(t, (0, pose), (1.2, pose), ...): eased from key to key"""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: return blend(x, y, ease((t - a) / (b - a)))
    return k[-1][1]
def but(p, **k): q = dict(p); q.update(k); return q
def solve(b, p):
    """pose -> one 3x4 matrix per bone (room metres)"""
    H, ix = b.H, b.b; n = len(H); R = [np.eye(3)] * n; P = [None] * n; k = p['k']; yaw = Ry(rad(p['yaw'])); at = np.array((p['at'][0], 0., p['at'][1])); st = p['sit']; bob = 0.; fl, fr = np.array(p['footL'], float), np.array(p['footR'], float); sw = 0.
    if p['walk'] is not None:
        w = p['walk'] % 2.; s_ = p['stride']; g = p['gait']
        def foot(u):                                                        # u 0..2: first half on the ground going back, second half swinging forward
            u %= 2.
            if u < 1.: return np.array((0, 0., s_ * (.5 - u))), 0.
            v = u - 1; e = v * v * (3 - 2 * v); return np.array((0, .11 * math.sin(math.pi * v) ** 1.2, s_ * (-.5 + e))), math.sin(math.pi * v) * (1 - v) * 1.1
        a, la = foot(w); c, lc = foot(w + 1.); fl = fl * (.45, 1, 1) + a * g; fr = fr * (.45, 1, 1) + c * g; bob = (-.018 + .022 * abs(math.sin(math.pi * w))) * g; sw = math.cos(math.pi * w) * g; p = but(p, _la=la * g, _lc=lc * g)
    if isinstance(st, tuple): z0 = b.hip[1] if st[0] is None else st[0] + .10; z1 = b.hip[1] if st[1] is None else st[1] + .10; hy = lerp(z0, z1, st[2])
    else: hy = b.hip[1] if st is None else st + .10
    hy += p['h'] + bob; root = np.array((p['hipx'], hy, 0.)); ln, sd, tw = rad(p['lean']), rad(p['side']), rad(p['twist']); wa = .10 * sw * (p['walk'] is not None)
    Rh = yaw @ Ry(-wa) @ Rx(ln * .35) @ Rz(-sd * .3); P0 = at + yaw @ root; R[ix['hips']] = Rh; P[ix['hips']] = P0
    def child(c, par, r): i, j = ix[c], ix[par]; P[i] = P[j] + R[j] @ (H[i] - H[j]); R[i] = r
    child('waist', 'hips', yaw @ Ry(tw * .4 + wa * .3) @ Rx(ln * .7) @ Rz(-sd * .65)); child('chest', 'waist', yaw @ Ry(tw + wa) @ Rx(ln) @ Rz(-sd)); hd = [rad(x) for x in p['head']]; C = R[ix['chest']]; up = yaw @ Rx(ln * .45) @ Rz(-sd * .5) @ Ry(tw * .5)
    child('neck', 'chest', up @ Ry(hd[0] * .4) @ Rx(hd[1] * .4) @ Rz(-hd[2] * .5)); child('head', 'neck', up @ Ry(hd[0]) @ Rx(hd[1]) @ Rz(-hd[2])); Y = np.array((0, 1., 0))
    fr_ = {'b': (yaw @ Ry(tw * .3), P[ix['hips']]), 'c': (C, P[ix['chest']]), 'h': (R[ix['head']], P[ix['head']]), 'w': (np.eye(3), np.zeros(3)), 'f': (yaw, at)}
    for s, sg in (('L', 1), ('R', -1)):
        T = sum(w * (fr_[f][0] @ np.array(v) / 1. + fr_[f][1]) for w, f, v in _tg(p[s])); swing = np.array((0, .02 * abs(sw), -sg * sw * .20)) if p['walk'] is not None else np.zeros(3); T = T + yaw @ swing * p['arms']
        ci, ui, fi, hi = (ix[q + s] for q in ('clav', 'uarm', 'farm', 'hand')); base = P[ix['chest']] + C @ (H[ci] - H[ix['chest']]); sh = base + C @ (H[ui] - H[ci]); lift = cl((T[1] - sh[1] + .12) / .5) * .42 + p['shrug'] * .35; Rc = C @ Rz(sg * lift); P[ci], R[ci] = base, Rc; sh = base + Rc @ (H[ui] - H[ci])
        l1, l2 = b.len['uarmL', 'farmL'], b.len['farmL', 'handL']; d = T - sh; L = float(np.linalg.norm(d)); L2 = min(L, (l1 + l2) * .998); L2 = max(L2, abs(l1 - l2) + .02); a = d / (L + 1e-9); pole = yaw @ Ry(tw * .7) @ np.array(p['e' + s], float); pole = pole - a * (pole @ a); pole = nz(pole); c = (l1 * l1 + L2 * L2 - l2 * l2) / (2 * l1 * L2); el = sh + a * l1 * c + pole * l1 * math.sqrt(max(0., 1 - c * c)); T = sh + a * L2
        ra, rf = H[fi] - H[ui], H[hi] - H[fi]; rn = np.cross(ra, rf) if np.linalg.norm(np.cross(nz(ra), nz(rf))) > .02 else np.cross(ra, (0, 0, 1.)); rest_n = np.cross(nz(ra), np.array((0., 0, 1.))) * 1.; pn = np.cross(el - sh, T - el); pn = pn if np.linalg.norm(pn) > 1e-5 else np.cross(a, pole); q0 = frame(ra, rest_n * sg * sg); q1 = frame(el - sh, pn); R[ui] = q1 @ q0.T; P[ui] = sh; q0 = frame(rf, np.cross(nz(rf), np.array((0., 0, 1.)))); q1 = frame(T - el, pn); R[fi] = q1 @ q0.T; P[fi] = el; P[hi] = T
        dv = p['d' + s]; hv = H[ix['f31' + s]] - H[hi]; pal = np.array((-sg * .35, -.62, .55)) if False else None; k1, k2, k3 = H[ix['f21' + s]] - H[hi], H[ix['f51' + s]] - H[hi], hv; palm = nz(np.cross(k1, k2)) * (1 if s == 'L' else -1); palm = palm if (palm @ np.array((-sg, -.3, 0))) > 0 else -palm
        if dv is None: R[hi] = R[fi]
        else: R[hi] = frame(yaw @ np.array(dv[0], float), yaw @ np.array(dv[1], float)) @ frame(hv, palm).T
        cu = p['f' + s]
        for j in range(5):
            for q in (1, 2, 3):
                i = ix[f'f{j + 1}{q}{s}']; pa = hi if q == 1 else ix[f'f{j + 1}{q - 1}{s}']; ax = nz(np.cross(palm, nz(H[ix[f'f{j + 1}2{s}']] - H[ix[f'f{j + 1}1{s}']]))); g = cu[j] * ((1.25, 1.55, 1.1)[q - 1] if j else (.35, .7, .9)[q - 1]); P[i] = P[pa] + R[pa] @ (H[i] - H[pa]); R[i] = R[pa] @ axang(ax, -g)
        ti, si, oi = (ix[q + s] for q in ('thigh', 'shin', 'foot')); hp = P[ix['hips']] + R[ix['hips']] @ (H[ti] - H[ix['hips']]); ft = (fl if s == 'L' else fr); A = at + yaw @ np.array((ft[0], ft[1] + b.ank, ft[2])); d = A - hp; L = float(np.linalg.norm(d)); l1, l2 = b.len['thighL', 'shinL'], b.len['shinL', 'footL']; L2 = min(L, (l1 + l2) * .9995); a = d / (L + 1e-9); toe = rad(p['toe' + s]); pole = yaw @ np.array((math.sin(toe) * 1.4 + sg * .05, .25, 1.)); pole = nz(pole - a * (pole @ a)); c = (l1 * l1 + L2 * L2 - l2 * l2) / (2 * l1 * L2); c = min(1., c); kn = hp + a * l1 * c + pole * l1 * math.sqrt(max(0., 1 - c * c)); A2 = hp + a * L2; X = np.cross(pole, a)
        for i, r0, r1, o in ((ti, H[si] - H[ti], kn - hp, hp), (si, H[oi] - H[si], A2 - kn, kn)): R[i] = frame(r1, X) @ frame(r0, np.cross(np.array((0, 0, 1.)), nz(r0))).T; P[i] = o
        lifted = p.get('_la' if s == 'L' else '_lc', 0.); R[oi] = yaw @ Ry(toe) @ Rx(lifted); P[oi] = A2
    m = np.zeros((n, 3, 4), np.float32)
    for i in range(n): m[i, :, :3] = R[i] * k; m[i, :, 3] = at + (P[i] - at - R[i] @ H[i]) * k
    return m, R, P
_ONLY = {}
def _part(b, name, only):
    """the triangles of one limb: 'armL', 'armR' (from the shoulder), 'arms', 'handL', 'head' ..."""
    if (name, only) not in _ONLY: s = only[-1]; want = [i for n, i in b.b.items() if (only[:3] == 'arm' and (n[-1] == s or only == 'arms' and n[-1] in 'LR') and (n[:4] in ('uarm', 'farm', 'hand') or n[0] == 'f' and n[1].isdigit())) or (only[:4] == 'hand' and n[-1] == s and (n[:4] == 'hand' or n[0] == 'f' and n[1].isdigit())) or n == only]; top = b.i[np.arange(len(b.i)), b.w.argmax(1)]; _ONLY[name, only] = np.ascontiguousarray(b.f[np.isin(top, want)[b.f].all(1)])
    return _ONLY[name, only]
def skinned(name, p, only=None):
    """pose -> points in the room (float32 n x 3), triangles"""
    global _L
    if _L is None: _L = _lib()
    b = body(name); m, R, P = solve(b, p); o = np.empty_like(b.v); _L.skin(len(b.v), _p(b.v), _p(b.i), _p(b.w), _p(m), _p(o)); return o, (_part(b, name, only) if only else b.f), (b, R, P, p)
# ---------------------------------------------------------------- the room, measured in the picture
class Place:
    """two walls that meet in an upright corner, floor, ceiling. All numbers are read off one picture (the reference frame of platebuild.py), in pixels of the 3840 x 2160 source:
    vl, vr = where the lines of the left / right wall meet on the horizon; corner = foot of the corner; top = where the corner meets the ceiling; lens = height of the lens in metres; skirt = (thickness, height) of the skirting board; ledge = height of the right wall if it stops below the ceiling, recess = how far the left wall runs on above that ledge"""
    def __init__(s, vl, vr, corner, top, lens=1.05, skirt=(.015, .1), ledge=None, recess=0., c=(1920., 1080.)):
        s.cx, s.cy = c; hy = (vl[1] + vr[1]) / 2 - s.cy; s.f = math.sqrt(-(vl[0] - s.cx) * (vr[0] - s.cx) - hy * hy); s.h = lens; pit = math.atan(hy / s.f); s.Rwc = Rx(pit) @ np.diag([1., -1., -1.]); s.C = np.array((0, lens, 0.)); s.Ki = np.array([[1 / s.f, 0, -s.cx / s.f], [0, 1 / s.f, -s.cy / s.f], [0, 0, 1.]]); s.A = s.Rwc @ s.Ki; s.Ai = np.linalg.inv(s.A)
        s.foot = s._to(corner, np.array((0, 1., 0)), 0.); r = s.ray(*top); s.tall = lens + r[1] * (s.foot[2] / r[2]); dl, dr = (nz(s.ray(*v) * (1, 0, 1)) for v in (vl, vr)); s.nl, s.nr = np.cross(dl, (0, 1., 0)), np.cross((0, 1., 0), dr); s.dl, s.dr = -dl, -dr; g, hs = skirt; Y = np.array((0, 1., 0)); s.ledge = ledge or s.tall
        W = lambda q, u, y, o=0.: (s.foot + (s.dl if q == 'l' else s.dr) * u + (s.nl if q == 'l' else s.nr) * o) * (1, 0, 1) + (0, y, 0); far = 2.9; R = lambda *p: s.px(np.array(p)).tolist()
        s.pl = [('left', s.nl, s.nl @ s.foot, R(W('l', 0, hs), W('l', 0, s.ledge), W('l', -recess, s.ledge), W('l', -recess, s.tall), W('l', far, s.tall), W('l', far, hs))), ('right', s.nr, s.nr @ s.foot, R(W('r', 0, hs), W('r', 0, s.ledge), W('r', far, s.ledge), W('r', far, hs))), ('skirtl', s.nl, s.nl @ s.foot + g, R(W('l', g, 0, g), W('l', g, hs, g), W('l', far, hs, g), W('l', far, 0, g))), ('skirtr', s.nr, s.nr @ s.foot + g, R(W('r', g, 0, g), W('r', g, hs, g), W('r', far, hs, g), W('r', far, 0, g))), ('floor', Y, 0., R(W('l', g, 0, g), W('l', far, 0, g), (-.6, 0, -1.2), (.9, 0, -1.2), W('r', far, 0, g))), ('ceiling', Y, s.tall, R(W('l', 0, s.tall), W('l', far, s.tall), (0., s.tall, -1.4), W('r', far, s.tall)))]; s.ix = {k: i for i, (k, *_) in enumerate(s.pl)}
    def _to(s, p, n, d): r = s.ray(*p); return s.C + r * (d - n @ s.C) / (n @ r)
    def wall(s, side, u, off=0., y=0.): """a point u metres from the corner along the 'l'eft or 'r'ight wall, off metres in front of it, y above the floor"""; return s.foot * (1, 0, 1) + (s.dl if side == 'l' else s.dr) * u + (s.nl if side == 'l' else s.nr) * off + (0, y, 0)
    def px(s, X): """room points -> source pixels (3840 x 2160)"""; q = (np.asarray(X, float).reshape(-1, 3) - s.C) @ s.Ai.T; return q[:, :2] / q[:, 2:]
    def ray(s, x, y): return s.A @ np.array((x, y, 1.))
    def on(s, name, x, y): """the room point on a plane behind a source pixel"""; _, n, d, _ = s.pl[s.ix[name]]; r = s.ray(x, y); return s.C + r * (d - n @ s.C) / (n @ r)
    def hit(s, x, y):
        r = s.ray(x, y); t = min((t for t in ((d - n @ s.C) / (n @ r) if abs(n @ r) > 1e-9 else 1e9 for _, n, d, _ in s.pl) if t > 0), default=1e3); return s.C + r * t
_PL = None
def room(**k): """tell the tool where it is, once, in the reel file"""; global _PL; _PL = Place(**k); return _PL
def place(): return _PL
SCENES = []; ON = {}
def scene(t0, t1, ink=None):
    """register who throws a shadow between two reel seconds. The function gets the reel second and returns a list of person(), prop(), lamp(), ... ; daylight stays"""
    def d(f):
        SCENES.append((t0, t1, f)); nm = 'sp_' + f.__name__
        def stub(c, t): return ink(c, t) if ink else None
        stub.__name__ = nm; M.shot(t0, t1, dim=0)(stub); return f
    return d
person = lambda name, p, **k: dict(kind='person', name=name, pose=p, **k)
def lamp(p, r=.05, a=1., look=(0., 1.3, -3.2), him=0., hz=1.25):
    """the light: where it is (metres), its radius (soft edges), how much of the room's light it is (1 = the room's own deepest soft shadow), him = strength of his own shadow (hz: metres from the lens to him)"""; return dict(kind='lamp', p=np.array(p, float), r=r, a=a, look=np.array(look, float), him=him, hz=hz)
def tris(v, f, **k): """any solid thing: room points and triangles"""; return dict(kind='mesh', v=np.ascontiguousarray(v, np.float32), f=np.ascontiguousarray(f, np.int32), **k)
def _blur(im, s):
    """wide blurs on a smaller copy: same result, a fraction of the time"""
    n = 1
    while s / n > 5 and min(im.shape[:2]) / n > 60: n *= 2
    if n == 1: return cv2.GaussianBlur(im, (0, 0), s) if s > .35 else im
    h, w = im.shape[:2]; q = cv2.resize(im, (w // n, h // n), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / n), (w, h), interpolation=cv2.INTER_LINEAR)
def shade(things, V, K, matte=None, pair=None):
    """how much of the lamp's light is missing on every canvas pixel (float32 0..1). pair = the same things when the shutter opens and when it closes: whoever moves fast is blurred along his way"""
    P = place(); lm = next(x for x in things if x['kind'] == 'lamp'); L = lm['p']; w = nz(lm['look'] - L); u = nz(np.cross(w, (0, 1., 0))); v = np.cross(w, u); RL = np.stack([u, v, w]); W, H = int(2160 * K), int(3840 * K); Vi = np.linalg.inv(np.diag([K, K, 1.]) @ V)
    g = np.array([Vi @ (x, y, 1.) for x in np.linspace(0, W, 5) for y in np.linspace(0, H, 9)]); X = np.array([P.hit(a / c, b / c) for a, b, c in g]); q = (X - L) @ RL.T; q = q[q[:, 2] > .3]; t = q[:, :2] / q[:, 2:]; lo, hi = np.maximum(t.min(0), -2.6) - .02, np.minimum(t.max(0), 2.6) + .02; rs = lm.get('res', .62 if K >= .5 else 1.); k = W / (hi[0] - lo[0]); k = min(k, 1.5 * H / (hi[1] - lo[1])) * rs; pq = K / .25 * rs;        # (every edge is soft: full size gains nothing from a full size light picture)
    w_, h_ = int((hi[0] - lo[0]) * k) + 1, int((hi[1] - lo[1]) * k) + 1; KL = np.array([[k, 0, -lo[0] * k], [0, k, -lo[1] * k], [0, 0, 1.]]); PM = np.ascontiguousarray(KL @ RL @ np.c_[np.eye(3), -L], np.float32); Z = np.zeros((h_, w_), np.float32); al = None
    global _L
    if _L is None: _L = _lib()
    def paint(vv, ff, Z): _L.raster(len(vv), _p(vv), len(ff), _p(ff), _p(PM), w_, h_, _p(Z), _p(np.empty_like(vv)))
    soft = []; mk = np.zeros((h_, w_), np.float32); N_ = 1; B1, B2 = ({(x.get('name'), i): x for i, x in enumerate(q)} for q in pair) if pair else ({}, {}); proj = lambda v: (lambda q: q[:, :2] / np.maximum(q[:, 2:], .05))(v @ PM[:, :3].T + PM[:, 3])
    solid = []
    for i, x in enumerate(things):
        if x['kind'] not in ('person', 'mesh'): continue
        def body_of(y):
            if y['kind'] == 'mesh': return [(y['v'], y['f'])]
            o, f, st = skinned(y['name'], y['pose'], y.get('only')); return [(o, f)] + [(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(t, np.int32)) for v, t in (pr(st) for pr in y.get('props', ()))]
        k_ = (x.get('name'), i); y1, y2 = B1.get(k_), B2.get(k_); P1 = P2 = None; ns = 1
        if y1 is not None and y2 is not None and x['kind'] == 'person':
            P1, P2 = body_of(y1), body_of(y2)
            if [len(v) for v, _ in P1] != [len(v) for v, _ in P2]: P1 = P2 = None
            else: ns = int(np.clip(np.percentile(np.abs(proj(P2[0][0][::37]) - proj(P1[0][0][::37])).max(1), 90) / (4.5 * pq), 1, 8))
        solid.append((x, body_of(x) if P1 is None or ns == 1 else None, P1, P2, ns)); N_ = max(N_, ns)
    for x, P0, P1, P2, ns in solid:
        a = x['pose'].get('a', 1.) if x['kind'] == 'person' else x.get('a', 1.); q = Z if a >= .999 else np.zeros_like(Z)
        if P0 is not None: z = np.zeros_like(Z); [paint(v, f, z) for v, f in P0]; m_ = (z > 0).astype(np.float32); np.maximum(q, z, out=q)
        else:
            m_ = np.zeros_like(Z)
            for j in range(ns): uu = (j + .5) / ns; z = np.zeros_like(Z); [paint(np.ascontiguousarray(v1 * (1 - uu) + v2 * uu, np.float32), f, z) for (v1, f), (v2, _) in zip(P1, P2)]; m_ += (z > 0) / float(ns); np.maximum(q, z, out=q)
        if a >= .999: mk = 1 - (1 - mk) * (1 - m_) if ns > 1 or N_ > 1 else np.maximum(mk, m_)
        else: soft.append((q, a))
    ty, tx = np.mgrid[0:h_, 0:w_].astype(np.float32); tx = tx / k + lo[0]; ty = ty / k + lo[1]; iw = np.full((h_, w_), .05, np.float32)
    for _, n, d, _ in P.pl: s_ = d - n @ L; iw = np.maximum(iw, (tx * float(n @ u) + ty * float(n @ v) + float(n @ w)) / float(s_)) if abs(s_) > 1e-6 else iw
    def finish(Z, m=None, z=None):
        m = (Z > 0).astype(np.float32) if m is None else m; ib = np.where(Z > 0, m / np.maximum(Z, .05), 0) if z is None else m / z
        s0 = 26 * pq; mb = _blur(m, s0 / 2.5); ib = _blur(ib, s0 / 2.5) / np.maximum(mb, 1e-3); sg = np.clip(k * lm['r'] * .5 * (ib - iw), .6 * pq, 80 * pq); base = .7 * pq; l = np.maximum(np.log2(sg / base), 0); o = np.zeros_like(m); top = int(math.ceil(float(l[mb > .004].max()))) if (mb > .004).any() else 0
        for j in range(0, top + 1): wt = np.clip(1 - np.abs(l - j), 0, 1); o += wt * _blur(m, base * 2 ** j)
        return o
    S = finish(Z, mk)
    for q, a in soft: S = 1 - (1 - S) * (1 - a * finish(q))
    if lm['him'] > 0 and matte is not None:                                  # he is a flat cut-out one step in front of the lens: same lamp, same rule
        n, d = np.array((0, 0, 1.)), -lm['hz']; MM = P.A @ Vi; Hh = KL @ RL @ (np.outer(P.C - L, n) + (d - n @ P.C) * np.eye(3)) @ MM; sm = cv2.resize(matte, (W // 2, H // 2), interpolation=cv2.INTER_AREA); m = cv2.warpPerspective(sm, Hh @ np.diag([2., 2., 1.]), (w_, h_), flags=cv2.INTER_LINEAR); zc = float(abs(d - L[2]) / max(1e-3, abs(w[2]))); S = 1 - (1 - S) * (1 - lm['him'] * finish(None, m, zc))
    out = np.zeros((H, W), np.float32); wsum = np.zeros((H, W), np.float32); MM = P.A @ Vi; R_ = _regions(P, V, K, W, H)
    for (nm, n, d, _), reg in zip(P.pl, R_):
        if reg is None: continue
        (x0, y0, x1, y1), mk = reg; Hk = KL @ RL @ (np.outer(P.C - L, n) + (d - n @ P.C) * np.eye(3)) @ MM @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]]); q = cv2.warpPerspective(S, Hk, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); out[y0:y1, x0:x1] += q * mk; wsum[y0:y1, x0:x1] += mk
    return out / np.where(wsum > .3, wsum, 1.)          # two planes meet without a seam
_RG = {}
def _regions(P, V, K, W, H):
    key = tuple(np.round(V.ravel(), 3)) + (K,)
    if _RG.get('k') != key:
        A = np.diag([K, K, 1.]) @ V; o = []
        for nm, n, d, poly in P.pl:
            q = (np.c_[np.array(poly, float), np.ones(len(poly))] @ A.T)[:, :2]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); x, y, w, h = cv2.boundingRect(m); o.append(None if w < 2 or h < 2 else ((x, y, x + w, y + h), m[y:y + h, x:x + w].astype(np.float32) / 255))
        _RG['k'], _RG['v'] = key, o
    return _RG['v']
# ---------------------------------------------------------------- the empty room, grown to a tall picture, and what stands in front of its walls
EXT = 1900
def _wallfit(p, ok, deg=3):
    """smooth colour of a plain painted wall from the pixels where it is really seen -> function(x, y)"""
    y, x = np.nonzero(ok); i = np.random.default_rng(1).permutation(len(y))[:40000]; y, x = y[i], x[i]; f = lambda x, y: np.stack([(x / 2000.) ** a * (y / 2000.) ** b for a in range(deg + 1) for b in range(deg + 1 - a)], -1); A = f(x, y); v = p[y, x].astype(np.float64); w = np.ones(len(y))
    for _ in range(4): c = np.linalg.lstsq(A * w[:, None], v * w[:, None], rcond=None)[0]; r = np.abs(A @ c - v).max(1); w = 1 / (1 + (r / 5) ** 2)
    return lambda x, y: f(x, y) @ c
def tall_room(ceil_l, head, glass, seen_l, seen_r, objects, bench):
    """builds $LF/room/sp_tall.png (reference pixels, shifted by ox, EXT) and sp_mask.png. ceil_l = two points on the edge left wall / ceiling, head = two points on the edge window / ceiling, glass = where the pane begins; seen_l, seen_r = polygons of bare wall; objects = polygon around things that stand near the right wall (they get shadows too), bench = polygon of things that never do"""
    st = json.load(open(LF + '/stage.json')); p = cv2.imread(LF + '/room/plate.png'); ox, oy = st['ox'], st['oy']; h, w = p.shape[:2]; P = place(); vr = P.px(P.C + np.array(P.dr) * -1e6 * np.array((1, 0, 1)))[0]; T = np.zeros((EXT + h - oy, w, 3), np.float32); T[EXT - oy:] = p; H = EXT; yy, xx = np.mgrid[0:H + 40, 0:w]; X = xx - ox; Y = yy - H           # reference pixel of every new pixel
    line = lambda q: (lambda k: (k, q[0][1] - k * q[0][0]))((q[1][1] - q[0][1]) / (q[1][0] - q[0][0])); k1, b1 = line(ceil_l); k2, b2 = line(head); y1, y2 = k1 * X + b1, k2 * X + b2; cx = (b2 - b1) / (k1 - k2); isceil = np.where(X < cx, Y < y1, Y < y2)
    top = p[oy + 6:oy + 90].astype(np.float32).mean(0); top = cv2.GaussianBlur(np.pad(top[None], ((0, 0), (400, 400), (0, 0)), 'edge'), (0, 0), 70)[0, 400:-400]; up = np.clip(-Y / 1500., 0, 1)[..., None]; mid = p[oy + 150:oy + 380].astype(np.float32).mean(0); mid = cv2.GaussianBlur(np.pad(mid[None], ((0, 0), (400, 400), (0, 0)), 'edge'), (0, 0), 120)[0, 400:-400]; t_ = np.clip(-Y / 520., 0, 1)[..., None]; t_ = t_ * t_ * (3 - 2 * t_); wall = (top[None] * (1 - t_) + np.maximum(mid, top)[None] * t_) * (1 - .05 * up)       # the soft dark band under the edge of the picture stays a band, above it the paint is as bright as below
    c0 = p[oy + 4:oy + 26, ox + 2440:ox + 2560].reshape(-1, 3).mean(0); d = np.hypot(X - cx, (Y - 60) * .9); ceil = c0[None, None] * (1.085 - .10 * np.clip(d / 2400, 0, 1) ** .8)[..., None]
    xr = 2620; yr = vr[1] + (Y - vr[1]) * (xr - vr[0]) / np.maximum(1, X - vr[0]); strip = p[:, ox + xr - 2:ox + xr + 3].astype(np.float32).mean(1); g = np.clip(yr + oy, oy + 3, h - 1); prof = np.stack([np.interp(g, np.arange(h), strip[:, c]) for c in range(3)], -1); pane = p[oy + 3:oy + 9].astype(np.float32).mean(0)[None].repeat(H + 40, 0); gl = glass[0][1] + (X - glass[0][0]) * (glass[1][1] - glass[0][1]) / (glass[1][0] - glass[0][0]); win = np.where((Y > gl)[..., None], pane, prof)
    e = np.where((X < cx)[..., None], wall, win); a = np.clip(np.where(X < cx, y1 - Y, y2 - Y) / 3. + .5, 0, 1)[..., None]; o = e * (1 - a) + ceil * a; ao = np.exp(-(np.where(X < cx, y1 - Y, 1e4) / 26.) ** 2); o *= (1 - .055 * ao)[..., None]; o += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 2.2, (H + 40, w, 1)).astype(np.float32), (0, 0), .8)[..., None]
    f = np.clip((Y + 2) / 38., 0, 1)[..., None]; T[:H + 40] = np.where(Y[..., None] < -2, o, T[:H + 40] * f + o * (1 - f)); T = T.clip(0, 255).astype(np.uint8); cv2.imwrite(LF + '/room/sp_tall.png', T)
    # in front of the walls: whatever differs from the smooth paint
    m = np.ones(T.shape[:2], np.float32); q = T[EXT:].astype(np.float32); poly = lambda z: cv2.fillPoly(np.zeros(q.shape[:2], np.uint8), [np.int32([(x + ox, y) for x, y in k]) for k in z], 1) > 0; fl, fr = _wallfit(q, poly(seen_l)), _wallfit(q, poly(seen_r)); Yb, Xb = np.mgrid[0:q.shape[0]:4, 0:w:4]; side = Xb - ox < P.pl[0][3][0][0]; A_ = np.where(side[..., None], fl(Xb - 0., Yb + 0.), fr(Xb - 0., Yb + 0.)); fit = cv2.resize(A_.astype(np.float32), (w, q.shape[0]), interpolation=cv2.INTER_LINEAR); df = np.abs(q - fit).max(2); ob = np.clip((df - 14) / 26., 0, 1)
    b = poly(bench); keep = ob * b; keep = cv2.morphologyEx(keep.astype(np.float32), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m[EXT:] -= keep; yy, xx = np.mgrid[0:m.shape[0]:8, 0:w:8].astype(np.float32); g = np.exp(-np.hypot((xx - ox - 2500) / 1500, (yy - EXT - 100) / 1100) ** 1.5); m *= cv2.resize(1 - .30 * g, (w, m.shape[0]), interpolation=cv2.INTER_LINEAR)         # the window fills the shadows near it with its own light
    cv2.imwrite(LF + '/room/sp_mask.png', (cv2.GaussianBlur(m, (0, 0), 1.5) * 255).astype(np.uint8)); return T, m
class _Stage:
    """the engine asks for a room; this reel paints its own, so it gets blanks and saves the time"""
    def __init__(s): s.foc = 2240.; s.L = []
    def view(s, f, size=(960, 540), **k): w, h = size; return np.zeros((h, w, 3), np.uint8), np.full((h, w), 26., np.float32), np.dstack([np.zeros((h, w, 2), np.float32), np.full((h, w), -1, np.float32)]), []
class Ground:
    def __init__(s): s.ox = json.load(open(LF + '/stage.json'))['ox']; s.tall = cv2.imread(LF + '/room/sp_tall.png'); s.mask = cv2.imread(LF + '/room/sp_mask.png', 0); s.M = np.load(LF + '/room/track.npz')['M']; s.half = cv2.resize(s.tall, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    def cam(s, f):
        """source picture of frame f -> reference pixels"""; m = s.M[min(f, len(s.M) - 1)]; return np.array([[m[0, 0], m[0, 1], 4 * m[0, 2]], [m[1, 0], m[1, 1], 4 * m[1, 2]], [0, 0, 1.]])
_G = {}
def ground():
    if 'g' not in _G: _G['g'] = Ground()
    return _G['g']
def view(T):
    """reference pixels -> canvas (2160 x 3840) at reel second T: where the real wall is right now"""; return M.VIEW(T) @ np.linalg.inv(ground().cam(M.SRCF(T)))
RAW = {}; PROPS = []           # PROPS: f(bg, T, K, A) -> bg   things of the room that move (A = reference pixels -> image)
def _room(bg, ctx):
    T, K = ctx['T'], ctx['K']; G = ground(); V = view(T); W, H = ctx['size']; A = np.diag([K, K, 1.]) @ V; raw = RAW.get('im'); y0 = M.VIEW(T)[1, 2] * K; o = raw if raw is not None and raw.shape[:2] == (H, W) else ctx['him']
    if y0 > 1:                                                              # above his picture the room goes on
        n = int(min(H, y0 + 130 * K * M.VIEW(T)[0, 0] + 2)); sc = A[0, 0]; tx, k = (G.half, 2.) if sc < .6 else (G.tall, 1.); B = A @ np.array([[1, 0, -G.ox], [0, 1, -EXT], [0, 0, 1.]]) @ np.diag([k, k, 1.]); up = cv2.warpAffine(tx, np.float32(B[:2]), (W, n), flags=cv2.INTER_AREA if B[0, 0] < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); a = np.clip((np.arange(n) - y0 - 1) / (120 * K * M.VIEW(T)[0, 0]), 0, 1); a = (a * a * (3 - 2 * a)).astype(np.float32)[:, None, None]
        j0, j1 = int(min(H - 2, y0 + 4)), int(min(H, max(y0 + 60 * K * M.VIEW(T)[0, 0], y0 + 7))); mm = 1 - ctx['matte'][j0:j1]; r = ((o[j0:j1].astype(np.float32) * mm[..., None]).sum(0) + 1) / ((up[j0:min(j1, n)].astype(np.float32) * mm[:min(j1, n) - j0, :, None]).sum(0) + 1); q = cv2.GaussianBlur(np.pad(r[None].astype(np.float32), ((0, 0), (W, W), (0, 0)), 'reflect'), (0, 0), W * .12)[:, W:-W]; up = up * np.clip(q, .8, 1.2); o = np.concatenate([(up * (1 - a) + o[:n].astype(np.float32) * a).clip(0, 255).astype(np.uint8), o[n:]])
    for f in PROPS: o = f(o, T, K, A)
    now = [(a, b, f) for a, b, f in SCENES if a <= T < b]; at_ = lambda t: [x for a, b, f in now for x in (f(min(b - 1e-4, max(a, t))) or [])]; L = at_(T)
    if any(x['kind'] == 'lamp' for x in L):
        lamp_ = lambda q: next(x for x in q if x['kind'] == 'lamp'); lm = lamp_(L); d = .25 / F; L1, L2 = at_(T - d), at_(T + d); run = float(np.linalg.norm(lamp_(L2)['p'] - lamp_(L1)['p'])); n = int(np.clip(run / .025, 1, 6))
        if n == 1: S = shade(L, V, K, ctx['matte'], (L1, L2))
        else: S = sum(shade(at_(T + ((j + .5) / n - .5) * 2 * d), V, K, ctx['matte']) for j in range(n)) / n                 # the sun itself runs
        B = A @ np.array([[1, 0, -G.ox], [0, 1, -EXT], [0, 0, 1.]]); key = tuple(np.round(B.ravel(), 2)); 
        if _RG.get('mk') != key: _RG['mk'] = key; _RG['m'] = cv2.warpAffine(G.mask, np.float32(B[:2]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        S = S * _RG['m'] * lm['a']; o = (o.astype(np.float32) * (1 - S[..., None] * np.float32(DENS))).clip(0, 255).astype(np.uint8)
    return o
def lay(bg, im, B, a=1., gain=None):
    """a picture (BGR, or BGRA with its own edge) laid over the frame by the 2 x 3 matrix B, only where it falls"""
    h, w = im.shape[:2]; q = np.array([(0, 0, 1), (w, 0, 1), (w, h, 1), (0, h, 1.)]) @ np.asarray(B).T; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = min(bg.shape[1], int(np.ceil(q[:, 0].max())) + 1), min(bg.shape[0], int(np.ceil(q[:, 1].max())) + 1)
    if x1 - x0 < 2 or y1 - y0 < 2 or a <= 0: return bg
    C = np.float32(B).copy(); C[:, 2] -= (x0, y0); s = float(np.hypot(C[0, 0], C[1, 0]))
    if s < .55: im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); C = C @ np.float32([[2, 0, .5], [0, 2, .5], [0, 0, 1]])
    if im.shape[2] == 4: pm = im.astype(np.float32); al = pm[..., 3:] / 255; z = cv2.warpAffine(np.dstack([pm[..., :3] * al, al]), C, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); c, m = z[..., :3], z[..., 3:] * a; c = c * a
    else: c = cv2.warpAffine(im, C, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = cv2.warpAffine(np.full((im.shape[0], im.shape[1]), 1., np.float32), C, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None] * a; c = c * m
    if gain is not None: c = c * np.float32(gain)
    bg = bg.copy(); r = bg[y0:y1, x0:x1].astype(np.float32); bg[y0:y1, x0:x1] = (r * (1 - m) + c + .5).clip(0, 255).astype(np.uint8); return bg
DENS = (.40, .455, .48)       # what is missing in the deepest shade, blue green red: the room's own shadows are bluish
def install():
    """hook into the engine (once per reel)"""
    if RAW.get('on'): return
    RAW['on'] = 1; comp = M.compose; M._R['r'] = _Stage()
    def compose(im, m, T, K, raw=None): RAW['im'] = im if raw is None else raw; return comp(im, m, T, K, raw)
    M.compose = compose; M.HOOKS['room'].append(_room)
# ---------------------------------------------------------------- acting
def alive(p, t, seed=0, a=1.):
    """nobody stands still: breath, weight from one leg to the other, a head that looks about a little"""
    s = lambda f, q: math.sin(t * f + seed * 1.7 + q); h = p['head']; return but(p, lean=p['lean'] + a * .7 * s(1.55, 0), twist=p['twist'] + a * 1.2 * s(.53, 1), side=p['side'] + a * .7 * s(.41, 2), hipx=p['hipx'] + (a * .010 * s(.47, 3) if p['sit'] is None else 0.), head=(h[0] + a * (2.6 * s(.61, 4) + 1.4 * s(1.37, 5)), h[1] + a * 1.3 * s(.83, 6), h[2] + a * 1.0 * s(.71, 7)))
def stroll(t, t0, path, to, v=1.25, stride=.68, frm=None, arms=1.):
    """walks along path [(x, z), ...] from second t0 at v m/s and ends in pose `to` (its own at and yaw count at the end). frm = pose he starts from when he was standing"""
    P = np.array(path, float); d = np.hypot(*np.diff(P, axis=0).T); D_ = float(d.sum()); L = np.r_[0, np.cumsum(d)]; T = D_ / v + .5; u = cl((t - t0) / T); r = .5 / T                    # speeds up for a quarter second, slows down over the same
    def dist(u): a = r / 2; vm = 1 / (1 - a); return D_ * (vm * u * u / (2 * a) if u < a else vm * (u - a / 2) if u < 1 - a else 1 - vm * (1 - u) ** 2 / (2 * a))
    s = dist(u); at = (float(np.interp(s, L, P[:, 0])), float(np.interp(s, L, P[:, 1]))); q = np.array([np.interp(min(D_, s + .22), L, P[:, k]) - np.interp(max(0, s - .22), L, P[:, k]) for k in (0, 1)]); yaw = math.degrees(math.atan2(q[0], q[1])); w = dict(to); g = min(cl((t - t0) / .3), cl((t0 + T - t) / .3)); walking = pose(at=at, yaw=yaw, walk=s / stride, stride=stride, lean=3., head=(0., 2., 0.), gait=ease(g), arms=arms * ease(g), L=('b', .23, .02, .06), R=('b', -.23, .02, .06))
    for k in ('L', 'R', 'dL', 'dR', 'fL', 'fR', 'eL', 'eR'):
        if k in to.get('carry', ()): walking[k] = to[k]
    near = lambda a, b: a + (b - a + 180) % 360 - 180
    e = ease((t - (t0 + T - .55)) / .75); w['yaw'] = near(yaw, to['yaw']); w['at'] = to['at'] if e >= 1 else tuple(lerp(at[k], to['at'][k], e) for k in (0, 1)); o = blend(walking, w, e)
    if frm is not None: e = ease((t - t0 + .15) / .5); o = blend(but(frm, at=at, yaw=near(yaw, frm['yaw'])), o, e)
    return o
def cast_px(X, lp):
    """where the shadow of a room point falls: reference pixel"""
    P = place(); X, L = np.asarray(X, float), np.asarray(lp, float); d = X - L; t = min((t for t in ((q - n @ L) / (n @ d) if abs(n @ d) > 1e-9 else 1e9 for _, n, q, _ in P.pl[:2]) if t > 0), default=1.); return P.px(L + d * t)[0]
def aim(x, y, lp, Z):
    """the room point, Z metres in front of the lens, whose shadow falls on reference pixel (x, y): put a hand there and its shadow touches that spot of the wall"""
    L = np.asarray(lp, float); X = place().hit(x, y); k = (L[2] - Z) / (L[2] - X[2]); return tuple(float(v) for v in L + (X - L) * k)
def _cast(V_, lp):
    """many room points at once -> reference pixels of their shadows on the two walls"""
    P = place(); L = np.asarray(lp, float); d = V_ - L; t = np.full(len(d), 1e9)
    for _, n, q, _ in P.pl[:2]: a = d @ n; k = np.where(np.abs(a) > 1e-9, (q - n @ L) / np.where(np.abs(a) > 1e-9, a, 1), 1e9); t = np.where((k > 0) & (k < t), k, t)
    return P.px(L + d * t[:, None])
_OUT = {}
def outlines(who, lp, front=(), dash=34., gap=17., low=1e4):
    """dashed pen lines where somebody is missing: who = [(key, name, pose), ...] nearest first -> {key: [dash, ...]} in reference pixels. front = [(name, pose)] real shadows that stand before them. dash, gap in units of 4 reference pixels, nothing is drawn below reference height `low`"""
    k = (tuple(w[0] for w in who), tuple(lp)); global _L
    if k in _OUT: return _OUT[k]
    if _L is None: _L = _lib()
    q = 4.; oy = 1000.; W, H = 960, 790; PM = np.float32([[1 / q, 0, 0, 0], [0, 1 / q, 0, oy / q], [0, 0, 0, 1]])
    def mask(name, p):
        o, f, _ = skinned(name, p); xy = _cast(o.astype(float), lp); v = np.ascontiguousarray(np.c_[xy, np.ones(len(xy))], np.float32); Z = np.zeros((H, W), np.float32); _L.raster(len(v), _p(v), len(f), _p(f), _p(PM), W, H, _p(Z), _p(np.empty_like(v))); return cv2.morphologyEx(np.uint8(Z > 0), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cov = np.zeros((H, W), np.uint8); out = {}
    for n, p in front: cov |= cv2.dilate(mask(n, p), np.ones((9, 9), np.uint8))
    for key, n, p in who:
        m = mask(n, p); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); g = np.exp(-(np.arange(-9, 10) / 3.4) ** 2); g /= g.sum(); c = np.stack([np.convolve(np.r_[c[-9:, i], c[:, i], c[:9, i]], g, 'valid') for i in (0, 1)], 1); i0 = int(np.argmax(c[:, 1] * 1. - c[:, 0] * .2)); c = np.roll(c, -i0, 0); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; D_ = []; a = 0.
        while a < L_[-1] - 4:
            u = np.linspace(a, min(a + dash, L_[-1]), 10); d = np.stack([np.interp(u, L_, c[:, j]) for j in (0, 1)], 1); x, y = d[:, 0].astype(int).clip(0, W - 1), d[:, 1].astype(int).clip(0, H - 1)
            if cov[y, x].mean() < .3 and d[:, 1].max() < min(H - 4, (low + oy) / q): D_.append(d * q - (0, oy))
            a += dash + gap
        out[key] = D_; cov |= m
    _OUT[k] = out; return out
def dashes(c, D_, p, w=9., col=None):
    """the dashes of one outline, drawn up to p"""
    n = p * len(D_); V = view(c.T); th = w * M.VIEW(c.T)[0, 0] * c.K; col = INK if col is None else col
    if n <= 0: return
    Q = [((np.c_[d, np.ones(len(d))] @ V.T)[:, :2] if i < int(n) else (np.c_[d, np.ones(len(d))] @ V.T)[:max(2, int(np.ceil((n - int(n)) * len(d)))), :2]) for i, d in enumerate(D_[:int(np.ceil(n))])]
    c._do(lambda im: cv2.polylines(im, [np.round(q * c.K * 16).astype(np.int32) for q in Q], False, col, max(1, int(round(th))), cv2.LINE_AA, 4))
INK = (46, 40, 36)
def stand(x, scale, lp):
    """where somebody has to stand so that his shadow falls at reference pixel x and is `scale` pixels per metre big: near the lamp it is large and soft, at the wall small and sharp"""
    X = place().hit(x, 1207.); m = max(1.04, scale * -X[2] / place().f); Z = lp[2] - (lp[2] - X[2]) / m; k = (lp[2] - Z) / (lp[2] - X[2]); return (float(lp[0] + (X[0] - lp[0]) * k), float(Z))
def on_wall(c, side, u, y, w, h):
    """four canvas corners (tl tr br bl) of an upright patch on the left / right wall: centre u metres from the corner, y above the floor"""
    P = place(); g = 1 if side == 'l' else -1; q = P.px([P.wall(side, u + g * w / 2, 0, y + h / 2), P.wall(side, u - g * w / 2, 0, y + h / 2), P.wall(side, u - g * w / 2, 0, y - h / 2), P.wall(side, u + g * w / 2, 0, y - h / 2)]); return (np.c_[q, np.ones(4)] @ view(c.T).T)[:, :2]
def label(c, text, side, u, y, cap=.15, p=1., e=0., col=INK):
    """a word written on the real wall with a dark marker, cap = height of the capitals in metres"""
    a, _ = M.lettering(text.upper(), 150); h = cap * a.shape[0] / (150 * 1.36); c.words(text, on_wall(c, side, u, y, h * a.shape[1] / a.shape[0], h), p, col, e=e)
def ink(c, side, P_, p=1., w=11, col=INK, seed=3):
    """a pen line on the wall through (u, y) points in metres"""
    P = place(); q = P.px([P.wall(side, u, 0, y) for u, y in P_]); q = (np.c_[q, np.ones(len(q))] @ view(c.T).T)[:, :2]; c.pen(q, col, w * M.VIEW(c.T)[0, 0], p, seed)
# things in their hands: each gives (points, triangles) from the solved body
_BX = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); _BF = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
def boxes(*b): """boxes (centre, size, R) as one thing"""; return np.concatenate([(_BX * np.array(s)) @ np.asarray(R).T + np.array(c) for c, s, R in b]), np.concatenate([_BF + 8 * i for i in range(len(b))])
def rod(P, r, n=8):
    """a round bar through room points"""
    P = np.asarray(P, float); V = []
    for i in range(len(P)): a = nz(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); u = nz(np.cross(a, (0, 1, .01) if abs(a[1]) < .9 else (1, 0, 0))); v = np.cross(a, u); V += [P[i] + (r[i] if np.ndim(r) else r) * (math.cos(k) * u + math.sin(k) * v) for k in np.arange(n) * 2 * math.pi / n]
    return np.array(V), np.array([q for i in range(len(P) - 1) for k in range(n) for q in ((i * n + k, i * n + (k + 1) % n, (i + 1) * n + k), (i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))] + [(0, k, k + 1) for k in range(1, n - 1)] + [((len(P) - 1) * n, (len(P) - 1) * n + k, (len(P) - 1) * n + k + 1) for k in range(1, n - 1)])
def ball(c, r, n=14): t = np.linspace(-math.pi / 2, math.pi / 2, 9); return rod([np.array(c, float) + (0, math.sin(q) * r, 0) for q in t], [max(1e-3, math.cos(q) * r) for q in t], n)
def palm(st, side):
    """-> where a thing sits in the hand, and its axes (fingers, palm outward, thumb side)"""
    b, R, P, p = st; i = b.b['hand' + side]; H = b.H; k = nz(R[i] @ (H[b.b['f31' + side]] - H[i])); w = nz(R[i] @ (H[b.b['f21' + side]] - H[b.b['f51' + side]])); n = nz(np.cross(k, w)) * (1 if side == 'L' else -1); return P[i] + k * .085 + n * .02, k, n, w
def case(side='R', size=(.40, .29, .09), sway=0.):
    def f(st): c, k, n, w = palm(st, side); p = st[3]; Y = Ry(rad(p['yaw'] + 90)) @ Rz(sway); q = c + (0, -.03, 0); return boxes((q + Y @ np.array((0, -.055 - size[1] / 2, 0)), size, Y), (q + Y @ np.array((-.07, -.03, 0)), (.015, .05, .03), Y), (q + Y @ np.array((.07, -.03, 0)), (.015, .05, .03), Y), (q, (.15, .018, .03), Y))
    return f
def card(side='R', size=(.075, .155, .012), out=.0, along=.03, tilt=0.):
    """a flat thing held in the hand: phone, calculator, sheet of paper. size = across, along the fingers, thickness"""
    def f(st): c, k, n, w = palm(st, side); a = axang(n, tilt); k, w = a @ k, a @ w; return boxes((c + k * along + n * out, size, np.stack([w, k, n], 1)))
    return f
def pen(side='R', l=.15): return lambda st: (lambda c, k, n, w: rod([c + k * .02 + w * .02 - (k * .2 - w * .8 + n * .2) * -.05, c + k * .07 - w * .02 + n * .02 + (k * .55 - w * .65) * (l - .05)], .006))(*palm(st, side))
def stool(at, h=.56, legs=.0):
    """a clinic stool: seat, column, five feet on castors"""
    x, z = at; o = [rod([(x, h - .07, z), (x, h - .06, z), (x, h - .01, z), (x, h, z)], [.15, .175, .175, .16], 20), rod([(x, .08, z), (x, h - .06, z)], .022)]
    for k in range(5): a = legs + k * 2 * math.pi / 5; e = np.array((x + .26 * math.sin(a), .055, z + .26 * math.cos(a))); o += [rod([(x, .10, z), e], .014, 6), ball(e - (0, .028, 0), .027, 8)]
    n = np.cumsum([0] + [len(v) for v, _ in o]); return np.concatenate([v for v, _ in o]), np.concatenate([f + k for (_, f), k in zip(o, n)])
def check(name, t0=0., t1=1e9):
    """every frame of a reel, shadows only: does a patch of wall change in one single frame (a pop), or there and back (a flicker)? flow_meter.py cannot see light. What he hides does not count"""
    sys.path[:0] = [HERE + '/../reels_motion']; import vert as V, time; sys.modules['vert'] = V; V.load(name); R = V.R; cuts = {q[0] for q in R['seg']}; a, b = int(t0 * F), min(R['n'], int(t1 * F)); Q = []; ms = 0.; K = .125
    for i in range(a, b):
        T = i / F; L = [x for p, q, f in SCENES if p <= T < q for x in (f(T) or [])]; t = time.process_time(); S = shade(L, view(T), K) if any(x['kind'] == 'lamp' for x in L) else np.zeros((480, 270), np.float32); ms += time.process_time() - t; h = M.head(T); w = h['right'] - h['left']; cv2.ellipse(S, (int(h['x'] * K), int((h['top'] + w * .68) * K)), (int(w * .5 * K), int(w * .68 * K)), 0, 0, 360, 0., -1); cv2.rectangle(S, (int((h['x'] - w * 1.15) * K), int((h['top'] + w * 1.62) * K)), (int((h['x'] + w * 1.15) * K), 480), 0., -1); Q.append(cv2.resize(S, (18, 32), interpolation=cv2.INTER_AREA))
    d = np.diff(np.array(Q), axis=0); n = np.abs(d); out = []
    for k in range(1, len(d) - 2):
        i = a + k + 1
        if {i - 1, i, i + 1, i + 2} & cuts: continue
        pop = float((n[k] * (np.maximum(n[k - 1], n[k + 1]) < .10 * 1.)).max()); fl = float((np.minimum(n[k], n[k + 1]) * (d[k] * d[k + 1] < 0) * (np.maximum(n[k - 1], n[k + 2]) < .04)).max())
        if pop > .22 or fl > .10: out.append((round(i / F, 2), round(pop, 2), round(fl, 2)))
    print(f'{name} {a / F:.1f}-{b / F:.1f} s: {ms / max(1, b - a) * 1e3:.0f} ms a frame at 270 x 480 | (second, pop, flicker):', out or 'none')
if __name__ == '__main__' and sys.argv[1:2] == ['check']: import shadow_people as _me; _me.check(sys.argv[2], *map(float, sys.argv[3:5]))
