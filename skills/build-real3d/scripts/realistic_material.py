"""Layered procedural materials that avoid the "CG plastic" look. Import it from a build script:

    import sys; sys.path.insert(0, "<skill>/scripts")
    from realistic_material import build, PRESETS
    obj.data.materials.append(build("arm_paint", "painted_metal", color=(0.05,0.06,0.07), wear=0.5))

smudge (0-1) scales handling marks: metals show it far more than paint, so keep it low there. dirt_dist (m) is how
far cavity dirt reaches: set it well below the gap between closely packed parts (blades, fins) or they turn black. turned="Y" adds lathe marks around
that object axis (rings, nozzles, shafts). Use wear=0 on parts thinner than ~3x bevel.
All sizes are metres in object space, so apply scale first. The edge-wear and dirt masks use the Bevel and
AO nodes: CYCLES ONLY. Bake them (bake_maps.py) before going to EEVEE or a game engine.
color/metal are linear RGB. Presets are starting points - replace the numbers with ones read from reference."""
import bpy

PRESETS = {  # base: what the surface is; metal: what shows where the coating is worn off (None = no metal below)
 "painted_metal":  dict(color=(.045,.05,.055), metallic=0, rough=.42, metal=(.60,.58,.55), wear=.5, dirt=.5, wave=.00004, grain=.00001, grain_size=.0006, bevel=.0012),
 "bare_aluminum":  dict(color=(.90,.91,.92), metallic=1, rough=.34, metal=None, wear=.3, dirt=.5, wave=.00003, grain=.000006, grain_size=.0004, bevel=.0008, smudge=.22),
 "titanium":       dict(color=(.54,.50,.45), metallic=1, rough=.38, metal=None, wear=.3, dirt=.4, wave=.00003, grain=.000008, grain_size=.0005, bevel=.0008, smudge=.22),
 "black_polymer":  dict(color=(.018,.018,.02), metallic=0, rough=.55, metal=None, wear=.35, dirt=.5, wave=.00005, grain=.00003, grain_size=.0007, bevel=.0010),
 "rubber":         dict(color=(.023,.023,.023), metallic=0, rough=.78, metal=None, wear=.4, dirt=.8, wave=.00005, grain=.00002, grain_size=.0005, bevel=.0010),
}

