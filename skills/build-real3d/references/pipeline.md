# Core pipeline (static asset)

```
Requirements → Reference → Blockout → High poly → Low poly → UVs → Bake → Texture → Engine check → Deliver
```

## 1. Requirements
Write down: budget (tris, texture sets/resolution), texel density target, engine, camera distance, deadline. Example from a published AAA-style prop breakdown: one 4K texture set and ~20k triangles.

## 2. Reference (see `research.md` for how)
Collect it all before modeling. It is used most during texturing, so include material, wear and close-up shots, not only overall shape.

## 3. Blockout
- Set units first: Scene Properties → Units → Metric, Unit Scale 1.0 (1 unit = 1 m).
- Primitives plus non-destructive modifiers. Silhouette, proportions, major forms only. No details.
- Put a 1.8 m human scale dummy or a 1 m cube in the scene.
- Take a break and look again with fresh eyes; fix proportions now because they get expensive later.
- Get feedback early (Polycount, Blender Artists, Discord).

## 4. High poly
- Only **shading** matters on the high poly, not topology.
- Methods: subdivision modeling, Boolean + Bevel modifier, remesh + polish ("lazy remesh"), sculpting (Sculpt Mode / Multires), or CAD-style.
- Use at least two bevel widths: a base width for large and medium parts and a thinner one for bolts, pins and rivets. A single wide bevel destroys small parts.
- **Bevel without modeling it:** Blender's Bevel shader node rounds edges in shading only (Cycles only, slow). Good for baking onto clean hard-surface parts; it does not change the silhouette.
- Check shading with a glossy/reflective MatCap; it exposes pinches and wobbles.
- Don't model detail that a normal map, decal or texture stamp can carry (small screws, text, fine scratches).

## 5. Low poly (game mesh)
- Priority: silhouette → shading → everything else.
- Every edge must earn its place: silhouette, shading support, deformation, or UV/material split.
- Triangles are fine in game meshes. Avoid n-gons on the final mesh.
- Start from the blockout or retopologize the high poly (Shrinkwrap modifier + snapping, or retopo add-ons).
- Clean before baking: no n-gons, zero-length edges, flipped normals, locked/odd custom normals, concave faces.

## 6. UVs
- Put a UV split on every hard (sharp) edge — prevents bake artifacts. The reverse is not needed: a UV seam may stay smooth.
- Give hidden or rarely seen shells less space. One published weapon used 50% scale for hidden shells and 30% for briefly visible ones.
- Straighten islands to horizontal/vertical where possible (packs better, fewer jaggies).
- No unintended overlaps; leave padding between islands.
- Use a checker texture to find stretching and uneven density.
- Keep texel density uniform (targets in `materials.md`). Orient islands for directional materials (wood grain, brushed metal) consistently.
- Overlap/stack identical parts only where it won't show (mirrored text or unique wear breaks).

## 7. Baking
Choose Blender (free) or Substance Painter / Marmoset Toolbag (common in industry).

**Blender (Cycles) bake checklist**
- Render engine: Cycles. Bake panel: Render Properties → Bake.
- Low poly needs a UV map and a material with an **Image Texture node selected (active)** holding the target image. Normal/roughness/metallic/AO targets must be set to **Non-Color**.
- Enable **Selected to Active**: select the high poly(s), then the low poly last (active). Rays cast from the low poly inward toward the high poly.
- Use **Cage** (+ Cage Extrusion or a custom cage object with identical topology) or, without a cage, tune **Max Ray Distance**. Too small → missing detail; too large → projection errors from neighboring parts.
- **Margin**: set enough pixels so mipmaps don't bleed seams (rule of thumb: roughly 8–16 px at 2K, more at 4K). Try the "Adjacent Faces" margin type, which fills from neighboring faces across seams, and compare with "Extend."
- Many separate high-poly objects cost memory; joining the high-poly parts before baking helps avoid crashes.
- Bake from a **triangulated** low poly (Triangulate modifier applied or exported triangulated) so tangents match the engine.
- Explode the model (move parts apart) or bake parts separately when pieces project onto each other.
- **Skewed details** come from averaged vertex normals: rays leave at an angle near the edges of large flat faces. Add supporting loops or bevels near the edges, tessellate a copy for the bake, or use a baker with skew correction.
- **Waviness** comes from too few segments against a rounder high poly: add segments.
- DIFFUSE bakes are black on metals. Route base color and metallic through Emission and bake EMIT (`bake_maps.py` does this).
- Fill empty texture space with a neutral color, or black bleeds in through mipmaps.
- Do a quick low-resolution test bake early; inspect every part for skewing, wavy edges and seam lines before final bakes.
- Name pairs `part_low` / `part_high` — Substance Painter and Marmoset use the suffixes for automatic bake groups.
- Typical maps: Normal (tangent space), AO, Curvature, Thickness, Position, ID/material mask, Height.
- Blender bakes **OpenGL (Y+) normal maps**. See `engine-handoff.md` for engines that expect DirectX.

## 8. Texturing
- Tools: Substance 3D Painter (industry default), Blender texture paint + node materials, ArmorPaint (alternative).
- Order (most published breakdowns agree): base materials → check under several lights → stamps/small details → large gradients/color variation → wear, dirt, rust → scratches, dust. Get the base material right first — it carries most of the look.
- When learning, build materials layer by layer instead of dropping in smart materials; understand what each layer does.
- Export 16-bit PNG where precision matters (normal, height); match the engine's channel packing (`engine-handoff.md`).
- Match color management between the painting tool and the engine.

## 9. Engine check and delivery
- Import into the target engine and check under the game's lighting, at gameplay camera distance, plus close-up.
- Deliver: working .blend, exported FBX (or glTF/OBJ), textures in a tidy folder structure, and a short readme with dimensions, tris, texel density and texture list.
- Portfolio extras: multiple angles, turntable, wireframe and UV renders. Lighting matters most, then composition.


## Common failure → likely cause

| Symptom | Likely cause / fix |
|---|---|
| Model looks like plastic / CG | Uniform roughness, no imperfections, oversaturated color, sharp edges |
| Seams visible on normal map | Hard edge without UV split, too little margin, untriangulated mesh, tangent mismatch |
| Wavy lines on cylinders in bake | Too few low-poly segments or bad cage; add supporting geometry or adjust cage |
| Details floating/skewed | Ray distance/cage too large or crossing parts; explode the bake |
| Lighting looks inverted in Unreal | OpenGL normal map not flipped to DirectX |
| Blurry part next to sharp part | Inconsistent texel density |
| Shading pinches on low poly | Missing sharp edges/split normals, or weighted normals not exported |
| Export looks flat/untextured | Procedural nodes were not baked, or maps not wired to the Principled BSDF |
| Wrong size in engine | Unapplied scale, unit mismatch, wrong FBX scale option |


