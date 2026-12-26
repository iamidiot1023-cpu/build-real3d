"""Geometry / UV / scale audit. Reports PASS, FAIL, WARN and NOT CHECKED - never "looks good".

blender -b asset.blend -P audit_asset.py -- [--objects A B] [--budget-tris 20000] [--tex-res 2048]
                                            [--td 1024] [--expect-size X Y Z] [--json out.json]
python audit_asset.py --input asset.glb ...            (with the bpy wheel)
Run it on the GAME mesh, not on the high poly. Check hard-edge/UV splits on the .blend: exported files
no longer store sharp edges, so that check passes trivially there."""
import sys, os, json, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import bmesh

p = argparse.ArgumentParser()
p.add_argument("--input"); p.add_argument("--objects", nargs="*")
p.add_argument("--budget-tris", type=int); p.add_argument("--tex-res", type=int, default=2048)
p.add_argument("--td", type=float, help="target texel density, px/m")
p.add_argument("--td-tolerance", type=float, default=0.25)
p.add_argument("--expect-size", type=float, nargs=3, help="real-world size in metres")
p.add_argument("--overlap-max-tris", type=int, default=60000); p.add_argument("--json")
A = p.parse_args(argv()); open_input(A.input)
objs = pick_meshes(A.objects)
if not objs: raise SystemExit("no mesh objects to audit")
dg = bpy.context.evaluated_depsgraph_get()
res = []
def add(status, obj, check, detail=""): res.append(dict(status=status, object=obj, check=check, detail=detail))

def overlap_ratio(tris, n=512):
    """Fraction of covered UV texels hit by more than one triangle (texel-centre sampling)."""
    cnt = np.zeros((n, n), np.uint16)
    for t in tris * n:
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int), n)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-9: continue
        u = ((X-a[0])*(c[1]-a[1]) - (Y-a[1])*(c[0]-a[0])) / d; v = ((b[0]-a[0])*(Y-a[1]) - (b[1]-a[1])*(X-a[0])) / d
        cnt[y0:y1, x0:x1] += (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4)
    cov = (cnt > 0).sum()
    return (cnt > 1).sum() / max(cov, 1), cov / (n * n)

