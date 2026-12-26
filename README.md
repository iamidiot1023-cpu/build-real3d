# build-real3d

A plugin for Claude with one skill that helps it make, review and improve **ultra-realistic 3D models in Blender for real-time games**: hard-surface, characters, environments and props.

![Same engine model with plain materials and sharp edges (left), and after the workflow (right)](docs/before-after.png)

*Same base shapes. Left: flat materials, sharp edges. Right: beveled edges and layered materials from this skill. Rendered in Blender Cycles.*

## What is inside

The skill lives in `skills/build-real3d/`:

- **`SKILL.md`** - the workflow: reference, parts sheet, gated build, and a render → critique → fix loop
- **`references/`** - pipeline, measured material values, asset types, Blender 5.3 scripting notes, engine handoff, research tips
- **`scripts/`** - tools that run in Blender:

| Script | Does |
|---|---|
| `review_render.py` | Silhouette, clay, studio, overcast, sun and close-up renders, plus a contact sheet |
| `audit_asset.py` | Checks scale, normals, UVs, texel density and triangle budget |
| `realistic_material.py` | Builds layered materials: patchy edge wear, cavity dirt, roughness variation, lathe marks |
| `bake_maps.py` | Bakes high to low poly; writes base color, normal (OpenGL and DirectX), ORM, Unity mask and GLB |
| `check_textures.py` | Checks PBR ranges, flat roughness and broken normal maps |

## Install in Claude Code

macOS / Linux:

```bash
git clone https://github.com/iamidiot1023-cpu/build-real3d.git ~/.claude/skills/build-real3d
```

Windows (PowerShell):

```powershell
git clone https://github.com/iamidiot1023-cpu/build-real3d.git "$env:USERPROFILE\.claude\skills\build-real3d"
```

Restart Claude Code, then ask for a realistic 3D model or run `/build-real3d:build-real3d`.

## Use the scripts on their own

```bash
blender -b asset.blend -P skills/build-real3d/scripts/audit_asset.py -- --tex-res 2048
blender -b asset.blend -P skills/build-real3d/scripts/review_render.py -- --out review --res 480 --samples 32
```

Each script lists its options at the top of the file. None of them saves over your source file.

## What it runs and what it accesses

- The scripts run on your computer, in Blender, and only when Claude or you start them. They read the 3D file you name and write renders, textures, a GLB and optional JSON reports to the folder you choose.
- The scripts make no network connections, collect no data and need no account or key.
- The skill asks Claude to look for earlier lessons in your project's `CLAUDE.md`, project memory and notes, and may ask it to search the web for techniques and reference images.
- The plugin has no hooks, MCP servers or background processes, and does not install Blender. You need Blender, or the `bpy` Python package, to use the scripts.

## Tested, and not tested

- **Tested:** Blender 5.3.1 through the `bpy` Python package, on Linux with CPU rendering
- **Not tested:** the desktop Blender command shown above, Windows, GPU rendering, other Blender versions, importing into Unity or Unreal
- Values in the references are starting points, not rules. Check the result in your own engine.

The skill and scripts were written with Claude.