def build(name, preset="painted_metal", seed=0.0, **over):
    P = {"smudge": 1.0, "dirt_dist": None, "turned": None, **PRESETS[preset], **over}; k = P["smudge"]
    unknown = set(over) - set(P) | (set(over) - {"smudge", "dirt_dist", "turned", *PRESETS[preset]})
    if unknown: raise TypeError(f"unknown material options: {sorted(unknown)}")
    m = bpy.data.materials.new(name); t = m.node_tree; N, L = t.nodes, t.links; N.clear()
    def node(kind, **props):
        n = N.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n
    def put(sock, v):
        if isinstance(v, bpy.types.NodeSocket): L.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == "RGBA": sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(op, a, b=0.0, clamp=False):
        n = node("ShaderNodeMath", operation=op, use_clamp=clamp); put(n.inputs[0], a); put(n.inputs[1], b); return n.outputs[0]
    def remap(v, a, b, c=0.0, d=1.0, smooth=True):
        n = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        for i, x in enumerate((v, a, b, c, d)): put(n.inputs[i], x)
        return n.outputs[0]
    def mix(f, a, b, blend="MIX"):
        n = node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_factor=True)
        put(n.inputs[0], f); put(n.inputs[6], a); put(n.inputs[7], b); return n.outputs[2]
    co = node("ShaderNodeTexCoord").outputs["Object"]
    def noise(size, detail=4.0, rough=.55, w=0.0, stretch=None):
        n = node("ShaderNodeTexNoise", noise_dimensions="4D"); v = co
        if stretch: q = node("ShaderNodeMapping"); L.new(co, q.inputs[0]); q.inputs["Scale"].default_value = stretch; v = q.outputs[0]
        L.new(v, n.inputs["Vector"]); n.inputs["Scale"].default_value = 1 / size; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["W"].default_value = seed + w
        return n.outputs[0]
    # --- independent breakup at three scales (large = handling/weather, mid = smudges, fine = surface finish)
    big, midn, fine = noise(.22, 3, .5, 1), noise(.035, 6, .6, 2), noise(P["grain_size"] * 6, 3, .6, 3)
    # --- masks: convex edges get worn, cavities collect dirt
    bev = node("ShaderNodeBevel", samples=4); bev.inputs["Radius"].default_value = P["bevel"]
    wide = node("ShaderNodeBevel", samples=4); wide.inputs["Radius"].default_value = P["bevel"] * 2.2
    dot = node("ShaderNodeVectorMath", operation="DOT_PRODUCT"); L.new(wide.outputs[0], dot.inputs[0]); L.new(node("ShaderNodeNewGeometry").outputs["Normal"], dot.inputs[1])
    edge = remap(math("SUBTRACT", 1.0, dot.outputs["Value"]), .004, .09)
    ao = node("ShaderNodeAmbientOcclusion", samples=4); ao.inputs["Distance"].default_value = P["dirt_dist"] or P["bevel"] * 6
    occ = ao.outputs["AO"]; convex = remap(occ, .55, .85); cavity = remap(occ, .9, .35)
    # wear comes in patches with untouched stretches between them; an even line on every edge reads as an outline shader
    patch = remap(noise(.06, 2, .5, 8), .42, .60, .20, -.02)
    chips = remap(math("ADD", math("MULTIPLY", midn, .6), math("MULTIPLY", noise(.006, 5, .65, 4), .4)), math("ADD", .62 - .22 * P["wear"], patch), math("ADD", .66 - .22 * P["wear"], patch))
    wear = math("MULTIPLY", math("MULTIPLY", edge, convex), chips, True)
    dirt = math("MULTIPLY", math("MULTIPLY", cavity, remap(big, .3, .65, .35, 1)), P["dirt"], True)
    # --- colour: never one flat value; keep the variation subtle
    col = mix(1.0, P["color"], remap(big, .3, .7, 1 - .14*k, 1 + .12*k), "MULTIPLY"); col = mix(1.0, col, remap(midn, .3, .7, 1 - .06*k, 1 + .06*k), "MULTIPLY")
    rough = math("ADD", P["rough"], remap(big, .25, .75, -.08*k, .08*k)); rough = math("ADD", rough, remap(midn, .3, .75, -.06*k, .07*k)); rough = math("ADD", rough, remap(fine, .3, .7, -.03, .03))
    # --- fine directional handling scratches: roughness only, so they show only in highlights
    scr = remap(noise(.05, 2, .5, 7, (1, 40, 40)), .66, .70); rough = math("ADD", rough, math("MULTIPLY", scr, .08))
    if P["turned"]:  # concentric lathe marks: noise that varies only along the turning axis
        ax = tuple(float(c == P["turned"].upper()) for c in "XYZ"); lathe = noise(.0007, 2, .6, 9, ax)
        rough = math("ADD", rough, remap(lathe, .3, .7, -.07, .07))
    metal = float(P["metallic"])
    if P["metal"]:
        col = mix(wear, col, P["metal"]); metal = math("ADD", wear, 0.0, True); rough = math("ADD", math("MULTIPLY", rough, math("SUBTRACT", 1.0, wear)), math("MULTIPLY", wear, .33))
    else:
        rough = math("SUBTRACT", rough, math("MULTIPLY", wear, .14))  # touched edges polish
    col = mix(dirt, col, (.055, .045, .036)); rough = math("ADD", math("MULTIPLY", rough, math("SUBTRACT", 1.0, dirt)), math("MULTIPLY", dirt, .86))
    metal = math("MULTIPLY", metal, math("SUBTRACT", 1.0, dirt))
    # --- normal: rounded edges -> slight surface waviness -> grain, with worn paint sitting lower than the coat
    def bump(h, dist, nrm):
        b = node("ShaderNodeBump"); b.inputs["Strength"].default_value = 1; b.inputs["Distance"].default_value = dist; put(b.inputs["Height"], h); L.new(nrm, b.inputs["Normal"]); return b.outputs[0]
    n = bump(noise(.03, 1, .5, 5), P["wave"], bev.outputs[0]); n = bump(noise(P["grain_size"], 2, .5, 6), P["grain"], n)
    if P["turned"]: n = bump(lathe, .000006, n)
    if P["metal"]: n = bump(math("SUBTRACT", 1.0, wear), .00006, n)
    b = node("ShaderNodeBsdfPrincipled", name="Principled BSDF"); put(b.inputs["Base Color"], col); put(b.inputs["Metallic"], metal); put(b.inputs["Roughness"], math("MINIMUM", math("MAXIMUM", rough, .08), .95)); L.new(n, b.inputs["Normal"])
    L.new(b.outputs[0], node("ShaderNodeOutputMaterial").inputs[0]); return m
