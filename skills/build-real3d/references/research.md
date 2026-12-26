# Research tips

## 1. Researching *how to make it* (techniques, settings, workflows)

**Use the trade vocabulary.** Searching with the right terms finds pro material instead of beginner blogs:

| Goal | Search terms |
|---|---|
| Full pipeline of a pro piece | `<subject> breakdown`, `game-ready <subject> breakdown`, `<subject> 80.lv` |
| Baking | `high to low bake`, `normal map baking artifacts`, `cage`, `skewing`, `bake groups` |
| Hard-surface | `weighted normals`, `mid poly workflow`, `bevel harden normals`, `boolean remesh workflow` |
| Characters | `retopology edge loops face`, `hair cards workflow`, `skin shader real-time`, `XYZ skin maps` |
| Environments | `trim sheet`, `modular kit`, `vertex painting blend`, `texel density` |
| Materials | `PBR guide`, `albedo range`, `roughness reference`, `<material> material breakdown` |

**Rank sources by trust (highest first):**
1. Official docs and release notes (Blender manual and developer release notes, Unreal/Unity docs, Adobe's PBR Guide).
2. Breakdowns by working professionals (80 Level, GDC talks, studio blogs, ArtStation write-ups).
3. Expert forums (Polycount Technical Talk, Blender Artists, engine forums) — good for edge cases; weigh replies by evidence.
4. Video tutorials — check the version and the author's portfolio.
5. Generic SEO or AI-tool vendor blogs — use only for leads, never as the sole source for a number or setting.

**Check the version every time.** Blender changes fast (e.g., Auto Smooth removed in 4.1; 5.x changed many panels). Note the Blender version shown in a tutorial and compare with current release notes before following steps. Same for Unreal/Unity and add-ons.

**Translate tool-specific tutorials.** Many pro breakdowns use Maya, ZBrush, Substance or Marmoset. Extract the *principle* (e.g., "seam every hard edge", "bake triangulated"), then find the Blender equivalent and verify it.

**Snowball the search.**
- Start with 3–5 varied seeds (official doc + pro breakdown + forum thread + recent article).
- Pull new terms, tool names and artist names out of each; search those next.
- Follow the references and links backward to the original source; search forward for "review / update / 2026" to catch changes.
- Stop when new searches return the same sources and claims, or when the key claim is confirmed by two independent sources.

**Treat numbers as conventions.** Texel densities, polycounts and bevel widths are project choices, not laws. Look for the reasoning, then confirm the user's target.

**Lateral-read surprising claims.** For an unfamiliar site or a bold claim, search for who wrote it and whether others agree before using it.

## 2. Researching *what to make* (reference for the subject)

**Collect these reference types:**
| Type | Purpose | Search ideas |
|---|---|---|
| Overall / silhouette | Proportions | `<subject> walkaround`, `360`, product photos |
| Orthographic / blueprints / dimensions | Accurate scale | `<subject> blueprint`, `orthographic`, `dimensions mm`, manuals, spec sheets |
| Construction / function | Plausible parts and joins | `teardown`, `disassembly`, `exploded view`, `how it's made`, repair videos |
| Close-ups / macro | Fasteners, seams, edges | `close up`, `macro`, `detail` |
| Materials and wear | Texturing | `<material> worn`, `scratched`, `rust`, `texture reference`, real photos at grazing light |
| Context / lighting | Presentation and storytelling | Photos of the object in use, in its environment |
| Quality target | What "good" looks like | Finished pieces by top artists of the same subject (study only) |

**Tips**
- Prefer real photos over renders; add `-render -3d -cgi` or search manufacturer, museum and enthusiast sites.
- Gather more than you think you need — published pro breakdowns note reference takes longer than expected and pays off most in texturing.
- **Fictional designs** (e.g., a jet suit): build credibility from real-world analogs — jet engines and nozzles, aerospace fasteners and panels, motorcycle/body armor, exoskeletons, pilot gear — and borrow their materials, wear patterns and engineering logic.
- **Read reference like a technician.** For each photo write down: where the highlight is sharp and where it spreads (roughness), which edges are bright metal, where dirt stops, which way the machining marks run, how wide the gaps are next to something of known size. These notes become the material settings.
- **Taking your own photos:** soft, even light; avoid wide-angle/fisheye distortion; shoot straight-on orthographic-like views plus angles and close-ups; include a ruler or known-size object (and a color checker for material reference).
- **Organize** in PureRef (free): one board per asset, grouped and labeled by type (shape / construction / materials / wear / style). Keep it on a second monitor or beside the Blender viewport. Separate finding references from organizing them.
- In Blender, load front/side/top references as Reference/Background images aligned to the orthographic views, scaled to the real dimensions.

**Copyright:** reference is for study. Don't trace other artists' work or put copyrighted photos into textures; use own photos or CC0 sources (Poly Haven, ambientCG) or properly licensed assets.



## 3. Sources behind this skill (read December 2026)

Primary: Blender manual (baking, Bevel node, color management) and Python API; Blender 5.3 release notes; Epic's docs on physically based materials, Nanite and human skin; Adobe PBR guide; physicallybased.info.
Practitioners: 80 Level breakdowns on realistic weapons, geometry-based edge wear, character production; Polycount threads on skewed normal-map detail and hard edges/UVs; Poly Haven's prop workflow.
Agent workflows (single authors, weaker evidence): chaseai.io on parts files and blind judges; a dev.to post on one action, one visual check; the LL3M paper on code plus visual self-critique.
