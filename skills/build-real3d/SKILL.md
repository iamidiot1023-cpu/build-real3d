---
name: build-real3d
description: Use when making, improving or reviewing ultra-realistic 3D models in Blender for real-time games (hard-surface, characters, environments, props), when a model looks fake or like plastic, or when researching techniques or gathering reference for one.
---

# Build Real 3D (Blender → game engine)

Realism is not one trick. It comes from correct shape and scale, rounded edges that catch light, believable materials with explainable imperfections, and **looking at renders critically and fixing what gives it away, several times**. The first version is never the final version.

Checked December 2026 against Blender 5.3.1. Bundled scripts were run with the `bpy` 5.3.1 wheel on Linux (CPU). Not tested: Windows, GPU rendering, older Blender versions, and import into Unity or Unreal.

## Files - read only what the task needs

| File | Read it when |
|---|---|
| `references/pipeline.md` | Making any asset: blockout, high/low poly, UV, bake, plus symptom → cause table |
| `references/materials.md` | Any texturing or shading: measured values, layer order, how wear and roughness really behave |
| `references/asset-types.md` | Hard-surface, characters, environments, photogrammetry specifics |
| `references/blender-scripting.md` | Before writing ANY Blender Python: 5.x API changes, modeling recipes, script pitfalls |
| `references/engine-handoff.md` | Exporting to Unity, Unreal or Godot |
| `references/research.md` | Finding techniques, or reference for the subject |

| Script | Does |
|---|---|
| `scripts/review_render.py` | Silhouette, clay, studio, overcast, sun, macro and grazing-light renders + contact sheet |
| `scripts/audit_asset.py` | Scale, normals, UV, texel density, overlap, budget. PASS / FAIL / WARN / NOT CHECKED |
| `scripts/realistic_material.py` | Layered material builder: edge wear, cavity dirt, 3-scale roughness, lathe marks |
| `scripts/bake_maps.py` | High→low bake, base color/ORM/Unity mask/both normal conventions, GLB |
| `scripts/check_textures.py` | PBR ranges, flat roughness, broken normal maps |

`<skill>` below means the folder that holds this file.

Run: `blender -b asset.blend -P <skill>/scripts/audit_asset.py -- --tex-res 2048` or, with the wheel, `python <skill>/scripts/audit_asset.py --input asset.blend`. Each file's header lists its options. No script saves over the source file.

---

## Step 0. Load what is already known

1. **Project memory.** Look for earlier lessons before planning: `CLAUDE.md` in the project, your own memory for this project (in Claude Code, `MEMORY.md` and its topic files), and any notes, build scripts or changelogs beside the .blend. Look for past mistakes, chosen scale and style, engine, naming and rejected looks. Memory records what was true then: re-verify version-specific claims. If there is none or it can't be read, say so and carry on.
2. **Existing model?** Back it up first, render it with `review_render.py`, and list what looks fake before changing anything. Improve it; don't rebuild it without agreement.
3. **Ask only what is still unknown and would force a redo:** target engine; closest camera distance; triangle and texture budget; does it deform; real object or fictional; whose assets and which licenses are allowed; paid tools or Blender only. If no one can answer, take the conservative reading and state it at the top.

## Step 1. Reference, then a parts sheet

- Collect real photos first (`research.md`): silhouette, dimensions, construction, close-ups, wear. **Never model from memory of what a thing looks like.** If there is no reference, say the result is a guess.
- For each part write: name, real size in mm, position, material, **how it was made** (turned, milled, sheet metal, molded, cast, printed, sewn), **how it is attached**, and **where it gets touched, heated, wet or dirty**. Those last three columns generate nearly every convincing detail.
- Check the sheet by arithmetic (fits? overlaps? wall thickness?) before opening Blender. It is the cheapest place to catch errors.
- For fictional machines, borrow each part from a real analog and keep its engineering logic: load paths, cable routes, access to fasteners, airflow, clearance for moving parts.

## Step 2. Build in gates - do not pass a gate until it looks right

