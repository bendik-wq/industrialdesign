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
    p = dict(at=(0., -3.), yaw=0., h=0., sit=None, lean=0., side=0., twist=0., head=(0., 0., 0.), hipx=0., L=('b', .22, -.06, .05), R=('b', -.22, -.06, .05), eL=(.5, -.3, -.8), eR=(-.5, -.3, -.8), dL=None, dR=None, fL=(.25, .3, .35, .4, .45), fR=(.25, .3, .35, .4, .45), footL=(.10, 0., .0), footR=(-.10, 0., .0), toeL=8., toeR=-8., walk=None, stride=.62, a=1., k=1., shrug=0.); p.update(k); return p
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
        w = p['walk'] % 2.; s_ = p['stride']; g = p.get('gait', 1.)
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
        T = sum(w * (fr_[f][0] @ np.array(v) / 1. + fr_[f][1]) for w, f, v in _tg(p[s])); swing = np.array((0, .02 * abs(sw), -sg * sw * .20)) if p['walk'] is not None and p.get('arms', 1.) else 0.; T = T + (yaw @ swing * p.get('arms', 1.) if p['walk'] is not None else 0.)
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
