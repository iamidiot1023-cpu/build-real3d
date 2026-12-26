"""Bake high -> low (or a procedural material onto the mesh's own UVs) and export a game-ready GLB.

blender -b asset.blend -P bake_maps.py -- --low Crate_low --high Crate_high [Bolts_high ...] --res 2048 --out textures
Omit --high to bake the low poly's own procedural material.
Writes: *_basecolor.png (sRGB 8-bit), *_normal_gl.png + *_normal_dx.png (16-bit), *_orm.png (R=AO G=rough B=metal),
        *_unity_mask.png (R=metal G=AO B=0 A=smoothness), *.glb (triangulated exactly like the bake). Source file is never saved."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

p = argparse.ArgumentParser(); p.add_argument("--input"); p.add_argument("--low", required=True); p.add_argument("--high", nargs="*", default=[])
p.add_argument("--res", type=int, default=2048); p.add_argument("--samples", type=int, default=16); p.add_argument("--ao-samples", type=int, default=128)
p.add_argument("--extrusion", type=float, help="cage extrusion in metres (default 1%% of the diagonal)")
p.add_argument("--max-ray", type=float, help="default 2x extrusion"); p.add_argument("--margin", type=int); p.add_argument("--out", default="textures"); p.add_argument("--no-glb", action="store_true"); p.add_argument("--gpu", action="store_true")
A = p.parse_args(argv()); open_input(A.input); os.makedirs(A.out, exist_ok=True); sc = bpy.context.scene
src = pick_meshes([A.low])[0]; highs = pick_meshes(A.high) if A.high else []
if not src.data.uv_layers.active: raise SystemExit(f"{A.low} has no UV map")
diag = float(np.linalg.norm(np.subtract(*world_bounds([src])[::-1]))); ext = A.extrusion if A.extrusion is not None else diag * .01
ray = A.max_ray if A.max_ray is not None else ext * 2; margin = A.margin or max(4, A.res // 128)
# 1) freeze modifiers and triangulate, so bake mesh == exported mesh
tri = src.modifiers.new("_tri", "TRIANGULATE"); tri.keep_custom_normals = True
dg = bpy.context.evaluated_depsgraph_get(); low = src.copy(); low.data = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); low.modifiers.clear(); low.name = A.low + "_bake"
sc.collection.objects.link(low); src.modifiers.remove(tri)
bpy.context.view_layer.update()
for o in sc.objects: o.hide_render = o is not low and o not in highs
src.hide_render = src not in highs
sc.render.engine = "CYCLES"; sc.cycles.use_denoising = False
if A.gpu: use_gpu()
img = bpy.data.images.new("_bake", A.res, A.res, float_buffer=True, alpha=True); img.colorspace_settings.name = "Non-Color"
targets = highs or [low]
if highs:
    bm = bpy.data.materials.new("_target"); low.data.materials.clear(); low.data.materials.append(bm)
    low.data.polygons.foreach_set("material_index", np.zeros(len(low.data.polygons), np.int32))
else:
    if not [m for m in low.data.materials if m]: raise SystemExit("no --high and the low poly has no material")
    for i, m in enumerate(low.data.materials):
        if m: low.data.materials[i] = m.copy()
for m in low.data.materials:
    if m: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n; n.select = True
bpy.ops.object.select_all(action="DESELECT")
for o in highs: o.hide_set(False); o.select_set(True)
low.select_set(True); bpy.context.view_layer.objects.active = low

def bake(kind, samples, **kw):
    sc.cycles.samples = samples; img.generated_color = (0, 0, 0, 0)
    if highs: kw.update(use_selected_to_active=True, use_cage=True, cage_extrusion=ext, max_ray_distance=ray)
    bpy.ops.object.bake(type=kind, margin=margin, margin_type="ADJACENT_FACES", use_clear=True, target="IMAGE_TEXTURES", save_mode="INTERNAL", **kw)
    return pixels(img).copy()

def bake_input(socket, default):
    """DIFFUSE bakes are black on metals, so route one Principled input through Emission and bake EMIT instead."""
    undo, seen = [], set()
    for o in targets:
        for m in o.data.materials:
            if not m or m.name in seen: continue
            seen.add(m.name); t = m.node_tree; out = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None); b = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not (out and b): print("WARNING: no Principled BSDF in", m.name, "-", socket, "will be wrong there"); continue
            old = out.inputs[0].links[0].from_socket if out.inputs[0].links else None; e = t.nodes.new("ShaderNodeEmission"); s = b.inputs[socket]
            if s.links: t.links.new(s.links[0].from_socket, e.inputs[0])
            else: v = s.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
            t.links.new(e.outputs[0], out.inputs[0]); undo.append((t, out, old, e))
    a = bake("EMIT", A.samples)
    for t, out, old, e in undo:
        if old: t.links.new(old, out.inputs[0])
        t.nodes.remove(e)
    return a[:, :, :3]

nrm = bake("NORMAL", A.samples, normal_space="TANGENT")[:, :, :3]; ao = bake("AO", A.ao_samples)[:, :, :1]
base, metal, rough = bake_input("Base Color", 0), bake_input("Metallic", 0)[:, :, :1], bake_input("Roughness", 0)[:, :, :1]
# empty texels: Blender leaves normals at (.5,.5,1) there, so detect coverage from the other passes
hit = np.dstack([ao, rough, base]).max(2) > 1e-4
if not hit.any(): raise SystemExit("nothing was baked - check UVs, extrusion and object names")
nrm[~hit] = (.5, .5, 1); ao[~hit] = 1
base[~hit] = base[hit].mean(0); rough[~hit] = rough[hit].mean(); metal[~hit] = np.rint(metal[hit].mean())  # neutral fill, so mipmaps do not pull in black
f = lambda s: os.path.join(A.out, f"{A.low}_{s}.png"); dx = nrm.copy(); dx[:, :, 1] = 1 - dx[:, :, 1]
write_png(f("normal_gl"), nrm, 16); write_png(f("normal_dx"), dx, 16); write_png(f("basecolor"), srgb_encode(base)); write_png(f("orm"), np.dstack([ao, rough, metal])); write_png(f("unity_mask"), np.dstack([metal, ao, np.zeros_like(ao), 1 - rough]))
length = np.linalg.norm(nrm[hit] * 2 - 1, axis=1); back = (nrm[hit][:, 2] < .5).mean()
print(f"bake: {len(low.data.polygons)} tris, extrusion {ext:.4g} m, ray {ray:.4g} m, margin {margin}px, texels written {hit.mean():.1%}")
print(f"normal: mean length {length.mean():.3f} (expect ~1), backward-facing texels {back:.2%} (expect 0; otherwise fix cage or split the parts)")
print(f"roughness p5/p50/p95 = {np.round(np.percentile(rough[hit], [5, 50, 95]), 3).tolist()}")
if not A.no_glb:
    m = bpy.data.materials.new(A.low); m.use_backface_culling = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    def tex(s, cs): n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.abspath(f(s))); n.image.colorspace_settings.name = cs; return n.outputs[0]
    t.links.new(tex("basecolor", "sRGB"), b.inputs["Base Color"]); sep = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(tex("orm", "Non-Color"), sep.inputs[0]); t.links.new(sep.outputs[1], b.inputs["Roughness"]); t.links.new(sep.outputs[2], b.inputs["Metallic"])
    nm = t.nodes.new("ShaderNodeNormalMap"); t.links.new(tex("normal_gl", "Non-Color"), nm.inputs["Color"]); t.links.new(nm.outputs[0], b.inputs["Normal"])
    g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", socket_type="NodeSocketFloat"); gn = t.nodes.new("ShaderNodeGroup"); gn.node_tree = g; t.links.new(sep.outputs[0], gn.inputs[0])
    low.data.materials.clear(); low.data.materials.append(m); low.data.polygons.foreach_set("material_index", np.zeros(len(low.data.polygons), np.int32)); low.name = A.low + "_game"
    bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); bpy.context.view_layer.objects.active = low
    glb = os.path.abspath(os.path.join(A.out, A.low + ".glb")); bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_tangents=True, export_apply=False); print("wrote", glb)
