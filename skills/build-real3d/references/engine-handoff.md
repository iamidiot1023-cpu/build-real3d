# Engine handoff

### Normal maps
| Convention | Who uses it |
|---|---|
| OpenGL, Y+ (green up) | Blender, Unity, Maya |
| DirectX, Y− (green down) | Unreal Engine, 3ds Max |

Blender → Unreal: flip the green channel (Unreal's texture setting "Flip Green Channel" or export DirectX from the texturing tool). Test with an obvious bump lit from one side; inverted dents = wrong convention.

### Units, transforms, export
- Apply rotation and scale (Ctrl+A) before bevel modifiers, baking and export.
- FBX to Unreal (commonly recommended): Apply Scalings = "FBX All", Apply Modifiers on, Smoothing = Face (try Edge if shading breaks), triangulated mesh, custom normals included.
- Unity: verify scale with a 1 m cube in both programs; adjust the importer's scale if needed.
- glTF/GLB is the usual choice for Godot. glTF expects OpenGL (Y+) normals and ORM packing; ambient occlusion needs a node group named `glTF Material Output` with an `Occlusion` input (`bake_maps.py` creates it).
- FBX exporter behavior has changed between Blender versions (normals regressions have been reported); after updating Blender, re-test the export.

### Texture packing
- Unreal (typical): Base Color, Normal (DirectX), and a packed ORM texture (R = AO, G = Roughness, B = Metallic).
- Unity HDRP Mask Map: R = Metallic, G = AO, B = Detail mask, A = Smoothness. Unity uses **smoothness** (= 1 − roughness).
- Mark non-color maps as linear/non-sRGB in the engine.

### Nanite (Unreal 5)
- Nanite can render very dense meshes (sculpts, scans) directly, with automatic LOD, reducing the need for low polys and baked normal maps. Epic's current documentation covers **static and skeletal meshes** and geometry collections, plus tessellation/displacement; older guides that say "static only" are out of date. Forum reports in 2026 mention displacement problems in 5.8, so test in the exact engine version.
- Set and check the fallback mesh: it is used wherever Nanite is not supported.
- Trade-offs remain: memory/disk, platform support, materials. Many teams use a mid-poly + Nanite approach and still bake normal maps for fine detail. Decide per project, and keep LOD/low-poly workflows for Unity, Godot and non-Nanite targets.


