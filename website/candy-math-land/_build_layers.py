#!/usr/bin/env python3
"""Build Candy Math Land promo kit from 4 layers: background, characters, UI, logo."""

from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Volumes/Data/Download/math")
ASSETS = ROOT / "assets"
OUT = ROOT / "marketing" / "candy-math-land"
LAYERS = OUT / "00-layers"
GEN = LAYERS / "_source"

FONT_DIR = LAYERS / "05-fonts"
FONT_DYNA = FONT_DIR / "DynaPuff-Variable.ttf"
_FONT_CACHE: dict[tuple[int, int], ImageFont.FreeTypeFont] = {}

PINK = (255, 79, 163, 255)
PINK_DEEP = (190, 24, 93, 255)
CREAM = (255, 247, 251, 255)
WHITE = (255, 255, 255, 255)
GOLD = (251, 191, 36, 255)
INK = (74, 29, 46, 255)


def font_dyna(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    key = (size, weight)
    cached = _FONT_CACHE.get(key)
    if cached is not None:
        return cached
    font = ImageFont.truetype(str(FONT_DYNA), size)
    named = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}[weight]
    font.set_variation_by_name(named)
    _FONT_CACHE[key] = font
    return font


def font_round(size: int) -> ImageFont.FreeTypeFont:
    return font_dyna(size, 700)


def font_avenir(size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    mapped = {"bold": 700, "demi": 600, "medium": 500, "regular": 400, "heavy": 700}[weight]
    return font_dyna(size, mapped)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save_jpg(im: Image.Image, path: Path, quality: int = 92) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, "JPEG", quality=quality, optimize=True)


def save_png(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "PNG")


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def cover(
    im: Image.Image,
    w: int,
    h: int,
    focus: tuple[float, float] = (0.5, 0.5),
    zoom: float = 1.0,
) -> Image.Image:
    im = im.convert("RGBA")
    scale = max(w / im.width, h / im.height) * zoom
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int((nw - w) * focus[0])
    top = int((nh - h) * focus[1])
    left = max(0, min(left, nw - w))
    top = max(0, min(top, nh - h))
    return im.crop((left, top, left + w, top + h))


