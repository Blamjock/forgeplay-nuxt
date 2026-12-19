# Candy Math Land — ForgePlay Studio marketing kit

Promotional material for **Candy Math Land**, an educational RPG by **ForgePlay Studio**.

- Studio site: [https://forgeplay.studio](https://forgeplay.studio)
- Playtest: [https://forgeplay.it/join-us](https://forgeplay.it/join-us)
- Contact: [info@forgeplay.it](mailto:info@forgeplay.it)

## Positioning

**The sweet world of numbers.** An RPG where every equation is an attack: solve, strike candy monsters, open chests, choose your hero.

For children aged 6 and under, a two-number addition is also shown with apples, so they can count before they answer.

Primary audience:

1. Parents of children aged 5–10
2. Teachers and families looking for playful math practice
3. Indie / edtech communities on LinkedIn and X

Key message: math becomes an adventure, not homework.

## Folders

| Folder | Contents |
|--------|----------|
| `00-layers/` | Layer library and montages |
| `00-layers/01-background/` | Clean backgrounds, no characters or logo |
| `00-layers/02-characters/` | Cut-out heroes, hero and enemy attack poses, candy monsters, and loot |
| `00-layers/03-ui/` | Plaques, operation boards, CTAs |
| `00-layers/04-logo/` | Clean title with no background |
| `00-layers/05-fonts/` | DynaPuff, the overlay typeface |
| `00-layers/montaggi/` | Each export split into 4 layers |
| `01-instagram/` | Feed, portrait, stories, carousel, highlight exports |
| `02-linkedin/` | Studio post, edtech post, square, battle post, page cover |
| `03-x/` | Landscape posts, clash posts, square, profile header |
| `04-sito-forgeplay/` | 16:9 hero, OG, game card, features, enemy and clash scenes, banner, thumbnail, splash |
| `05-copy/` | Captions, hashtags, site copy, editorial plan |

## Layered assembly

Every final image is the sum of 4 files, in this order:

1. `01-background.jpg` — environment
2. `02-characters.png` — characters and objects, transparent background
3. `03-ui.png` — text, CTAs, plaques, transparent background
4. `04-logo.png` — Candy Math Land title, transparent background

The master title is `00-layers/04-logo/logo-candy-math-land.png`.

## Typography

Overlays use **DynaPuff** (Google Fonts, OFL), chosen because its puffy letters and round terminals sit close to the logo.

| Role | Weight | Typical size on 1080 |
|------|--------|----------------------|
| Titles and CTAs | Bold 700 | 40–56 px titles, 28–34 px CTAs |
| Kickers and footers | SemiBold 600 | 20–28 px |
| Subtitles | Medium 500 | 24–30 px |

Regular 400 stays off the overlays: on illustrated backgrounds it reads too light.

## How to use the kit

1. Start from the plan in `05-copy/piano-editoriale.md`.
2. Publish the channel JPG export with the matching caption.
3. If a piece needs a tweak, reopen the 4 layers in `00-layers/montaggi/`.
4. Single CTA for the current phase: **playtest sign-up** at `forgeplay.it/join-us`.
5. After launch, replace “Coming soon / Playtest” with “Play now” and the game link.

## Clash rules

Battle scenes follow these rules:

1. The hero and the enemy are drawn at the same height.
2. The pair stands in the center of the arena, facing each other.
3. Proportions stay intact: no stretched sprites, feet on the same ground line.
4. Enemies use a clean attack wind-up. Peak frames with slash smears, splash blobs, impact bursts, or alpha halos stay out.

## Rebuild images

```bash
python3 marketing/candy-math-land/_build_layers.py
```

Requires Pillow. The font is in `00-layers/05-fonts/DynaPuff-Variable.ttf`.
