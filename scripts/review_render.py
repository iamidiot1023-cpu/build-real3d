"""Render the asset the way a critic would look at it, then READ the images.

blender -b asset.blend -P review_render.py -- --out review [--objects A B] [--res 640] [--samples 48]
    [--sets silhouette clay studio overcast sun macro] [--views front side back three_quarter] [--hdri sky.exr]
    [--macro X Y Z]  (world-space point to inspect up close) [--macro-size 0.05] [--front Y-] [--gpu]
The scene file is never saved. Existing lights and cameras are ignored."""
import sys, os, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
from mathutils import Vector, Matrix

ALL = ["silhouette", "clay", "studio", "overcast", "sun", "macro"]
VIEWS = {"front": (0, 4), "side": (90, 4), "back": (180, 4), "three_quarter": (35, 18), "top": (0, 85), "low": (-35, -12)}
p = argparse.ArgumentParser()
p.add_argument("--input"); p.add_argument("--objects", nargs="*"); p.add_argument("--out", default="review")
p.add_argument("--res", type=int, default=640); p.add_argument("--samples", type=int, default=48)
p.add_argument("--sets", nargs="*", default=ALL, choices=ALL); p.add_argument("--views", nargs="*", default=["front", "side", "back", "three_quarter"], choices=list(VIEWS))
p.add_argument("--lens", type=float, default=85); p.add_argument("--hdri"); p.add_argument("--macro", type=float, nargs=3)
p.add_argument("--macro-size", type=float); p.add_argument("--front", default="Y-", choices=["Y-", "Y+", "X-", "X+"], help="axis the front of the asset faces")
p.add_argument("--gpu", action="store_true"); p.add_argument("--exposure", type=float, default=0.0); p.add_argument("--view-transform", default="AgX")
A = p.parse_args(argv()); open_input(A.input); objs = pick_meshes(A.objects)
if not objs: raise SystemExit("nothing to render")
os.makedirs(A.out, exist_ok=True); sc = bpy.context.scene
for o in sc.objects:
    if o not in objs: o.hide_render = True
lo, hi = world_bounds(objs); C = Vector((lo + hi) / 2); R = float(np.linalg.norm(hi - lo)) / 2
r = sc.render; r.engine = "CYCLES"; r.resolution_x = r.resolution_y = A.res; r.resolution_percentage = 100
r.image_settings.file_format = "PNG"; r.film_transparent = False

if A.gpu: use_gpu()
sc.cycles.samples = A.samples; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .04
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3
sc.view_settings.view_transform = A.view_transform; sc.view_settings.look = "None"; sc.view_settings.gamma = 1
cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = A.lens; cam.data.clip_start = R * 1e-3; cam.data.clip_end = R * 200
turn = {"Y-": 0, "X+": 90, "Y+": 180, "X-": 270}[A.front]

def look(ob, pos, target):
    ob.matrix_world = Matrix.Translation(pos) @ (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
def direction(az, el):
    a, e = math.radians(az + turn), math.radians(el); return Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
def aim(az, el, target=C, radius=R):
    fov = 2 * math.atan(cam.data.sensor_width / 2 / A.lens); look(cam, Vector(target) + direction(az, el) * radius / math.sin(fov / 2) * 1.04, target)

def mat(name, build):
    m = bpy.data.materials.new(name); t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); build(t, o); return m
def _emit(t, o): e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1); t.links.new(e.outputs[0], o.inputs[0])
def _bsdf(col, rough):
    def f(t, o):
        b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; t.links.new(b.outputs[0], o.inputs[0])
    return f
BLACK, CLAY, FLOOR = mat("_black", _emit), mat("_clay", _bsdf((.35,)*3, .35)), mat("_floor", _bsdf((.18,)*3, .6))
fm = bpy.data.meshes.new("_floor"); s = R * 40; z = float(lo[2]) - R * 1e-3
fm.from_pydata([(C.x-s, C.y-s, z), (C.x+s, C.y-s, z), (C.x+s, C.y+s, z), (C.x-s, C.y+s, z)], [], [(0, 1, 2, 3)]); fm.materials.append(FLOOR)
floor = bpy.data.objects.new("_floor", fm); sc.collection.objects.link(floor)
lights = []
def clear():
    while lights: bpy.data.objects.remove(lights.pop(), do_unlink=True)
