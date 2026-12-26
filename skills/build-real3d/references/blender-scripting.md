# Building with Blender Python

## Verified on Blender 5.3.1 (by running it)

| Old tutorials say | Now |
|---|---|
| `mesh.use_auto_smooth = True` | Removed. Use `bpy.ops.object.shade_auto_smooth()` (adds the "Smooth by Angle" modifier) |
| `engine = 'BLENDER_EEVEE_NEXT'` | Fails. It is `'BLENDER_EEVEE'` again |
| Boolean solver `'FAST'` | Options are `'FLOAT'`, `'EXACT'`, `'MANIFOLD'` |
| Musgrave texture node | Removed. Use Noise |
| `material.use_nodes = True` | Deprecated, to be removed in 6.0. New materials already have a node tree |
| Principled inputs "Subsurface", "Specular", "Clearcoat", "Transmission", "Emission" | "Subsurface Weight", "Specular IOR Level", "Coat Weight", "Transmission Weight", "Emission Color" |
| Weighted Normal keeps sharp edges | `keep_sharp` is **off** by default. Turn it on |
| Filmic as default view | AgX is the default |

For other versions, probe rather than guess: `[i.identifier for i in bpy.types.BooleanModifier.bl_rna.properties['solver'].enum_items]`, `[s.name for s in node.inputs]`. Look sockets up by **name**, not index, except on Mix nodes, where names repeat.

## Way of working

- **Write one re-runnable build script**, with sizes and tuning values in a named block at the top. Change the script and rebuild; don't stack fixes onto a live scene.
- One function per part, using the names from the parts sheet. Build and render part by part.
- Headless scripts are simple and repeatable. A live MCP connection is useful for nudging an open scene. In both cases, look at an image after each step.
- Save a numbered copy before every large change.
- Blender may exit with code 0 after a Python error. Add `--python-exit-code 1` before `-P`, and read the log.
- Open downloaded .blend files with `use_scripts=False`; they can contain code.
- `bpy.ops` depends on the selected/active object and mode. Prefer `bmesh` and `bpy.data`. On "context is incorrect", set the active object and mode first.
- After changing transforms, call `bpy.context.view_layer.update()` before reading `matrix_world`.

## Modeling recipes that give real-looking parts

- **Round parts (nozzles, rings, housings): lathe a closed profile** of (radius, height) points that includes the *inner* wall. That gives true thickness and a rolled lip. Use 64-128 segments on the high poly.
- **Panel gaps:** model a real groove 0.5-2 mm wide with depth, or separate shells with a gap. A dark painted line looks painted.
- **Holes and pockets:** Boolean with `MANIFOLD` when both meshes are closed (otherwise `EXACT`), then Bevel (limit by angle about 30°, 3-4 segments, `harden_normals=True`) after it. Set all faces smooth first.
- **Bevel widths (starting points):** sheet and machined edges 0.3-0.8 mm, molded plastic 1-3 mm, small bolts 0.1-0.2 mm. Exaggerate for bakes when the texel is larger than the bevel.
- **Fasteners:** model the head *and* the recess; rotate every one differently; seat it in a counterbore or on a washer.
- **Cables and hoses:** Bézier curve with bevel depth. Leave slack, avoid perfect arcs, end in a fitting, clamp every so often.
- **Blades and fins:** loft sections with changing twist and chord. They must not intersect the housing; leave a real tip gap.
- **Organic shapes:** scripts are weak here. Start from a sculpt, scan or licensed base mesh, and tell the user so, rather than faking a face from primitives.
- **Shading artifacts after Booleans** come from n-gons and long thin triangles: bevel with hardened normals, or remesh the high poly. Topology does not matter there, shading does.

## Traps

- Edge-wear bevel radius larger than the part's thickness makes thin parts look torn. Set wear to 0 on blades and foil.
- AO distance larger than the gap between neighbors blackens the whole group.
- Object-space noise is in meters only when scale is applied.
- `normals face outward` in the audit is only meaningful on closed meshes.
- Joining parts before the bake avoids setup trouble, but parts close to each other still project onto each other. Bake them separately or move them apart.
- If a check and your eyes disagree, first suspect the camera: wrong angle, clipping, or a stale image.