total = 0; dens = {}
for o in objs:
    N = o.name; ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    nt = len(me.loop_triangles); total += nt
    if nt == 0: add("FAIL", N, "geometry", "no faces"); ev.to_mesh_clear(); continue
    s = o.matrix_world.to_scale()
    add("PASS" if all(abs(abs(x) - 1) < 1e-4 for x in s) else "FAIL", N, "scale applied", "scale=(%.4g, %.4g, %.4g)" % tuple(s))
    if o.matrix_world.determinant() < 0: add("FAIL", N, "negative scale", "mirrored transform flips normals and tangents")
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bm.normal_update()
    ng = sum(len(f.verts) > 4 for f in bm.faces)
    add("PASS" if ng == 0 else "WARN", N, "n-gons", f"{ng} (triangulate before baking/export)")
    loose = sum(not v.link_faces for v in bm.verts); add("PASS" if not loose else "FAIL", N, "loose vertices", str(loose))
    zero = sum(f.calc_area() < 1e-12 for f in bm.faces); add("PASS" if not zero else "FAIL", N, "zero-area faces", str(zero))
    # exported files split vertices at seams, so test topology on a welded copy
    wb = bm.copy(); bmesh.ops.remove_doubles(wb, verts=wb.verts[:], dist=1e-6)
    over = sum(len(e.link_faces) > 2 for e in wb.edges); add("PASS" if not over else "FAIL", N, "edges with 3+ faces", str(over))
    flip = sum(len(e.link_faces) == 2 and not e.is_contiguous for e in wb.edges)
    add("PASS" if not flip else "FAIL", N, "consistent winding", f"{flip} edges between opposite-facing faces")
    open_e = sum(len(e.link_faces) == 1 for e in wb.edges)
    if open_e: add("WARN", N, "open boundary edges", f"{open_e} (fine for cards/hidden backs, otherwise a hole)")
    else:
        vol = wb.calc_volume(signed=True); add("PASS" if vol > 0 else "FAIL", N, "normals face outward", f"signed volume {vol:.3g} m3")
    wb.free()
    uv = bm.loops.layers.uv.active
    if not uv: add("FAIL", N, "UV map", "missing")
    else:
        hard = nosplit = 0
        for e in bm.edges:
            if len(e.link_faces) != 2: continue
            f, g = e.link_faces
            if e.smooth and f.smooth and g.smooth: continue
            if f.normal.angle(g.normal, 0) < math.radians(1): continue
            hard += 1
            def at(face, vert): return next(l for l in face.loops if l.vert == vert)[uv].uv
            if all((at(f, v) - at(g, v)).length < 1e-5 for v in e.verts): nosplit += 1
        add("PASS" if not nosplit else "FAIL", N, "hard edges have UV splits", f"{nosplit} of {hard} hard edges are not split")
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); 
        T = np.array([[l[uv].uv[:] for l in f.loops] for f in bm.faces]); W = np.array([f.calc_area() for f in bm.faces])
        d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; U = np.abs(d1[:, 0]*d2[:, 1] - d1[:, 1]*d2[:, 0]) / 2
        out = ((T < -1e-4) | (T > 1 + 1e-4)).any()
        add("WARN" if out else "PASS", N, "UVs inside 0-1", "outside (ok only for tiling, trims or UDIM)" if out else "")
        deg = (U < 1e-12) & (W > 1e-10); add("PASS" if not deg.any() else "FAIL", N, "UV area not collapsed", f"{int(deg.sum())} triangles")
        ok = (W > 1e-10) & (U > 1e-12)
        if ok.any():
            td = np.sqrt(U[ok] / W[ok]) * A.tex_res; w = W[ok]; k = np.argsort(td); c = np.cumsum(w[k]) / w.sum()
            q = lambda f: float(td[k][min(np.searchsorted(c, f), len(td) - 1)])
            lo, mid, hi = q(.05), q(.5), q(.95); dens[N] = mid
            add("PASS" if hi / lo < 1.6 else "WARN", N, "texel density even", f"p5/p50/p95 = {lo:.0f}/{mid:.0f}/{hi:.0f} px/m at {A.tex_res}px")
            if A.td: add("PASS" if abs(mid / A.td - 1) <= A.td_tolerance else "FAIL", N, "texel density target", f"{mid:.0f} vs {A.td:.0f} px/m")
        if len(T) <= A.overlap_max_tris:
            r, cov = overlap_ratio(T); add("PASS" if r < 0.005 else "WARN", N, "UV overlap", f"{r:.1%} of covered texels; UV space used {cov:.0%}")
        else: add("NOT CHECKED", N, "UV overlap", f"{len(T)} tris > --overlap-max-tris")
    if not [m for m in o.data.materials if m]: add("WARN", N, "material assigned", "none")
    bm.free(); ev.to_mesh_clear()

lo, hi = world_bounds(objs); size = hi - lo
if A.expect_size:
    e = np.array(A.expect_size); bad = np.abs(size / e - 1).max()
    add("PASS" if bad < .05 else "FAIL", "*", "real-world size", f"{np.round(size, 4).tolist()} m, expected {e.tolist()}")
else: add("NOT CHECKED", "*", "real-world size", f"measured {np.round(size, 4).tolist()} m; pass --expect-size to verify")
if A.budget_tris: add("PASS" if total <= A.budget_tris else "FAIL", "*", "triangle budget", f"{total} / {A.budget_tris}")
else: add("NOT CHECKED", "*", "triangle budget", f"{total} tris; pass --budget-tris")
if len(dens) > 1:
    r = max(dens.values()) / min(dens.values()); add("PASS" if r < 1.6 else "WARN", "*", "density across objects", f"max/min = {r:.2f}")
add("NOT CHECKED", "*", "visual quality", "numbers cannot judge this - render with review_render.py and look")
for r in res: print(f"[{r['status']:<11}] {r['object']}: {r['check']} - {r['detail']}")
n = {s: sum(r["status"] == s for r in res) for s in ("PASS", "FAIL", "WARN", "NOT CHECKED")}; print("SUMMARY", n)
if A.json: json.dump(dict(summary=n, results=res), open(A.json, "w"), indent=1)
sys.exit(1 if n["FAIL"] else 0)
