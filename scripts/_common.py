"""Shared helpers. Works inside Blender (blender -b file.blend -P x.py -- args) or with the bpy wheel."""
import bpy, sys, os, struct, zlib
import numpy as np

def argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else a[1:]

def open_input(path):
    """Open .blend, or import glb/gltf/fbx/obj into an empty scene. None = use the scene that is already open."""
    if not path:
        return
    path = os.path.abspath(path)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        # use_scripts=False: never auto-run code embedded in a .blend
        bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj": bpy.ops.wm.obj_import(filepath=path)
    else: raise SystemExit(f"unsupported input: {ext}")

def pick_meshes(names=None):
    if names:
        missing = [n for n in names if n not in bpy.data.objects]
        if missing: raise SystemExit(f"objects not found: {missing}")
        return [bpy.data.objects[n] for n in names]
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]

def world_bounds(objs):
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.evaluated_get(dg).bound_box]
    a = np.array([tuple(p) for p in pts])
    return a.min(0), a.max(0)

def pixels(img):
    w, h = img.size
    a = np.empty(w * h * img.channels, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, img.channels)

def srgb_encode(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)

def write_png(path, a, bits=8):
    """a: HxWx(1|3|4) float 0..1, bottom row first (Blender order). Values are written untouched (no view transform)."""
    a = np.clip(a, 0, 1)[::-1]
    h, w, c = a.shape
    ctype = {1: 0, 3: 2, 4: 6}[c]
    d = np.rint(a * (2 ** bits - 1)).astype(">u2" if bits == 16 else "u1")
    row = d.reshape(h, -1).tobytes(); n = len(row) // h
    raw = b"".join(b"\0" + row[i * n:(i + 1) * n] for i in range(h))
    def chunk(t, b): return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, bits, ctype, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

def use_gpu():
    """Switch Cycles to the first GPU backend that works; stay on CPU (and say so) otherwise."""
    sc = bpy.context.scene
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try: pr.compute_device_type = kind
            except TypeError: continue
            pr.get_devices(); gpus = [d for d in pr.devices if d.type == kind]
            if gpus:
                for d in pr.devices: d.use = d.type == kind
                sc.cycles.device = "GPU"; print("GPU:", kind, [d.name for d in gpus]); return
    except Exception as e: print("GPU setup failed:", e)
    print("GPU: none usable, rendering on CPU")