def area(az, el, dist, sx, sy, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("_a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx*R, sy*R; l.energy = power * R * R; l.color = col
    o = bpy.data.objects.new("_a", l); sc.collection.objects.link(o); look(o, C + direction(az, el) * dist * R, C); lights.append(o)
def sun(az, el, power, angle, col):
    l = bpy.data.lights.new("_s", "SUN"); l.energy, l.angle, l.color = power, math.radians(angle), col
    o = bpy.data.objects.new("_s", l); sc.collection.objects.link(o); look(o, C + direction(az, el) * R * 5, C); lights.append(o)
world = bpy.data.worlds.new("_w"); sc.world = world
def sky(top, horizon, ground, strength=1.0, hdri=False):
    t = world.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputWorld"); b = t.nodes.new("ShaderNodeBackground"); b.inputs[1].default_value = strength; t.links.new(b.outputs[0], o.inputs[0])
    if hdri and A.hdri:
        e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.abspath(A.hdri)); t.links.new(e.outputs[0], b.inputs[0]); return
    g, x, c = (t.nodes.new(n) for n in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB")); m = t.nodes.new("ShaderNodeMapRange"); m.inputs[1].default_value = -1
    t.links.new(g.outputs["Position"], x.inputs[0]); t.links.new(x.outputs[2], m.inputs[0]); t.links.new(m.outputs[0], c.inputs[0]); t.links.new(c.outputs[0], b.inputs[0])
    e = c.color_ramp.elements; e[0].position, e[0].color = .47, (*ground, 1); e[1].position, e[1].color = .53, (*horizon, 1); n = e.new(1.0); n.color = (*top, 1)

vl = bpy.context.view_layer; sheet = []
def shoot(tag, over=None, use_floor=True, exposure=0.0):
    sc.cycles.samples = min(A.samples, 16) if over is BLACK else A.samples; vl.material_override = over; floor.hide_render = not use_floor; sc.view_settings.exposure = A.exposure + exposure
    r.filepath = os.path.abspath(os.path.join(A.out, tag + ".png")); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath, check_existing=False); im.colorspace_settings.name = "Non-Color"; sheet.append(pixels(im)[:, :, :3].copy()); bpy.data.images.remove(im); print("wrote", r.filepath)
def studio():
    clear(); sky((.05,)*3, (.09,)*3, (.03,)*3); area(-50, 45, 5, 2.6, 2.6, 260, (1, .97, .93)); area(70, 15, 5, .5, 4, 90, (.9, .95, 1)); area(165, 40, 5, 3, .6, 160)
if "silhouette" in A.sets:
    clear(); sky((1,)*3, (1,)*3, (1,)*3); vt = sc.view_settings.view_transform; sc.view_settings.view_transform = "Standard"
    for v in A.views: aim(*VIEWS[v]); shoot("silhouette_" + v, BLACK, False)
    sc.view_settings.view_transform = vt
if "clay" in A.sets:
    studio()
    for v in A.views: aim(*VIEWS[v]); shoot("clay_" + v, CLAY)
if "studio" in A.sets:
    studio()
    for v in A.views: aim(*VIEWS[v]); shoot("studio_" + v)
if "overcast" in A.sets: clear(); sky((.85, .92, 1), (1, 1, 1), (.2, .19, .18), 1, True); aim(*VIEWS["three_quarter"]); shoot("overcast")
if "sun" in A.sets: clear(); sky((.16, .32, .75), (.55, .65, .8), (.12, .11, .1), .8); sun(-60, 28, 5, .53, (1, .86, .7)); aim(*VIEWS["three_quarter"]); shoot("sun", exposure=-.5)
if "macro" in A.sets:
    studio(); T = Vector(A.macro) if A.macro else C + direction(*VIEWS["three_quarter"]) * R * .3; cam.data.clip_start = R * 1e-4
    ms = (A.macro_size or R * .5) / 2; aim(30, 20, T, ms); shoot("macro_studio")
    clear(); sky((.01,)*3, (.01,)*3, (.01,)*3); area(118, 8, 4, .6, .6, 260); shoot("macro_grazing")
n = max(len(A.views), 2); h = A.res; rows = math.ceil(len(sheet) / n); S = np.full((rows*h, n*h, 3), .1, np.float32)
for i, a in enumerate(sheet): y = rows - 1 - i // n; x = i % n; S[y*h:(y+1)*h, x*h:(x+1)*h] = a
write_png(os.path.join(A.out, "_sheet.png"), S); print("wrote", os.path.join(A.out, "_sheet.png"), "- open it and compare against the reference")
