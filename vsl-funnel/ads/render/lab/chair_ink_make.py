"""One white office chair and one long table for the pen (metres; the chair looks towards -y, origin on the floor under its stem).  $BPY chair_ink_make.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_ink_make import *
def pad(name, size, r, loc, rot=(0, 0, 0), bend=0., n=10, **kw):
    """a cushion: box with round corners in its face (radius r), thin soft edge, bent round the sitter by `bend` metres"""
    w, h, d = size; P = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    bm = bmesh.new(); L = []
    for y, s in ((-d / 2, .955), (-d / 2 + .012, 1.), (d / 2 - .012, 1.), (d / 2, .955)): L.append([bm.verts.new((x * s, y, z * (1 - (1 - s) * w / h))) for x, z in P])
    k = len(P)
    for a, b in zip(L, L[1:]): [bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i])) for i in range(k)]
    # faces as grids of strips so that a bend stays round
    for row, flip in ((L[0], False), (L[-1], True)):
        q = [row[(i + n // 2) % k] for i in range(k)]; f = bm.faces.new(q if not flip else q[::-1]); bmesh.ops.triangulate(bm, faces=[f])
    if bend:
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > .12], cuts=5)
        for v in bm.verts: v.co.y -= bend * (v.co.x / (w / 2)) ** 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); return put(bpy.data.objects.new(name, m), loc, rot, **{'crease': 50, **kw})
def chair():
    new(); R = .30
    for i in range(5): a = math.radians(90 + 72 * i); tube(f'leg{i}', [(.03 * math.cos(a), .03 * math.sin(a), .125), (R * math.cos(a), R * math.sin(a), .085)], .020, radii=[1.25, .8], res=2, k=.75)
    for i in range(5): a = math.radians(90 + 72 * i); ball(f'wheel{i}', .036, (R * math.cos(a), R * math.sin(a), .038), n=2, k=.75)
    lathe('stem', [(.045, .10), (.045, .17), (.026, .18), (.026, .43)], 16, k=.8)
    pad('seat', (.52, .50, .085), .11, (0, -.02, .485), (math.pi / 2, 0, 0))
    t = math.radians(-9); pad('back', (.48, .58, .055), .10, (0, .245, .86), (t, 0, 0), bend=.045)
    for s in (-1, 1): tube(f'arm{"lr"[s > 0]}', [(s * .25, .10, .47), (s * .305, .10, .50), (s * .31, .10, .66), (s * .31, .06, .69), (s * .31, -.17, .69)], .017, res=2, k=.75)
    tube('spine', [(0, .12, .44), (0, .27, .46), (0, .275, .60)], .024, res=2, k=.75); export('nb_chair')
def table(L=4.0, W=1.1, name='nb_table'):
    new(); box('top', (W, L, .045), (0, 0, .74)); [box(f'foot{i}', (.055, .055, .70), (a * (W / 2 - .12), b * (L / 2 - .30), .355), k=.7) for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; export(name)
chair(); table()
