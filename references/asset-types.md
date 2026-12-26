# Branches by asset type

## 1. Hard-surface (mechs, suits, weapons, vehicles)
Three main workflows — pick per asset:

| Workflow | How | Best for |
|---|---|---|
| High → low bake | Detailed high poly baked onto a clean low poly | Tight budgets, lots of small detail |
| Mid-poly / bevel + custom normals | Real (often 1-segment) bevels on the game mesh + **Weighted Normal** modifier (or Bevel modifier with **Harden Normals**) for clean shading; detail from tiling textures, decals, trims | Large hard-surface objects, architecture, Unreal 5 projects, fast iteration |
| Lazy remesh | Boolean/kitbash → Voxel Remesh → smooth/polish → decimate or bake | Organic-industrial shapes, quick high polys |

Blender notes:
- Bevel modifier driven by vertex groups or bevel weights keeps curves editable; non-destructive stacks are preferred by pro hard-surface artists.
- Since Blender **4.1**, the old "Auto Smooth" checkbox is gone; use **Shade Auto Smooth / the Smooth by Angle modifier** and mark sharp edges. Tutorials showing the Auto Smooth checkbox are pre-4.1 — adapt them.
- Keep the Weighted Normal modifier (with Keep Sharp) after Bevel in the stack, and check the export includes custom normals.
- Common paid add-ons in pro breakdowns: Hard Ops, Boxcutter, MACHIN3tools, UVPackmaster. All optional — confirm the user owns them before writing steps around them.
- Turned parts (nozzles, rings, shafts) show concentric lathe marks; sheet metal shows bend radii and slight waviness; molded plastic shows parting lines and draft; printed metal is grainy and matte except where it was machined. Pick the mark from how the part is made.
- Shader edge wear removes no material, so a close-up silhouette still looks perfectly sharp. For hero close-ups, cut chips into the high-poly geometry (small Boolean cutters or sculpting), then bake.
- Small jet engines as reference: published material on real jet suits mentions printed aluminium, titanium and polymer parts. Keep a clear intake lip, visible wall thickness, flange with bolts, mount band, fuel and sensor lines with fittings, and a heat-tinted nozzle.
- Realism details: panel gaps with depth, fasteners, chamfers on every exposed edge, material breaks (paint over metal, rubber seals, decals/stencils), wear at contact points, heat discoloration near engines/exhausts.

## 2. Characters (realistic humans, creatures, clothing)
- Sculpt forms (primary → secondary → tertiary). Skin pores and wrinkles usually come from scanned displacement/skin maps or detail brushes, layered over sculpted forms.
- **Retopology must support deformation**: edge loops around eyes and mouth, through shoulders, elbows, knees; quads in deforming areas; enough loops for clean unwrapping and rigging.
- Split into several texture sets (e.g., head, upper body, lower body, accessories) for detail where it counts.
- **Hair for real-time = hair cards.** Render strand textures (in Blender: generate a groom with the hair curves system and bake/render it onto a card atlas), then place cards in layers: main volume → breakup → flyaways/hairline transitions. Keep texture and card flow in the same direction, or you'll need a flow map. Blender-specific card tooling changes often — verify the current add-on/geometry-nodes approach before recommending one.
- Work in real units: an adult eyeball is about 23–24 mm across and pupils are typically 62–65 mm apart (from an artist breakdown; people vary). Wrong iris size is a common cause of the uncanny look.
- Faces are not symmetrical. Break symmetry in shape, skin color and hair before calling it done.
- Skin shading: subsurface scattering in the engine, a roughness map with oily/dry zones, subtle color zones (redder nose/ears/cheeks), and specular breakup from pores. Plastic-looking skin usually means uniform roughness and no SSS.
- Roughness rises inside pores and wrinkles. Use a cavity map for them; fine pores usually need a tiling detail normal on top of the base normal.
- Peach fuzz (short, almost invisible facial hair) softens the edge of the face in close-ups.
- Eyes: separate cornea (glossy, refractive) and iris; wet line meshes help realism.
- Clothing: simulate or sculpt folds driven by gravity and tension; fabric weave from tiling detail normals.

## 3. Environments and props
- **Modular kits** on a grid (e.g., 1 m / 2 m / 4 m pieces) with consistent pivots.
- **Tiling textures** for large surfaces; **trim sheets** (strips of tiling detail on one atlas) to texture many meshes with one material. Rule: no single-object-specific detail in a trim sheet. Model with edge flow that lines up with trim strips.
- Break repetition with vertex painting (blend layers like moss/dirt/damage), RGB masks, decals and overlay masks.
- Hero props get unique bakes; background props share trims and tiling materials.
- Vary rotation, scale and tint of repeated pieces; sink objects slightly into the ground and add contact dirt so that nothing floats.
- Scale storytelling: wear and grime follow gravity, water flow, foot traffic and touch.

## 4. Scanned assets (photogrammetry)
- **RealityScan** (Epic; formerly RealityCapture): desktop is free for students, educators and businesses under USD 1M annual revenue; the mobile app is free. Re-check terms before use.
- Shoot under soft, even light (overcast or diffuse), with lots of overlap and no motion blur, covering every side.
- Pipeline: reconstruct → clean → make a low poly (retopo/decimate) → bake the scan's detail and color onto it → remove baked-in lighting from the color ("de-lighting") → fix to PBR ranges.
- Blender 5.3 added native Gaussian Splat support; splats are a different representation from polygon meshes — confirm the engine supports them before choosing that route.


## 5. Shortcuts from free libraries (check licenses)

| Source | License (as of Dec 2026) | Notes |
|---|---|---|
| Poly Haven (textures, HDRIs, models) | CC0 — any use, commercial included | Don't claim authorship or re-license |
| ambientCG | CC0 | Textures and materials |
| Quixel Megascans on Fab | Made free again in Nov 2026 under the Fab Standard License (any engine/tool) | Read the license at download time; terms have changed several times |

Use library scans as base materials and still customize (wear, color, story) so the asset doesn't look stock.


