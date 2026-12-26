"""PBR sanity check for exported maps: value ranges, dead-flat roughness, broken normals.

python check_textures.py --basecolor x_basecolor.png --orm x_orm.png --normal x_normal_gl.png
(or: blender -b -P check_textures.py -- ...). Ranges follow Adobe's PBR guide; they are guides, not laws."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
p = argparse.ArgumentParser(); [p.add_argument("--" + k) for k in ("basecolor", "orm", "roughness", "metallic", "normal")]; A = p.parse_args(argv()); bad = 0
def load(f):
    i = bpy.data.images.load(os.path.abspath(f)); i.colorspace_settings.name = "Non-Color"; return pixels(i)
def say(ok, what, d, warn=False):
    global bad; bad += not ok and not warn; print(f"[{'PASS' if ok else 'WARN' if warn else 'FAIL'}] {what} - {d}")
orm = load(A.orm) if A.orm else None; rough = load(A.roughness)[:, :, 0] if A.roughness else orm[:, :, 1] if orm is not None else None; metal = load(A.metallic)[:, :, 0] if A.metallic else orm[:, :, 2] if orm is not None else None
used = None
if A.normal:
    raw = load(A.normal)[:, :, :3]; n = raw * 2 - 1; used = np.abs(raw - (.5, .5, 1)).max(2) > .002; l = np.linalg.norm(n, axis=2)
    say(abs(l.mean() - 1) < .03, "normal length", f"mean {l.mean():.3f}"); say((n[:, :, 2] < 0).mean() < .001, "normal points outward", f"{(n[:, :, 2] < 0).mean():.2%} backward texels"); print("[NOT CHECKED] normal Y direction (OpenGL/DirectX) - look at a known bump lit from one side in the engine")
if rough is not None:
    r = rough[rough > .002]; a, b = np.percentile(r, [5, 95]) if r.size else (0, 0); say(b - a > .06, "roughness varies", f"p5-p95 = {a:.2f}-{b:.2f}" + ("" if b - a > .06 else " (flat roughness is the main cause of the plastic look)"), True)
if metal is not None: g = ((metal > .1) & (metal < .9)).mean(); say(g < .1, "metallic mostly binary", f"{g:.1%} in-between texels", True)
if A.basecolor:
    c = load(A.basecolor)[:, :, :3] * 255; Y = c.max(2); cov = Y > .5
    if metal is None or metal.shape != Y.shape: print("[NOT CHECKED] base colour ranges - need a metallic map of the same size")
    else:
        d, m = cov & (metal < .1), cov & (metal > .9)
        if d.any(): say((Y[d] < 30).mean() < .02 and (Y[d] > 240).mean() < .02, "dielectric base colour 30-240 sRGB", f"{(Y[d] < 30).mean():.1%} darker, {(Y[d] > 240).mean():.1%} brighter", True)
        if m.any(): say((Y[m] < 170).mean() < .05, "metal base colour >= ~180 sRGB", f"{(Y[m] < 170).mean():.1%} too dark (oxidised/heat-tinted metal may be legitimate)", True)
sys.exit(1 if bad else 0)
