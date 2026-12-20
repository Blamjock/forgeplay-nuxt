# ForgePlay — `laser-chickens` site pack

Drop-in assets for the Polltail (Laser Chicken) game page on ForgePlay
(`public/images/games/laser-chickens/`). Brand: **Polltail** · subtitle **Laser Chicken**.

| Role | File | Size | Source |
|------|------|------|--------|
| Icon (canonical) | `icon.png` | 1024×1024 PNG | Same as `icon-c-tight.png` (full title, tight) |
| Icon A | `icon-a-plum.png` | 1024×1024 PNG | Full title on deep plum |
| Icon B | `icon-b-home.png` | 1024×1024 PNG | Full title over home-sky crop |
| Icon C | `icon-c-tight.png` | 1024×1024 PNG | Full title, tighter fill |
| Logo | `logo.png` | 2368×947 PNG | `marketing/brand/logo/polltail_logo_hero.png` |
| Hero bg | `hero-bg-detail.jpg` | 1280×720 JPEG | `marketing/layers/backgrounds/bg_match.png` |
| Key art | `hero-image.png` | 547×900 PNG | ForgePlay keyart crop `keyart_v1_forgeplay_hero_image_640x1024.png` |
| Cover | `cover.jpg` | 1280×720 JPEG | Logo over `bg_menu.png` |
| Slide 1 | `composed/meet-the-flock-no-weapons.jpg` | 1920×1080 JPEG | WEB_06 cast, no weapons, no text |
| Slide 2 | `composed/roster-no-weapons.jpg` | 1920×1080 JPEG | WEB_07 roster, no weapons, no text |
| Slide 3 | `composed/combat/gameplay-WEB_02.jpg` | 1920×1080 JPEG | WEB_02 chickens exiting portals with weapons, no trails, no projectiles, title kept |
| Slide 4 | `composed/portals-read-the-arc.jpg` | 1920×1080 JPEG | WEB_04A arc with weapons, no text |

Slides omit the `04_text` layer so the site can put copy in accessible HTML
([campaign.tsv](../../copywriting/campaign.tsv): Meet the flock, Ten identities, A midair showdown, Read the arc).

Regenerate with:

```bash
python3 -B marketing/templates/gen_forgeplay_pack.py
```
