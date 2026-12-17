# Polltail · Laser Chicken — Logo (v3)

Canonical public brand name: **Polltail** (subtitle: **Laser Chicken**).
Never use *Polltales* or *Laser Chiken* in public-facing assets (`LaserChiken` remains only in Unity `ProjectSettings.asset`).

Style reference: the GTA Vice City title, reworked with our own artwork and the game's original home logo
(`LaserChiken/Assets/_LaserChicken/Textures/newIntro/intro_9.png`):

- **`POLLTAIL`**: clean pixel letters in the spirit of the `PORTALS` home logo, pale lavender with a pixel bevel, a dark plum drop extrusion and a soft pink glow.
- **The `O`**: a pixel-art interdimensional portal: a pink/violet oval ring around a swirling 4-arm vortex with a white-hot core, dark gaps between the arms and a few stars. No metal, no characters.
- **`LASER CHICKEN`**: the original brush lettering at subtitle size, rendered as a pink neon sign.
- **Underline**: a straight pink neon stroke following the subtitle's slant.

## Title typography

- One cap height (14 grid units) and one baseline for every letter.
- Vertical stems 3 units, horizontal bars 2 units, since horizontals read heavier at the same weight.
- The round portal `O` overshoots the cap height slightly above and below so it doesn't look smaller.
- `P`'s bowl closes just above the middle, `A`'s crossbar sits just below it.
- Optical spacing between letters, not equal pixel gaps; `T`'s bar is kerned over `L`'s foot.

Regenerate all outputs with:

```bash
python3 -B marketing/templates/brand_logo.py
```

## Outputs (transparent RGBA unless noted)

- `polltail_logo_hero.png` (`2400×1000`): full lockup for key art, social, web, trailers.
- `polltail_logo_main_menu.png` (`1280×534`): same lockup at Unity UI scale. Also written to
  `LaserChiken/Assets/_LaserChicken/Graphics/UI/polltail_logo_pixel.png`, which is the `Logo` sprite in `Chicken Main Menu.unity`.
- `polltail_wordmark.png`: `POLLTAIL` alone.
- `polltail_subtitle_neon.png`: `LASER CHICKEN` neon plus underline.
- `layers/{01_polltail,02_subtitle_neon,03_underline_neon}.png` (`2400×1000`): aligned layers for animation.
- `logo-system-v3.png` (`1920×1080`, RGB): overview on the home background, on dark, and per layer.

## Colours

- `#FAEEFF` → `#D6A8EE` title lavender gradient
- `#3A0E48` title extrusion, `#180622` outline
- `#FF40C8` neon pink
- Portal ring `#FF78E1` / `#B040F0`
- Vortex `#FFF0FF` core, `#FFAAF0` / `#FF5AD7` / `#AA3CEB` / `#4E168C` arms, void `#100422`