| Gate | Look at | Pass when |
|---|---|---|
| A. Blockout | `--sets silhouette` beside the reference | Recognizable from the outline alone; dimensions match the sheet |
| B. Form | `--sets clay` | Reads as the real object in gray: no floating or intersecting parts, highlights flow cleanly, every visible edge catches light |
| C. Material | `--sets studio overcast sun` | Each material is identifiable without color; holds up in all three lights |
| D. Close-up | `--sets macro` at 2-3 important points | Detail at every scale; nothing looks like repeated noise |
| E. Game asset | Same views of the **exported** file | Matches the high poly at the game's camera distance; audit has no FAIL |

If gate B fails, textures will not save it. Go back.

Render cheaply while iterating: one set, one view, `--res 480 --samples 32`. Bevel and AO nodes make Cycles slow: on a 2-core CPU a close-up at 480 px took about 1 minute and a full sheet several. `--gpu` falls back to CPU correctly, but rendering on a real GPU is untested.

## Step 3. The critique loop (this is what makes the difference)

After every meaningful change:

1. Render, then **open the image and look**. A script that ran without errors proves nothing about appearance.
2. Put it beside the reference and answer: *"One of these is a photo. What three things give the other one away?"* Name exact places: "the rim highlight is one unbroken line", not "needs more realism".
3. Fix the biggest giveaway first, in this order: **proportion → missing construction (gaps, fasteners, thickness) → edges → roughness → color → wear → tiny detail.**
4. Render the same view again and compare. Keep the change only if it is better.
5. Repeat until the three remaining giveaways are minor, usually 3-6 rounds. If the same fix fails three times, change the approach.

You are biased toward your own work. If the user allows subagents, let a fresh one judge only the images and the reference. Otherwise look again at a mirrored or thumbnail version.

### The usual giveaways

| Giveaway | Fix |
|---|---|
| Razor-sharp edges | Bevel every visible edge; use a **smaller width on small parts**, since one width for everything swallows bolts |
| One roughness value per material | Break it up at large, medium and fine scale. This is the main cause of the plastic look |
| Wear as an even line along every edge | Real wear comes in patches where things touch. Leave long stretches untouched |
| Cloudy blotches on metal | Generic noise is too strong. Replace it with the **manufacturing mark**: lathe rings, brushing, milling, casting grain |
| Dirt everywhere, or parts turning black | Dirt belongs in cavities and below leaks; shorten the AO distance between closely packed parts |
| Surfaces perfectly flat, gaps all equal | Slight waviness, tiny rotation differences between bolts, small gap variation |
| Parts just touching or intersecting | Show how they join: gap, gasket, weld bead, flange, screw |
| Paper-thin shells | Give openings visible wall thickness |
| Same detail density everywhere | Cluster detail around function; leave quiet areas |
| Saturated or pure black/white color | Use measured values (`materials.md`) |
| Fine up close, noisy at a distance | Check from about 3 m (big shapes and contrast read) and 5 m (small noise disappears) |
| Good only under one light | Test three lights; fix the material, not the light |

## Step 4. Game version

Follow `pipeline.md`. The rules most often broken:
- **Depth you can see from the side stays geometry.** In our bake test on a 20 cm box, a pocket only 2 mm deep and 4 mm rivet heads already looked flat from a close three-quarter view. Threads, engraved lines and distant small details survive in a normal map.
- Bake and export the **same triangulated mesh** (`bake_maps.py` does this).
- Procedural node materials do not export. Bake them.
- Audit both the low poly and the re-imported export.

## Step 5. Verify and report

Run `audit_asset.py`, `check_textures.py` and `review_render.py` on the exported file, and look at the sheet.

Report: result first → what changed → **passed / failed / not checked** → remaining problems, including the giveaways still visible. Attach the contact sheet. Numbers cannot prove something looks real, and a Blender render is not the engine: ask the user to check in the real engine at gameplay distance. Never say "finished" or "no problems" for something that was not checked.

Then offer to save the lessons to project memory: what looked fake, what fixed it, and the scale, material and bevel values that worked. Keep tuning numbers in one named block in the build script so that they are easy to change.

## Legal

Reference is for study. Don't copy other artists' work, brand logos or copyrighted photos into the asset. Record the license of every texture and model used.

## Goes stale fast - re-check

Blender UI/API, Nanite and Unity packing, FBX behavior, and the licenses and prices of libraries and tools.
