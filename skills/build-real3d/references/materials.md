# Materials that read as real

Replace every number here with one read from reference when you can. These are starting points.

## Layer order

1. **Base:** right color, metallic 0 or 1, average roughness. Judge it alone, under three lights, before adding anything.
2. **Manufacturing marks:** lathe rings, brushing, milling steps, casting grain, molded texture, weave. Direction matters.
3. **Surface shape:** very slight waviness. It bends reflections and kills the "perfect CAD" look.
4. **Decals and text** before wear, so that they age with the surface.
5. **Color variation:** large (sun, heat, batches) and small. Keep it subtle.
6. **Roughness variation:** see below.
7. **Wear:** exposed convex edges, handles, contact points, around fasteners.
8. **Dirt, dust, oil:** cavities, upward faces (dust), below leaks (streaks run down).
9. **A few unique marks** placed by hand. Generators alone always look even.

## Roughness is where realism lives

- Vary at three scales: 10-30 cm (handling, weather), 1-5 cm (smudges, wiping), under 1 mm (finish).
- Contact **polishes** (lower roughness); dust and oxidation **matte** (higher).
- Fingerprints, wipes and hairline scratches usually belong in roughness only: visible in highlights, invisible elsewhere.
- **On metals, use much less noise than on paint.** All of a metal's look is reflection, so cloudy noise quickly reads as galvanized steel. Prefer directional marks.
- If fine normal detail vanishes with distance, surfaces turn too shiny. Compensate with more roughness in lower mips (engine feature or baked in).

## Edge wear without the "outline shader" look

Mask = convex edge × not in a cavity × chip noise × **large patches**. The last factor is the one people forget: it leaves whole stretches untouched. Add hand-placed damage where a real hit would land. Worn paint also needs a small height step, metal showing metallic = 1, and different roughness.

Layers on painted metal, outside in: paint → primer (thin rim of another color) → bare metal → rust only on iron and steel. Aluminium goes dull and pale, not orange. Titanium and stainless take straw → purple → blue heat tints near hot parts, strongest at the exit.

## Measured base colors (linear RGB)

From Epic's documentation:

| Metal | Linear RGB | Non-metal | Linear intensity |
|---|---|---|---|
| Aluminium | .913 .921 .925 | Charcoal, fresh asphalt | .02 |
| Iron | .560 .570 .580 | Worn asphalt | .08 |
| Titanium | .542 .497 .449 | Bare soil | .13 |
| Chromium | .550 .556 .554 | Green grass | .21 |
| Nickel | .660 .609 .526 | Desert sand | .36 |
| Copper | .955 .637 .538 | Fresh concrete | .51 |
| Gold | 1.00 .766 .336 | Fresh snow | .81 |
| Silver | .972 .960 .915 | | |

From physicallybased.info: tire rubber .023 (roughness .7); stainless steel .669 .639 .598; brass .910 .778 .423; skin tones from .85 .64 .55 to .09 .05 .02 (IOR 1.4). Databases disagree (its titanium is .44 .40 .36), so treat these as ranges. Its roughness 0 for metals means a perfect polish, not a typical surface.

**Linear vs sRGB:** Blender's Python color inputs are linear; color pickers, hex codes and image files are normally sRGB. Linear .18 ≈ sRGB 118. Mixing them up is a common cause of washed-out or black materials.

## Ranges

| Item | Value |
|---|---|
| Non-metal base color | about 30-240 sRGB (50 on the strict side) |
| Raw metal base color | about 180-255 sRGB |
| Metallic | 0 or 1; in-between only at transitions |
| Dielectric specular | leave at default (4%); skin and water are lower |
| Ambient occlusion | separate channel, not painted into base color |
| Cavity (micro occlusion) | small effect; Epic multiplies it into both base color and specular |

## Texel density

Density = texture pixels ÷ world size. 1024 px over 1 m = 1024 px/m = 10.24 px/cm.
Common conventions, not standards: about 512 px/m for third-person environments, 1024 px/m for first-person environments. First-person weapons go far higher: one published 2026 breakdown aimed for 120-170 px/**cm**, spread over about 12 texture sets. Choose one target per asset class and stay within about ±25%.

## Judging materials

- Turn textures off (clay) to judge form. Turn color off to judge roughness.
- **AgX** (Blender's default) compresses and desaturates bright color: good for photographic images, misleading when matching a color. Use **Khronos PBR Neutral** or Standard to compare base color with a swatch.
- Light with large soft sources plus a dark side. Metal needs something to reflect: bright cards *and* dark areas. An HDRI that is too strong flattens the key light.
- Use a long lens (about 70-100 mm) for products. Wide lenses make small objects look like toys.
- For beauty shots, slight depth of field and a little softness help, but never use them to hide a weak model during review.

## Using `realistic_material.py`

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from realistic_material import build
nozzle.data.materials.append(build("nozzle", "titanium", seed=3, turned="Y", dirt=.6))
cover.data.materials.append(build("cover", "painted_metal", seed=8, color=(.32, .05, .03), wear=.5))
blades.data.materials.append(build("blade", "bare_aluminum", seed=6, wear=0, dirt_dist=.0015, bevel=.0002))
```
Give every part its own seed. Apply scale first, because sizes are in meters. It uses Bevel and AO nodes, so it only looks right in **Cycles**: bake before using EEVEE or an engine. It covers generic surfaces only; skin, cloth, wood, glass and hand-placed damage need their own work.