def trim_alpha(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _shaft_components(
    a: np.ndarray,
    sat: np.ndarray,
    y0: int,
    y1: int,
    min_sat: int = 30,
    gap: int = 12,
) -> list[tuple[int, int]]:
    """Column spans of saturated boot shafts in a horizontal band."""
    band = (a[y0:y1] > 8) & (sat[y0:y1] >= min_sat)
    cols = np.where(band.any(0))[0]
    if not len(cols):
        return []
    splits = np.where(np.diff(cols) > gap)[0]
    starts = [int(cols[0])] + [int(cols[i + 1]) for i in splits]
    ends = [int(cols[i]) for i in splits] + [int(cols[-1])]
    return list(zip(starts, ends))


def clean_sprite(im: Image.Image) -> Image.Image:
    """Remove baked pedestals, contact shadows, and pale fringe from hero sprites."""
    im = im.convert("RGBA")
    arr = np.array(im)
    h, w = arr.shape[:2]
    rgb = arr[:, :, :3].astype(np.int16)
    a = arr[:, :, 3].astype(np.int16)
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)

    halo = (a > 0) & (a < 250) & (lum > 195) & (sat < 45)
    a = np.where(halo, 0, a)

    opaque_rows = np.where((a > 8).any(1))[0]
    if len(opaque_rows):
        top, bot = int(opaque_rows[0]), int(opaque_rows[-1])
        height = max(1, bot - top)

        # Platforms and pale blend rims start around the lower legs.
        # Do not kill low-sat pixels here: Kael's navy pants sit near sat 15.
        foot_y = top + int(height * 0.82)
        band = slice(foot_y, h)
        # Light boot soles, especially Vale's, blend toward the gray platform.
        # Keep those columns and drop only the gray disk.
        shaft = (a > 8) & (sat >= 40)
        shaft[:foot_y] = False
        boot_cols = shaft.any(0)
        for _ in range(8):
            nxt = boot_cols.copy()
            nxt[1:] |= boot_cols[:-1]
            nxt[:-1] |= boot_cols[1:]
            boot_cols = nxt
        platform = (a[band] > 3) & (
            ((lum[band] > 105) & (sat[band] < 38))
            | ((lum[band] > 148) & (sat[band] < 95))
        )
        sole_keep = boot_cols[None, :] & (sat[band] >= 16)
        platform = platform & ~sole_keep
        a[band] = np.where(platform, 0, a[band])

        # Keep the boot body and its anti-aliased sole. Low-sat filters used to
        # slice the rounded bottom of Finn and Vale into a flat cut.
        boot_body = (a > 8) & (sat >= 22)
        protect = boot_body.copy()
        for _ in range(3):
            nxt = protect.copy()
            nxt[1:] |= protect[:-1]
            nxt[:-1] |= protect[1:]
            nxt[:, 1:] |= protect[:, :-1]
            nxt[:, :-1] |= protect[:, 1:]
            protect = nxt

        # Dark contact shadows live on the boots, below the pants hem.
        boot_y = top + int(height * 0.88)
        boot = slice(boot_y, h)
        dark = (a[boot] > 3) & (sat[boot] < 16) & ~protect[boot]
        a[boot] = np.where(dark, 0, a[boot])

        sole_y = top + int(height * 0.965)
        sole = slice(sole_y, h)
        blend = (a[sole] > 3) & (sat[sole] < 20) & (lum[sole] < 80) & ~protect[sole]
        a[sole] = np.where(blend, 0, a[sole])

        # Long contact smears sit beside the boot shaft. Keep a natural toe
        # overhang and drop the leftover puddle.
        y0 = top + int(height * 0.90)
        y1 = top + int(height * 0.935)
        comps = _shaft_components(a, sat, y0, y1)
        if comps:
            keep = np.zeros(w, dtype=bool)
            pad = 36
            for left, right in comps:
                keep[max(0, left - pad) : min(w, right + pad + 1)] = True
            clamp_y = top + int(height * 0.94)
            outside = (a[clamp_y:] > 3) & ~keep[None, :]
            a[clamp_y:] = np.where(outside, 0, a[clamp_y:])

            fringe_keep = np.zeros(w, dtype=bool)
            for left, right in comps:
                fringe_keep[max(0, left - 30) : min(w, right + 30 + 1)] = True
            fringe = (a[clamp_y:] > 3) & (sat[clamp_y:] < 22) & ~fringe_keep[None, :]
            a[clamp_y:] = np.where(fringe, 0, a[clamp_y:])

    arr[:, :, 3] = np.clip(a, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def fill_small_holes(im: Image.Image, max_area: int = 140) -> Image.Image:
    arr = np.array(im.convert("RGBA"))
    h, w = arr.shape[:2]
    a = arr[:, :, 3]
    ext = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        q.append((0, x))
        q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0))
        q.append((y, w - 1))
    while q:
        y, x = q.popleft()
        if y < 0 or x < 0 or y >= h or x >= w or ext[y, x]:
            continue
        if a[y, x] > 8:
            continue
        ext[y, x] = True
        q.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    holes = (a <= 8) & ~ext
    visited = np.zeros((h, w), dtype=bool)
    for y, x in zip(*np.where(holes)):
        if visited[y, x]:
            continue
        stack = [(int(y), int(x))]
        visited[y, x] = True
        cells: list[tuple[int, int]] = []
        while stack:
            cy, cx = stack.pop()
            cells.append((cy, cx))
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < h and 0 <= nx < w and holes[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    stack.append((ny, nx))
        if len(cells) > max_area:
            continue
        cols = []
        for cy, cx in cells:
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < h and 0 <= nx < w and a[ny, nx] > 20:
                    cols.append(arr[ny, nx, :3])
        if not cols:
            continue
        mean = np.mean(cols, axis=0).astype(np.uint8)
        for cy, cx in cells:
            arr[cy, cx, :3] = mean
            arr[cy, cx, 3] = 255
    return Image.fromarray(arr)


def prepare_hero(path: Path) -> Image.Image:
    return fill_small_holes(clean_sprite(load(path)))


def _resize_channel(channel: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    return np.asarray(
        Image.fromarray(channel.astype(np.float32)).resize(size, Image.Resampling.LANCZOS),
        dtype=np.float32,
    )


def resize_rgba(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize RGBA with premultiplied alpha so transparent pixels do not muddy the outline."""
    arr = np.asarray(im.convert("RGBA")).astype(np.float32)
    alpha = arr[:, :, 3]
    premul = arr[:, :, :3] * (alpha[:, :, None] / 255.0)
    rgb = np.stack([_resize_channel(premul[:, :, c], size) for c in range(3)], axis=2)
    out_a = np.clip(_resize_channel(alpha, size), 0, 255)
    out_rgb = np.zeros_like(rgb)
    visible = out_a > 0.5
    for c in range(3):
        out_rgb[:, :, c] = np.where(visible, np.clip(rgb[:, :, c] * 255.0 / np.maximum(out_a, 1e-3), 0, 255), 0)
    return Image.fromarray(np.dstack([out_rgb, out_a]).astype(np.uint8))


def sharpen_rgba(im: Image.Image) -> Image.Image:
    """Restore outline contrast after scaling, without changing the silhouette."""
    rgb = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.0, percent=78, threshold=2))
    out = rgb.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def fit_height(im: Image.Image, height: int) -> Image.Image:
    im = trim_alpha(im)
    ratio = height / im.height
    size = (max(1, int(round(im.width * ratio))), height)
    if size == im.size:
        return im
    return resize_rgba(im, size)


def fit_sprite_height(im: Image.Image, height: int) -> Image.Image:
    """Scale a cut-out and keep its contour readable at the placed size."""
    before = trim_alpha(im)
    out = fit_height(before, height)
    if out.size != before.size:
        out = sharpen_rgba(out)
    return out


def fit_enemy_height(im: Image.Image, height: int) -> Image.Image:
    """Scale a monster and keep its contour readable at the placed size."""
    return fit_sprite_height(im, height)


def flip_h(im: Image.Image) -> Image.Image:
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def paste_clash(chars: Image.Image, hero: Image.Image, enemy: Image.Image, cx: int, feet: int, gap: int = 28) -> None:
    enemy = flip_h(enemy)
    total = hero.width + gap + enemy.width
    hero_cx = cx - total // 2 + hero.width // 2
    enemy_cx = cx + total // 2 - enemy.width // 2
    paste_feet_sprite(chars, hero, hero_cx, feet)
    paste_feet_sprite(chars, enemy, enemy_cx, feet)


# Source art is drawn at a shared scale: Gunnar is shorter, Eldin's hat is taller.
HERO_REL = {
    "finn": 1.00,
    "freya": 0.99,
    "gunnar": 0.72,
    "kael": 1.03,
    "vale": 1.02,
    "eldin": 1.04,
}

# Candy enemy sheets: idle cell is always row 0, col 0.
ENEMY_SHEETS = {
    "waffle": (4, 5),
    "jelly": (4, 4),
    "croissant": (4, 4),
    "macaron": (4, 4),
    "caramel-pop": (4, 5),
    "mint-cone": (4, 5),
    "pretzel": (4, 4),
    "candy-toast": (4, 5),
    "strawberry-jelly": (4, 4),
    "nougat": (4, 4),
    "pudding": (4, 4),
    "popsicle": (4, 4),
    "peppermint": (4, 4),
    "blueberry-tart": (4, 4),
    "swiss-roll": (4, 4),
    "tiramisu": (4, 4),
}

ENEMY_LINEUP = [
    ("Waffle", "waffle"),
    ("Jelly", "jelly"),
    ("Croissant", "croissant"),
    ("Macaron", "macaron"),
    ("Caramel", "caramel-pop"),
    ("Mint Cone", "mint-cone"),
    ("Pretzel", "pretzel"),
    ("Popsicle", "popsicle"),
]

ENEMY_LINEUP_B = [
    ("Berry Jelly", "strawberry-jelly"),
    ("Nougat", "nougat"),
    ("Pudding", "pudding"),
    ("Toast", "candy-toast"),
    ("Peppermint", "peppermint"),
    ("Blueberry", "blueberry-tart"),
    ("Swiss Roll", "swiss-roll"),
    ("Tiramisu", "tiramisu"),
]

# These portraits look toward the left by default.
FACE_LEFT = {"freya"}

# Attack clip on the 4×5 hero sheets: row 2, peak frame.
HERO_ATTACK = {
    "finn": (4, 5, 2, 2),
    "freya": (4, 5, 2, 2),
}

# Clean attack wind-up on row 2, col 1. Later frames add slash smears, splash blobs, and impact bursts.
ENEMY_ATTACK = {
    "waffle": 1,
    "jelly": 1,
    "croissant": 1,
    "macaron": 1,
    "caramel-pop": 1,
    "peppermint": 1,
    "mint-cone": 1,
    "popsicle": 1,
    "pretzel": 1,
}


def combat_sprite(lib: dict, name: str, height: int, face_right: bool = True, relative: bool = False) -> Image.Image:
    """Combat pose from the attack sheet when it exists, otherwise the hero portrait."""
    attack_key = f"ch:hero-{name}-attack"
    if attack_key in lib:
        sprite = lib[attack_key]
        looks_left = False
    else:
        sprite = lib[f"ch:hero-{name}"]
        looks_left = name in FACE_LEFT
    rel = HERO_REL.get(name, 1.0) if relative else 1.0
    target = max(1, int(round(height * rel)))
    sprite = fit_sprite_height(sprite, target)
    if face_right == looks_left:
        sprite = flip_h(sprite)
    sprite.info["body_h"] = target
    return sprite


def combat_enemy(lib: dict, name: str, height: int) -> Image.Image:
    """Clean enemy attack pose, facing left until paste_clash flips it."""
    attack_key = f"ch:enemy-{name}-attack"
    sprite = lib[attack_key] if attack_key in lib else lib[f"ch:enemy-{name}"]
    return fit_enemy_height(sprite, height)


def place_clash(
    chars: Image.Image,
    lib: dict,
    hero_name: str,
    enemy_name: str,
    height: int,
    cx: int,
    feet: int,
    gap: int | None = None,
) -> None:
    """Hero and enemy share one height and stand as a pair on the arena center."""
    if gap is None:
        gap = max(40, height // 6)
    hero = combat_sprite(lib, hero_name, height)
    enemy = combat_enemy(lib, enemy_name, height)
    paste_clash(chars, hero, enemy, cx, feet, gap=gap)


def battle_banner_ui(w: int, h: int, headline: str, sub: str, cta: str | None = None, left: int = 330) -> Image.Image:
    """Copy sits beside the logo, above the arena, so the clash can stay centered."""
    ui = Image.alpha_composite(
        gradient_ui(w, h, True, 0.36, 155),
        gradient_ui(w, h, False, 0.14, 110),
    )
    d = ImageDraw.Draw(ui)
    title_size = 40 if w >= 1400 else 30
    sub_size = 22 if w >= 1400 else 18
    title_y = 46 if w >= 1400 else 36
    d.text((left, title_y), headline, font=font_round(title_size), fill=WHITE)
    d.text((left, title_y + 50), sub, font=font_avenir(sub_size, "medium"), fill=CREAM)
    if cta:
        f = font_round(22)
        tw, th = text_size(d, cta, f)
        by = 214 if h < 700 else title_y + 96
        d.rounded_rectangle((left, by, left + tw + 40, by + th + 22), radius=24, fill=PINK)
        d.text((left + 20, by + 8), cta, font=f, fill=WHITE)
    return ui


def empty(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def cut_logo(src: Path) -> Image.Image:
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_bg(rgb: tuple[int, ...], thresh: int = 246) -> bool:
        r, g, b = rgb[:3]
        return r >= thresh and g >= thresh and b >= thresh and max(r, g, b) - min(r, g, b) <= 12

    visited = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))

    bg: set[tuple[int, int]] = set()
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or visited[y][x]:
            continue
        visited[y][x] = True
        if not is_bg(px[x, y]):
            continue
        bg.add((x, y))
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

    for x, y in bg:
        r, g, b, _ = px[x, y]
        px[x, y] = (r, g, b, 0)

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            near = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                    near = True
                    break
            if near:
                lum = (r + g + b) / 3
                if lum > 220:
                    px[x, y] = (r, g, b, max(0, min(255, int((255 - lum) * 7))))
    return trim_alpha(im)


def clean_sheet_cell(im: Image.Image, floor: int = 28) -> Image.Image:
    """Drop faint sheet speckles so the sprite box matches the drawn body."""
    arr = np.array(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    solid = alpha >= floor
    h, w = solid.shape
    seen = np.zeros((h, w), dtype=bool)
    best: list[tuple[int, int]] = []
    for y, x in zip(*np.where(solid)):
        if seen[y, x]:
            continue
        stack = [(int(y), int(x))]
        seen[y, x] = True
        cells: list[tuple[int, int]] = []
        while stack:
            cy, cx = stack.pop()
            cells.append((cy, cx))
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < h and 0 <= nx < w and solid[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if len(cells) > len(best):
            best = cells
    keep = np.zeros((h, w), dtype=bool)
    for y, x in best:
        keep[y, x] = True
    # Keep the soft edge that belongs to the body, and clear detached haze.
    near = keep.copy()
    near[1:] |= keep[:-1]
    near[:-1] |= keep[1:]
    near[:, 1:] |= keep[:, :-1]
    near[:, :-1] |= keep[:, 1:]
    arr[:, :, 3] = np.where(near & (alpha >= 8), alpha, 0)
    arr[arr[:, :, 3] == 0] = 0
    return trim_alpha(Image.fromarray(arr))


def _sheet_components(mask: np.ndarray) -> list[list[tuple[int, int]]]:
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    comps: list[list[tuple[int, int]]] = []
    ys, xs = np.where(mask)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        cells: list[tuple[int, int]] = []
        while stack:
            cy, cx = stack.pop()
            cells.append((cy, cx))
            for ny in (cy - 1, cy, cy + 1):
                for nx in (cx - 1, cx, cx + 1):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        comps.append(cells)
    return comps


def extract_sheet_cell(path: Path, cols: int, rows: int, col: int = 0, row: int = 0) -> Image.Image:
    """Cut one sheet frame, including limbs that spill past the cell, without the neighbor sprite."""
    im = load(path)
    cw, ch = im.width // cols, im.height // rows
    x0, y0 = col * cw, row * ch
    x1 = im.width if col == cols - 1 else (col + 1) * cw
    y1 = im.height if row == rows - 1 else (row + 1) * ch
    pad = max(64, cw // 3)
    px0, py0 = max(0, x0 - pad), max(0, y0 - pad)
    px1, py1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
    region = np.array(im.crop((px0, py0, px1, py1)))
    alpha = region[:, :, 3]
    cx0, cy0 = x0 - px0, y0 - py0
    cx1 = min(region.shape[1], x1 - px0)
    cy1 = min(region.shape[0], y1 - py0)
    best: list[tuple[int, int]] | None = None
    best_score = 0
    for cells in _sheet_components(alpha >= 10):
        score = sum(1 for y, x in cells if cy0 <= y < cy1 and cx0 <= x < cx1)
        if score > best_score:
            best_score = score
            best = cells
    if not best:
        return clean_sheet_cell(im.crop((x0, y0, x1, y1)))
    keep = np.zeros(alpha.shape, dtype=bool)
    for y, x in best:
        keep[y, x] = True
    # Recover the anti-aliased outline around the chosen body.
    dil = keep.copy()
    for _ in range(2):
        nxt = dil.copy()
        nxt[1:] |= dil[:-1]
        nxt[:-1] |= dil[1:]
        nxt[:, 1:] |= dil[:, :-1]
        nxt[:, :-1] |= dil[:, 1:]
        dil = nxt
    out = region.copy()
    out[:, :, 3] = np.where(dil & (alpha > 0), alpha, 0)
    out[out[:, :, 3] == 0] = 0
    return trim_alpha(Image.fromarray(out))


def paste_center(layer: Image.Image, sprite: Image.Image, cx: int, cy: int) -> None:
    layer.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), sprite)


def paste_feet(layer: Image.Image, sprite: Image.Image, cx: int, feet_y: int) -> None:
    layer.paste(sprite, (int(cx - sprite.width / 2), int(feet_y - sprite.height)), sprite)


def drop_shadow(layer: Image.Image, sprite: Image.Image, xy: tuple[int, int], blur: int = 10, alpha: int = 90) -> None:
    shadow = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    mask = sprite.split()[-1]
    shadow_color = Image.new("RGBA", sprite.size, (40, 12, 28, alpha))
    shadow.paste(shadow_color, (0, 0), mask)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    layer.paste(shadow, (xy[0] + 6, xy[1] + 10), shadow)


def place_logo(logo: Image.Image, canvas_size: tuple[int, int], max_w: int, xy: tuple[int, int] | None = None, center: bool = True) -> Image.Image:
    layer = empty(*canvas_size)
    ratio = max_w / logo.width
    logo_r = logo.resize((max_w, max(1, int(logo.height * ratio))), Image.Resampling.LANCZOS)
    if center:
        x = (canvas_size[0] - logo_r.width) // 2
        y = xy[1] if xy else 24
    else:
        x, y = xy if xy else (24, 24)
    drop_shadow(layer, logo_r, (x, y), blur=12, alpha=80)
    layer.paste(logo_r, (x, y), logo_r)
    return layer


def gradient_ui(w: int, h: int, top: bool = False, height_ratio: float = 0.34, max_alpha: int = 170) -> Image.Image:
    overlay = empty(w, h)
    draw = ImageDraw.Draw(overlay)
    band = int(h * height_ratio)
    for i in range(band):
        t = i / max(1, band - 1)
        alpha = int(max_alpha * ((1 - t) if top else t))
        y = i if top else h - band + i
        draw.line([(0, y), (w, y)], fill=(40, 12, 28, alpha))
    return overlay


def draw_centered(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, fill, width: int) -> int:
    tw, th = text_size(draw, text, font)
    x = (width - tw) // 2
    draw.text((x + 2, y + 3), text, font=font, fill=(40, 12, 28, 90))
    draw.text((x, y), text, font=font, fill=fill)
    return y + th


def pill(ui: Image.Image, text: str, y: int, size: int = 28) -> None:
    draw = ImageDraw.Draw(ui)
    font = font_round(size)
    tw, th = text_size(draw, text, font)
    pad_x, pad_y = 28, 12
    x = (ui.width - tw) // 2 - pad_x
    draw.rounded_rectangle((x, y, x + tw + pad_x * 2, y + th + pad_y * 2), radius=28, fill=PINK)
    draw.text((x + pad_x, y + pad_y - 2), text, font=font, fill=WHITE)


def nametag(ui: Image.Image, name: str, cx: int, y: int, size: int = 22) -> None:
    draw = ImageDraw.Draw(ui)
    font = font_round(size)
    tw, th = text_size(draw, name, font)
    x = cx - tw // 2
    pad_x, pad_y = max(10, size // 2), max(4, size // 5)
    draw.rounded_rectangle((x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y + 2), radius=16, fill=(255, 255, 255, 230))
    draw.text((x, y), name, font=font, fill=PINK_DEEP)


def foot_shadow(layer: Image.Image, cx: int, feet_y: int, width: int) -> None:
    sw = max(28, int(width * 0.70))
    sh = max(10, int(width * 0.16))
    shadow = empty(sw, sh)
    draw = ImageDraw.Draw(shadow)
    draw.ellipse((1, 1, sw - 2, sh - 2), fill=(40, 12, 28, 100))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    layer.paste(shadow, (int(cx - sw / 2), int(feet_y - sh / 2 + 2)), shadow)


def paste_sprite(layer: Image.Image, sprite: Image.Image, xy: tuple[int, int], shadow: bool = True) -> None:
    x, y = xy
    if shadow:
        drop_shadow(layer, sprite, (x, y), blur=8, alpha=70)
    layer.paste(sprite, (x, y), sprite)


def paste_feet_sprite(layer: Image.Image, sprite: Image.Image, cx: int, feet_y: int, shadow: bool = True) -> tuple[int, int]:
    x = int(cx - sprite.width / 2)
    y = int(feet_y - sprite.height)
    if shadow:
        foot_shadow(layer, cx, feet_y, sprite.width)
        drop_shadow(layer, sprite, (x, y), blur=8, alpha=70)
    layer.paste(sprite, (x, y), sprite)
    return x, y


def equation_plaque(ui: Image.Image, text: str = "2 + 3 = 5", y_ratio: float = 0.36) -> None:
    draw = ImageDraw.Draw(ui)
    w, h = ui.size
    box_w, box_h = int(w * 0.56), int(h * 0.16)
    x0 = (w - box_w) // 2
    y0 = int(h * y_ratio)
    draw.rounded_rectangle((x0, y0, x0 + box_w, y0 + box_h), radius=32, fill=(255, 247, 251, 240), outline=PINK, width=6)
    font = font_round(max(42, w // 16))
    tw, th = text_size(draw, text, font)
    draw.text(((w - tw) // 2, y0 + (box_h - th) // 2 - 6), text, font=font, fill=PINK_DEEP)


def math_ops_board(ui: Image.Image) -> None:
    draw = ImageDraw.Draw(ui)
    w, h = ui.size
    symbols = [("+", (251, 191, 36, 255)), ("-", (244, 114, 182, 255)), ("×", (56, 189, 248, 255)), ("÷", (74, 222, 128, 255))]
    if w / h > 1.4:
        board = (int(w * 0.10), int(h * 0.28), int(w * 0.90), int(h * 0.72))
        font = font_round(int(h * 0.22))
        xs = [0.22, 0.405, 0.595, 0.78]
        ys = [0.50, 0.50, 0.50, 0.50]
    else:
        board = (int(w * 0.16), int(h * 0.32), int(w * 0.84), int(h * 0.66))
        font = font_round(int(w * 0.12))
        xs = [0.30, 0.70, 0.30, 0.70]
        ys = [0.40, 0.40, 0.54, 0.54]
    draw.rounded_rectangle(board, radius=36, fill=(90, 45, 26, 235), outline=(255, 182, 213, 255), width=8)
    for (sym, color), xf, yf in zip(symbols, xs, ys):
        tw, th = text_size(draw, sym, font)
        draw.text((int(w * xf - tw / 2), int(h * yf - th / 2)), sym, font=font, fill=color)


def compose(bg: Image.Image, characters: Image.Image, ui: Image.Image, logo: Image.Image) -> Image.Image:
    out = bg.convert("RGBA")
    out = Image.alpha_composite(out, characters)
    out = Image.alpha_composite(out, ui)
    out = Image.alpha_composite(out, logo)
    return out


def save_stack(stack_dir: Path, export_path: Path, bg: Image.Image, characters: Image.Image, ui: Image.Image, logo: Image.Image) -> None:
    stack_dir.mkdir(parents=True, exist_ok=True)
    save_jpg(bg, stack_dir / "01-background.jpg")
    save_png(characters, stack_dir / "02-characters.png")
    save_png(ui, stack_dir / "03-ui.png")
    save_png(logo, stack_dir / "04-logo.png")
    save_jpg(compose(bg, characters, ui, logo), export_path)


def prepare_library() -> dict[str, Image.Image]:
    bg_dir = LAYERS / "01-background"
    ch_dir = LAYERS / "02-characters"
    ui_dir = LAYERS / "03-ui"
    logo_dir = LAYERS / "04-logo"
    for d in (bg_dir, ch_dir, ui_dir, logo_dir):
        d.mkdir(parents=True, exist_ok=True)

    backgrounds = {
        "island-landscape": load(GEN / "bg-island-landscape.jpg"),
        "island-square": load(GEN / "bg-island-square.jpg"),
        "island-story": load(GEN / "bg-island-story.jpg"),
        "battle-candy": load(GEN / "bg-battle-candy.jpg"),
        "loot-candy": load(GEN / "bg-loot-candy.jpg"),
        "world-map": load(ASSETS / "world-map-desktop.png"),
        "battle-forest": load(ASSETS / "bg-plus-01-foresta.png"),
        "battle-arena": load(ASSETS / "bg-plus-boss-arena.png"),
        "battle-snow": load(ASSETS / "bg-plus-02-montagne.png"),
        "battle-falls": load(ASSETS / "bg-plus-03-cascata.png"),
        "battle-mobile": load(ASSETS / "bg-battle-mobile.png"),
    }
    for name, im in backgrounds.items():
        save_jpg(im, bg_dir / f"{name}.jpg")

    characters = {
        "hero-finn": prepare_hero(ASSETS / "hero-finn.png"),
        "hero-freya": prepare_hero(ASSETS / "hero-freya.png"),
        "hero-gunnar": prepare_hero(ASSETS / "hero-gunnar.png"),
        "hero-kael": prepare_hero(ASSETS / "hero-kael.png"),
        "hero-vale": prepare_hero(ASSETS / "hero-vale.png"),
        "hero-eldin": prepare_hero(ASSETS / "hero-eldin.png"),
        "loot-chest": trim_alpha(load(ASSETS / "loot-chest.png")),
        "loot-sword": trim_alpha(load(ASSETS / "loot-sword.png")),
        "loot-shield": trim_alpha(load(ASSETS / "loot-shield.png")),
        "loot-axe": trim_alpha(load(ASSETS / "loot-axe.png")),
    }
    for enemy, (cols, rows) in ENEMY_SHEETS.items():
        characters[f"enemy-{enemy}"] = extract_sheet_cell(ASSETS / f"enemy-{enemy}.png", cols, rows)
    for enemy, col in ENEMY_ATTACK.items():
        cols, rows = ENEMY_SHEETS[enemy]
        characters[f"enemy-{enemy}-attack"] = extract_sheet_cell(
            ASSETS / f"enemy-{enemy}.png", cols, rows, col=col, row=2
        )
    for hero, (cols, rows, row, col) in HERO_ATTACK.items():
        characters[f"hero-{hero}-attack"] = extract_sheet_cell(
            ASSETS / f"hero-{hero}-sheet.png", cols, rows, col=col, row=row
        )
    for name, im in characters.items():
        save_png(im, ch_dir / f"{name}.png")

    logo = cut_logo(GEN / "logo-candy-math-land-clean.jpg")
    save_png(logo, logo_dir / "logo-candy-math-land.png")
    save_jpg(Image.open(GEN / "logo-candy-math-land-clean.jpg"), logo_dir / "logo-source-white.jpg")

    # reusable UI pieces
    plaque = empty(900, 280)
    equation_plaque(plaque)
    save_png(plaque, ui_dir / "plaque-equation.png")

    board = empty(800, 800)
    math_ops_board(board)
    save_png(board, ui_dir / "board-math-ops.png")

    pill_sample = empty(640, 120)
    pill(pill_sample, "JOIN THE PLAYTEST", 20, size=30)
    save_png(pill_sample, ui_dir / "pill-cta.png")

    library = {**{f"bg:{k}": v for k, v in backgrounds.items()}, **{f"ch:{k}": v for k, v in characters.items()}, "logo": logo}
    return library


def heroes_layer(
    lib: dict,
    w: int,
    h: int,
    feet_y: int,
    height: int,
    row_gap: int = 56,
    tag_size: int = 22,
    tag_gap: int = 18,
    scales: dict[str, float] | None = None,
    cols: int = 3,
) -> tuple[Image.Image, Image.Image]:
    chars = empty(w, h)
    ui = empty(w, h)
    names = ["Finn", "Freya", "Gunnar", "Kael", "Vale", "Eldin"]
    keys = [f"ch:hero-{n.lower()}" for n in names]
    margin = max(18, w // 40)
    for i, (name, key) in enumerate(zip(names, keys)):
        rel = 1.0 if not scales else scales.get(name.lower(), 1.0)
        sprite = fit_sprite_height(lib[key], max(1, int(round(height * rel))))
        col, row = i % cols, i // cols
        cx = int((col + 0.5) * w / cols)
        half = sprite.width // 2
        cx = max(margin + half, min(w - margin - half, cx))
        fy = feet_y + row * (height + row_gap)
        paste_feet_sprite(chars, sprite, cx, fy)
        tag_y = fy + tag_gap
        nametag(ui, name, cx, tag_y, size=tag_size)
    return chars, ui


def enemies_layer(
    lib: dict,
    w: int,
    h: int,
    feet_y: int,
    height: int,
    row_gap: int = 56,
    tag_size: int = 22,
    tag_gap: int = 16,
    cols: int = 4,
    lineup: list[tuple[str, str]] | None = None,
) -> tuple[Image.Image, Image.Image]:
    chars = empty(w, h)
    ui = empty(w, h)
    lineup = lineup or ENEMY_LINEUP
    margin = max(18, w // 40)
    for i, (name, key) in enumerate(lineup):
        sprite = fit_enemy_height(lib[f"ch:enemy-{key}"], height)
        col, row = i % cols, i // cols
        cx = int((col + 0.5) * w / cols)
        half = sprite.width // 2
        cx = max(margin + half, min(w - margin - half, cx))
        fy = feet_y + row * (height + row_gap)
        paste_feet_sprite(chars, sprite, cx, fy)
        # Keep the name fully under the feet so the label never covers the outline.
        tag_y = fy + tag_gap
        nametag(ui, name, cx, tag_y, size=tag_size)
    return chars, ui


def make_square_launch(lib, title, subtitle, cta, footer=None):
    w = h = 1080
    bg = cover(lib["bg:island-square"], w, h, (0.5, 0.42))
    chars = empty(w, h)
    ui = gradient_ui(w, h, top=False, height_ratio=0.38, max_alpha=175)
    d = ImageDraw.Draw(ui)
    draw_centered(d, title, 760, font_round(46), WHITE, w)
    draw_centered(d, subtitle, 824, font_avenir(26, "medium"), CREAM, w)
    if cta:
        pill(ui, cta, 890, size=28)
    if footer:
        d.rectangle((0, 1028, w, h), fill=(74, 29, 46, 210))
        draw_centered(d, footer, 1040, font_avenir(22, "demi"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 520, xy=(0, 36), center=True)
    return bg, chars, ui, logo


def build() -> None:
    lib = prepare_library()
    montaggi = LAYERS / "montaggi"

    # Instagram
    ig = OUT / "01-instagram"
    jobs = []

    bg, chars, ui, logo = make_square_launch(
        lib, "The sweet world of numbers", "Solve. Battle. Collect.", "JOIN THE PLAYTEST", "forgeplay.studio"
    )
    jobs.append((montaggi / "instagram" / "feed-01-lancio", ig / "feed-01-lancio-1080.jpg", bg, chars, ui, logo))

    # battle
    w = h = 1080
    bg = cover(lib["bg:battle-candy"], w, h, (0.5, 0.55))
    chars = empty(w, h)
    place_clash(chars, lib, "finn", "waffle", 250, 540, 828)
    ui = gradient_ui(w, h, top=False, height_ratio=0.28, max_alpha=170)
    equation_plaque(ui, y_ratio=0.30)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Math is your weapon", 868, font_round(42), WHITE, w)
    draw_centered(d, "Draw the bow, then strike.", 926, font_avenir(26, "medium"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 340, xy=(0, 18), center=True)
    jobs.append((montaggi / "instagram" / "feed-02-battaglia", ig / "feed-02-battaglia-1080.jpg", bg, chars, ui, logo))

    # heroes
    bg = cover(lib["bg:island-square"], w, h, (0.5, 1.0), zoom=2.08)
    chars, tags = heroes_layer(lib, w, h, feet_y=628, height=148, row_gap=148, tag_size=22, tag_gap=12)
    ui = Image.alpha_composite(gradient_ui(w, h, top=True, height_ratio=0.22, max_alpha=110), tags)
    ui = Image.alpha_composite(ui, gradient_ui(w, h, top=False, height_ratio=0.16, max_alpha=130))
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Choose your hero", 1004, font_round(40), WHITE, w)
    logo = place_logo(lib["logo"], (w, h), 320, xy=(0, 16), center=True)
    jobs.append((montaggi / "instagram" / "feed-03-eroi", ig / "feed-03-eroi-1080.jpg", bg, chars, ui, logo))

    # math
    bg = cover(lib["bg:island-square"], w, h, (0.5, 0.5))
    chars = empty(w, h)
    ui = Image.alpha_composite(gradient_ui(w, h, False, 0.30, 160), empty(w, h))
    math_ops_board(ui)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Add. Subtract. Multiply. Divide.", 800, font_round(40), WHITE, w)
    draw_centered(d, "The 4 operations, inside an adventure.", 860, font_avenir(26, "medium"), CREAM, w)
    d.rectangle((0, 1028, w, h), fill=(74, 29, 46, 210))
    draw_centered(d, "IT  ·  EN  ·  ES", 1040, font_avenir(22, "demi"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 420, xy=(0, 28), center=True)
    jobs.append((montaggi / "instagram" / "feed-04-matematica", ig / "feed-04-matematica-1080.jpg", bg, chars, ui, logo))

    # loot
    bg = cover(lib["bg:loot-candy"], w, h, (0.5, 0.72), zoom=1.18)
    chars = empty(w, h)
    chest = fit_height(lib["ch:loot-chest"], 250)
    sword = fit_height(lib["ch:loot-sword"], 150)
    shield = fit_height(lib["ch:loot-shield"], 145)
    paste_feet_sprite(chars, chest, 540, 772)
    paste_feet_sprite(chars, sword, 188, 772)
    paste_feet_sprite(chars, shield, 892, 772)
    ui = gradient_ui(w, h, False, 0.30, 170)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Open the chest", 820, font_round(46), WHITE, w)
    draw_centered(d, "Weapons, shields, and hearts after every win.", 884, font_avenir(24, "medium"), CREAM, w)
    d.rectangle((0, 1028, w, h), fill=(74, 29, 46, 210))
    draw_centered(d, "Rarity loot", 1040, font_avenir(22, "demi"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 420, xy=(0, 28), center=True)
    jobs.append((montaggi / "instagram" / "feed-05-loot", ig / "feed-05-loot-1080.jpg", bg, chars, ui, logo))

    # map
    bg = cover(lib["bg:world-map"], w, h, (0.5, 0.5))
    chars = empty(w, h)
    ui = gradient_ui(w, h, False, 0.34, 175)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Explore the island", 800, font_round(46), WHITE, w)
    draw_centered(d, "Forest, candy, snow, desert.", 862, font_avenir(26, "medium"), CREAM, w)
    pill(ui, "PLAY THE ADVENTURE", 920, size=28)
    logo = place_logo(lib["logo"], (w, h), 420, xy=(0, 28), center=True)
    jobs.append((montaggi / "instagram" / "feed-06-mappa", ig / "feed-06-mappa-1080.jpg", bg, chars, ui, logo))

    # enemies
    w = h = 1080
    bg = cover(lib["bg:battle-candy"], w, h, (0.5, 0.96), zoom=1.42)
    chars, tags = enemies_layer(lib, w, h, feet_y=575, height=188, row_gap=92, tag_size=22, tag_gap=16, cols=4)
    ui = Image.alpha_composite(gradient_ui(w, h, top=True, height_ratio=0.18, max_alpha=90), tags)
    ui = Image.alpha_composite(ui, gradient_ui(w, h, top=False, height_ratio=0.18, max_alpha=150))
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Candy monsters await", 1008, font_round(40), WHITE, w)
    logo = place_logo(lib["logo"], (w, h), 320, xy=(0, 16), center=True)
    jobs.append((montaggi / "instagram" / "feed-07-nemici", ig / "feed-07-nemici-1080.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:battle-falls"], w, h, (0.5, 0.58))
    chars = empty(w, h)
    place_clash(chars, lib, "finn", "jelly", 250, 540, 828)
    ui = gradient_ui(w, h, top=False, height_ratio=0.28, max_alpha=170)
    equation_plaque(ui, "8 - 3 = 5", y_ratio=0.30)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Finn vs Jelly", 868, font_round(42), WHITE, w)
    draw_centered(d, "Subtract, then strike.", 926, font_avenir(26, "medium"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 340, xy=(0, 18), center=True)
    jobs.append((montaggi / "instagram" / "feed-08-scontro-jelly", ig / "feed-08-scontro-jelly-1080.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:battle-forest"], w, h, (0.5, 0.62))
    chars = empty(w, h)
    place_clash(chars, lib, "freya", "croissant", 250, 540, 828)
    ui = gradient_ui(w, h, top=False, height_ratio=0.28, max_alpha=170)
    equation_plaque(ui, "4 × 2 = 8", y_ratio=0.30)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "Freya vs Croissant", 868, font_round(42), WHITE, w)
    draw_centered(d, "Multiply, then strike.", 926, font_avenir(26, "medium"), CREAM, w)
    logo = place_logo(lib["logo"], (w, h), 340, xy=(0, 18), center=True)
    jobs.append((montaggi / "instagram" / "feed-09-scontro-croissant", ig / "feed-09-scontro-croissant-1080.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:battle-forest"], w, h, (0.5, 0.96), zoom=1.38)
    chars, tags = enemies_layer(
        lib, w, h, feet_y=575, height=188, row_gap=92, tag_size=22, tag_gap=16, cols=4, lineup=ENEMY_LINEUP_B
    )
    ui = Image.alpha_composite(gradient_ui(w, h, top=True, height_ratio=0.18, max_alpha=90), tags)
    ui = Image.alpha_composite(ui, gradient_ui(w, h, top=False, height_ratio=0.18, max_alpha=150))
    d = ImageDraw.Draw(ui)
    draw_centered(d, "More candy monsters", 1008, font_round(40), WHITE, w)
    logo = place_logo(lib["logo"], (w, h), 320, xy=(0, 16), center=True)
    jobs.append((montaggi / "instagram" / "feed-10-nemici-2", ig / "feed-10-nemici-2-1080.jpg", bg, chars, ui, logo))

    # portrait
    w, h = 1080, 1350
    bg = cover(lib["bg:island-story"], w, h, (0.5, 0.45))
    chars = empty(w, h)
    ui = gradient_ui(w, h, False, 0.32, 175)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "An RPG for learning through play", 1040, font_round(38), WHITE, w)
    draw_centered(d, "Equations, candy monsters, heroes.", 1100, font_avenir(26, "medium"), CREAM, w)
    pill(ui, "DISCOVER CANDY MATH LAND", 1170, size=26)
    logo = place_logo(lib["logo"], (w, h), 560, xy=(0, 48), center=True)
    jobs.append((montaggi / "instagram" / "portrait-01-lancio", ig / "portrait-01-lancio-1080x1350.jpg", bg, chars, ui, logo))

    def story(kicker, title, body, cta, with_heroes=False):
        w, h = 1080, 1920
        if with_heroes:
            bg = cover(lib["bg:island-story"], w, h, (0.5, 1.0), zoom=1.92)
        else:
            bg = cover(lib["bg:island-story"], w, h, (0.5, 0.48))
        chars = empty(w, h)
        ui = Image.alpha_composite(gradient_ui(w, h, True, 0.30, 140), gradient_ui(w, h, False, 0.24, 170))
        d = ImageDraw.Draw(ui)
        draw_centered(d, kicker, 620, font_avenir(28, "demi"), GOLD, w)
        draw_centered(d, title, 668, font_round(56), WHITE, w)
        draw_centered(d, body, 748, font_avenir(30, "medium"), CREAM, w)
        if with_heroes:
            chars, tags = heroes_layer(lib, w, h, feet_y=1268, height=176, row_gap=168, tag_size=24, tag_gap=14)
            ui = Image.alpha_composite(ui, tags)
        pill(ui, cta, 1768 if with_heroes else 1680, size=34)
        logo = place_logo(lib["logo"], (w, h), 620, xy=(0, 180), center=True)
        return bg, chars, ui, logo

    jobs.append((montaggi / "instagram" / "story-01-lancio", ig / "story-01-lancio-1080x1920.jpg", *story("FORGEPLAY STUDIO", "Candy Math Land", "The sweet world of numbers", "SWIPE TO PLAY")))
    jobs.append((montaggi / "instagram" / "story-02-playtest", ig / "story-02-playtest-1080x1920.jpg", *story("PLAYTEST", "Help us make it better", "Sign up and try the game early", "forgeplay.it/join-us")))
    jobs.append((montaggi / "instagram" / "story-03-eroi", ig / "story-03-eroi-1080x1920.jpg", *story("HEROES", "Choose your hero", "Finn and Freya start with you", "FINN  ·  FREYA  ·  AND MORE", with_heroes=True)))

    w, h = 1080, 1920
    bg = cover(lib["bg:battle-mobile"], w, h, (0.5, 0.58))
    chars, tags = enemies_layer(lib, w, h, feet_y=968, height=172, row_gap=64, tag_size=22, tag_gap=14, cols=2)
    ui = Image.alpha_composite(gradient_ui(w, h, True, 0.28, 140), gradient_ui(w, h, False, 0.16, 150))
    ui = Image.alpha_composite(ui, tags)
    d = ImageDraw.Draw(ui)
    draw_centered(d, "MONSTERS", 620, font_avenir(28, "demi"), GOLD, w)
    draw_centered(d, "Candy enemies", 668, font_round(56), WHITE, w)
    draw_centered(d, "Each one guards a math challenge", 748, font_avenir(30, "medium"), CREAM, w)
    pill(ui, "SOLVE AND STRIKE", 1768, size=34)
    logo = place_logo(lib["logo"], (w, h), 620, xy=(0, 180), center=True)
    jobs.append((montaggi / "instagram" / "story-04-nemici", ig / "story-04-nemici-1080x1920.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:battle-mobile"], w, h, (0.5, 0.42))
    chars = empty(w, h)
    place_clash(chars, lib, "finn", "waffle", 380, 540, 1560)
    ui = Image.alpha_composite(gradient_ui(w, h, True, 0.26, 130), gradient_ui(w, h, False, 0.22, 170))
    d = ImageDraw.Draw(ui)
    draw_centered(d, "BATTLE", 620, font_avenir(28, "demi"), GOLD, w)
    draw_centered(d, "Bow drawn, ready to strike", 668, font_round(52), WHITE, w)
    draw_centered(d, "A correct answer is the attack", 748, font_avenir(30, "medium"), CREAM, w)
    pill(ui, "JOIN THE PLAYTEST", 1768, size=34)
    logo = place_logo(lib["logo"], (w, h), 620, xy=(0, 180), center=True)
    jobs.append((montaggi / "instagram" / "story-05-scontro", ig / "story-05-scontro-1080x1920.jpg", bg, chars, ui, logo))

    carousel = [
        ("island-square", "1/5  Enter the island", "A candy educational RPG", None),
        ("island-square", "2/5  Solve equations", "The operations become magic", "math"),
        ("battle-candy", "3/5  Battle the monsters", "Every correct answer hits", "battle"),
        ("loot-candy", "4/5  Open the chests", "Loot, hearts, and power-ups", "loot"),
        ("island-square", "5/5  Choose your hero", "Finn, Freya, Gunnar, Kael, Vale, Eldin", "heroes"),
    ]
    for i, (bg_key, title, sub, kind) in enumerate(carousel, 1):
        w = h = 1080
        if kind == "heroes":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 1.0), zoom=2.08)
        elif kind == "loot":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.72), zoom=1.18)
        else:
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.48))
        chars = empty(w, h)
        ui = gradient_ui(w, h, False, 0.30, 175)
        if kind == "math":
            math_ops_board(ui)
        elif kind == "battle":
            place_clash(chars, lib, "finn", "waffle", 230, 540, 848)
            equation_plaque(ui, y_ratio=0.30)
        elif kind == "loot":
            chest = fit_height(lib["ch:loot-chest"], 280)
            paste_feet_sprite(chars, chest, 540, 812)
        elif kind == "heroes":
            chars, tags = heroes_layer(lib, w, h, feet_y=548, height=136, row_gap=142, tag_size=20, tag_gap=10)
            ui = Image.alpha_composite(ui, tags)
        d = ImageDraw.Draw(ui)
        title_y = 928 if kind == "heroes" else 900
        sub_y = 984 if kind == "heroes" else 956
        draw_centered(d, title, title_y, font_round(40), WHITE, w)
        draw_centered(d, sub, sub_y, font_avenir(26, "medium"), CREAM, w)
        logo_w = 300 if kind in {"heroes", "battle"} else 380
        logo = place_logo(lib["logo"], (w, h), logo_w, xy=(0, 22), center=True)
        jobs.append((montaggi / "instagram" / f"carousel-0{i}", ig / f"carousel-0{i}-1080.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:island-square"], 1080, 1080, (0.5, 0.55))
    chars = empty(1080, 1080)
    ui = empty(1080, 1080)
    logo = place_logo(lib["logo"], (1080, 1080), 640, xy=(0, 340), center=True)
    jobs.append((montaggi / "instagram" / "highlight-cover", ig / "highlight-cover-1080.jpg", bg, chars, ui, logo))

    # LinkedIn
    li = OUT / "02-linkedin"

    def landscape(bg_key, w, h, headline, sub, cta, footer, logo_w=320, focus=(0.5, 0.48), chars_mode=None, zoom=1.0):
        bg = cover(lib[f"bg:{bg_key}"], w, h, focus, zoom=zoom)
        chars = empty(w, h)
        if chars_mode == "heroes":
            finn = fit_sprite_height(lib["ch:hero-finn"], int(h * 0.58))
            freya = fit_sprite_height(lib["ch:hero-freya"], int(h * 0.58))
            feet = h - 36
            gap = 18
            freya_cx = w - 28 - freya.width // 2
            finn_cx = freya_cx - freya.width // 2 - gap - finn.width // 2
            paste_feet_sprite(chars, finn, finn_cx, feet)
            paste_feet_sprite(chars, freya, freya_cx, feet)
        ui = empty(w, h)
        panel = empty(w, h)
        pd = ImageDraw.Draw(panel)
        for i in range(int(w * 0.58)):
            alpha = int(175 * (1 - i / (w * 0.58)))
            pd.line([(i, 0), (i, h)], fill=(40, 12, 28, alpha))
        ui = Image.alpha_composite(ui, panel)
        d = ImageDraw.Draw(ui)
        d.text((42, int(h * 0.42)), headline, font=font_round(40 if w >= 1400 else 32), fill=WHITE)
        d.text((42, int(h * 0.42) + 54), sub, font=font_avenir(22 if w >= 1400 else 18, "medium"), fill=CREAM)
        if cta:
            f = font_round(22)
            tw, th = text_size(d, cta, f)
            by = h - (78 if footer else 64)
            d.rounded_rectangle((42, by, 42 + tw + 40, by + th + 22), radius=24, fill=PINK)
            d.text((62, by + 8), cta, font=f, fill=WHITE)
        if footer:
            d.rectangle((0, h - 48, w, h), fill=(74, 29, 46, 210))
            d.text((42, h - 36), footer, font=font_avenir(20, "demi"), fill=CREAM)
        logo = place_logo(lib["logo"], (w, h), logo_w, xy=(28, 24), center=False)
        return bg, chars, ui, logo

    jobs.append((montaggi / "linkedin" / "post-01-studio", li / "post-01-studio-1200x627.jpg", *landscape("island-landscape", 1200, 627, "Games that help you grow", "Candy Math Land  ·  Educational RPG", "Coming soon", None, logo_w=260)))
    jobs.append((montaggi / "linkedin" / "post-02-edtech", li / "post-02-edtech-1200x627.jpg", *landscape("island-landscape", 1200, 627, "Learning that feels like play", "Math practice wrapped in an adventure", "forgeplay.studio", None, logo_w=250, focus=(0.62, 0.78), chars_mode="heroes", zoom=1.22)))

    bg, chars, ui, logo = make_square_launch(lib, "An educational RPG", "Solve equations. Battle candy monsters.", "FORGEPLAY STUDIO", "forgeplay.studio")
    jobs.append((montaggi / "linkedin" / "post-03-square", li / "post-03-square-1080.jpg", bg, chars, ui, logo))

    jobs.append((montaggi / "linkedin" / "post-04-battaglia", li / "post-04-battaglia-1200x627.jpg", *landscape("battle-arena", 1200, 627, "Heroes battle candy monsters", "A solved equation starts the attack", "See the playtest", None, logo_w=240, focus=(0.5, 0.58))))
    bg, chars, ui, logo = jobs[-1][2:]
    place_clash(chars, lib, "finn", "macaron", 200, 556, 535)
    ui = battle_banner_ui(1200, 627, "Heroes battle candy monsters", "A solved equation starts the attack", "See the playtest", left=292)
    jobs[-1] = (jobs[-1][0], jobs[-1][1], bg, chars, ui, logo)

    w, h = 1584, 396
    bg = cover(lib["bg:world-map"], w, h, (0.5, 0.42))
    chars = empty(w, h)
    ui = empty(w, h)
    d = ImageDraw.Draw(ui)
    d.rounded_rectangle((430, 118, 1180, 286), radius=28, fill=(28, 10, 22, 150))
    d.text((458, 148), "Candy Math Land", font=font_round(42), fill=WHITE)
    d.text((458, 206), "Educational RPG by ForgePlay Studio", font=font_avenir(22, "medium"), fill=CREAM)
    logo = place_logo(lib["logo"], (w, h), 230, xy=(28, 78), center=False)
    jobs.append((montaggi / "linkedin" / "cover", li / "cover-1584x396.jpg", bg, chars, ui, logo))

    # X
    xdir = OUT / "03-x"
    jobs.append((montaggi / "x" / "post-01-lancio", xdir / "post-01-lancio-1600x900.jpg", *landscape("island-landscape", 1600, 900, "Candy Math Land", "Solve. Battle. Collect. An educational RPG.", "Playtest soon", "forgeplay.studio", logo_w=320)))
    jobs.append((montaggi / "x" / "post-02-battaglia", xdir / "post-02-battaglia-1600x900.jpg", *landscape("battle-candy", 1600, 900, "Math is your weapon", "Correct answers hit. Wrong answers miss.", "Candy Math Land", None, logo_w=280, chars_mode=None)))
    bg, chars, ui, logo = jobs[-1][2:]
    place_clash(chars, lib, "finn", "waffle", 310, 800, 830)
    ui = battle_banner_ui(1600, 900, "Math is your weapon", "Correct answers hit. Wrong answers miss.", "Candy Math Land", left=332)
    jobs[-1] = (jobs[-1][0], jobs[-1][1], bg, chars, ui, logo)

    jobs.append((montaggi / "x" / "post-03-scontro-kael", xdir / "post-03-scontro-kael-1600x900.jpg", *landscape("battle-forest", 1600, 900, "Kael vs Caramel", "A forest clash. Solve 6 ÷ 2 = 3.", "Candy Math Land", None, logo_w=280, focus=(0.5, 0.62))))
    bg, chars, ui, logo = jobs[-1][2:]
    place_clash(chars, lib, "kael", "caramel-pop", 310, 800, 830)
    ui = battle_banner_ui(1600, 900, "Kael vs Caramel", "A forest clash. Solve 6 ÷ 2 = 3.", "Candy Math Land", left=332)
    jobs[-1] = (jobs[-1][0], jobs[-1][1], bg, chars, ui, logo)

    jobs.append((montaggi / "x" / "post-04-scontro-vale", xdir / "post-04-scontro-vale-1600x900.jpg", *landscape("battle-snow", 1600, 900, "Vale vs Peppermint", "Snow path. Solve the sum, then strike.", "Candy Math Land", None, logo_w=280, focus=(0.5, 0.62))))
    bg, chars, ui, logo = jobs[-1][2:]
    place_clash(chars, lib, "vale", "peppermint", 310, 800, 830)
    ui = battle_banner_ui(1600, 900, "Vale vs Peppermint", "Snow path. Solve the sum, then strike.", "Candy Math Land", left=332)
    jobs[-1] = (jobs[-1][0], jobs[-1][1], bg, chars, ui, logo)

    bg, chars, ui, logo = make_square_launch(lib, "Coming soon", "Educational RPG by ForgePlay Studio", "FOLLOW FOR UPDATES")
    jobs.append((montaggi / "x" / "post-square", xdir / "post-square-1080.jpg", bg, chars, ui, logo))

    w, h = 1500, 500
    bg = cover(lib["bg:world-map"], w, h, (0.5, 0.42))
    chars = empty(w, h)
    ui = empty(w, h)
    d = ImageDraw.Draw(ui)
    d.rounded_rectangle((400, 188, 1180, 318), radius=24, fill=(28, 10, 22, 155))
    d.text((430, 210), "Candy Math Land", font=font_round(40), fill=WHITE)
    d.text((430, 262), "The sweet world of numbers  ·  ForgePlay Studio", font=font_avenir(22, "medium"), fill=CREAM)
    logo = place_logo(lib["logo"], (w, h), 280, xy=(36, 90), center=False)
    jobs.append((montaggi / "x" / "header", xdir / "header-1500x500.jpg", bg, chars, ui, logo))

    # Website
    web = OUT / "04-sito-forgeplay"
    w, h = 1920, 1080
    bg = cover(lib["bg:island-landscape"], w, h, (0.55, 0.48))
    chars = empty(w, h)
    ui = empty(w, h)
    pd = ImageDraw.Draw(ui)
    for i in range(980):
        alpha = int(175 * (1 - i / 980))
        pd.line([(i, 0), (i, h)], fill=(28, 10, 22, alpha))
    d = ImageDraw.Draw(ui)
    d.text((72, 430), "Candy Math Land", font=font_round(72), fill=WHITE)
    d.text((72, 522), "The sweet world of numbers", font=font_avenir(34, "medium"), fill=CREAM)
    d.text((72, 578), "Educational RPG  ·  Work in progress", font=font_avenir(26, "demi"), fill=GOLD)
    f = font_round(28)
    cta = "Join the playtest"
    tw, th = text_size(d, cta, f)
    d.rounded_rectangle((72, 650, 72 + tw + 48, 650 + th + 28), radius=28, fill=PINK)
    d.text((96, 660), cta, font=f, fill=WHITE)
    logo = place_logo(lib["logo"], (w, h), 420, xy=(64, 80), center=False)
    jobs.append((montaggi / "sito" / "hero", web / "hero-1920x1080.jpg", bg, chars, ui, logo))

    w, h = 1200, 675
    bg = cover(lib["bg:island-landscape"], w, h, (0.55, 0.48))
    chars = empty(w, h)
    ui = empty(w, h)
    pd = ImageDraw.Draw(ui)
    for i in range(640):
        alpha = int(190 * (1 - i / 640))
        pd.line([(i, 0), (i, h)], fill=(40, 12, 28, alpha))
    d = ImageDraw.Draw(ui)
    d.text((42, 360), "Candy Math Land", font=font_round(42), fill=WHITE)
    d.text((42, 418), "Educational RPG by ForgePlay Studio", font=font_avenir(22, "medium"), fill=CREAM)
    d.text((42, 575), "forgeplay.studio", font=font_avenir(22, "demi"), fill=GOLD)
    logo = place_logo(lib["logo"], (w, h), 340, xy=(36, 28), center=False)
    jobs.append((montaggi / "sito" / "og", web / "og-1200x675.jpg", bg, chars, ui, logo))

    jobs.append((montaggi / "sito" / "card-gioco", web / "card-gioco-1200x675.jpg", *landscape("island-landscape", 1200, 675, "Candy Math Land", "Solve equations. Explore the island.", "Coming soon", None, logo_w=280)))

    # features — 16:9
    feat = [
        ("feature-matematica-1600x900.jpg", "island-landscape", "math"),
        ("feature-eroi-1600x900.jpg", "island-landscape", "heroes"),
        ("feature-mappa-1600x900.jpg", "world-map", None),
        ("feature-loot-1600x900.jpg", "loot-candy", "loot"),
        ("feature-nemici-1600x900.jpg", "battle-candy", "enemies"),
        ("feature-scontro-1600x900.jpg", "battle-candy", "clash"),
    ]
    for filename, bg_key, kind in feat:
        w, h = 1600, 900
        if kind == "heroes":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.72))
        elif kind == "loot":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.68), zoom=1.08)
        elif kind == "enemies":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.96), zoom=1.36)
        elif kind == "clash":
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.58))
        else:
            bg = cover(lib[f"bg:{bg_key}"], w, h, (0.5, 0.5))
        chars = empty(w, h)
        ui = empty(w, h)
        logo = empty(w, h)
        if kind == "math":
            math_ops_board(ui)
        elif kind == "heroes":
            chars, tags = heroes_layer(
                lib, w, h, feet_y=760, height=300, tag_size=26, tag_gap=16, scales=HERO_REL, cols=6
            )
            ui = tags
        elif kind == "loot":
            chest = fit_height(lib["ch:loot-chest"], 420)
            sword = fit_height(lib["ch:loot-sword"], 250)
            shield = fit_height(lib["ch:loot-shield"], 240)
            paste_feet_sprite(chars, chest, 800, 760)
            paste_feet_sprite(chars, sword, 280, 760)
            paste_feet_sprite(chars, shield, 1320, 760)
        elif kind == "enemies":
            chars, tags = enemies_layer(lib, w, h, feet_y=430, height=230, row_gap=96, tag_size=26, tag_gap=18, cols=4)
            ui = tags
        elif kind == "clash":
            place_clash(chars, lib, "finn", "waffle", 340, 800, 820)
        jobs.append((montaggi / "sito" / filename.replace(".jpg", ""), web / filename, bg, chars, ui, logo))

    extra_clashes = [
        ("scontro-cascata-1600x900.jpg", "battle-falls", "eldin", "popsicle", (0.5, 0.62)),
        ("scontro-neve-1600x900.jpg", "battle-snow", "vale", "mint-cone", (0.5, 0.62)),
        ("scontro-arena-1920x1080.jpg", "battle-arena", "finn", "peppermint", (0.5, 0.58)),
        ("scontro-foresta-1600x900.jpg", "battle-forest", "gunnar", "pretzel", (0.5, 0.62)),
    ]
    for filename, bg_key, hero_name, enemy_name, focus in extra_clashes:
        if filename.endswith("1920x1080.jpg"):
            w, h = 1920, 1080
            clash_h, feet = 420, 1000
        else:
            w, h = 1600, 900
            clash_h, feet = 320, 830
        bg = cover(lib[f"bg:{bg_key}"], w, h, focus)
        chars = empty(w, h)
        place_clash(chars, lib, hero_name, enemy_name, clash_h, w // 2, feet)
        jobs.append((montaggi / "sito" / filename.replace(".jpg", ""), web / filename, bg, chars, empty(w, h), empty(w, h)))

    w, h = 1920, 1080
    bg = cover(lib["bg:world-map"], w, h, (0.55, 0.48))
    chars = empty(w, h)
    ui = empty(w, h)
    pd = ImageDraw.Draw(ui)
    for i in range(1180):
        alpha = int(175 * (1 - i / 1180))
        pd.line([(i, 0), (i, h)], fill=(28, 10, 22, alpha))
    d = ImageDraw.Draw(ui)
    d.text((56, 620), "Coming soon on ForgePlay Studio", font=font_round(48), fill=WHITE)
    d.text((56, 688), "An adventure where every equation counts.", font=font_avenir(28, "medium"), fill=CREAM)
    logo = place_logo(lib["logo"], (w, h), 320, xy=(48, 56), center=False)
    jobs.append((montaggi / "sito" / "banner-coming-soon", web / "banner-coming-soon-1920x1080.jpg", bg, chars, ui, logo))

    bg = cover(lib["bg:island-landscape"], 1600, 900, (0.5, 0.48))
    jobs.append((montaggi / "sito" / "thumbnail", web / "thumbnail-1600x900.jpg", bg, empty(1600, 900), empty(1600, 900), empty(1600, 900)))

    w, h = 1200, 675
    bg = cover(lib["bg:island-landscape"], w, h, (0.5, 0.48))
    chars = empty(w, h)
    ui = empty(w, h)
    logo = place_logo(lib["logo"], (w, h), 520, xy=(0, 70), center=True)
    jobs.append((montaggi / "sito" / "splash", web / "splash-ufficiale-1200x675.jpg", bg, chars, ui, logo))

    for stack_dir, export_path, bg, chars, ui, logo in jobs:
        save_stack(stack_dir, export_path, bg, chars, ui, logo)

    print(f"Built {len(jobs)} layered exports in {OUT}")


if __name__ == "__main__":
    build()
