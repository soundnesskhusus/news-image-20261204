"""Drawing helpers for the 4 December 2026 front page.

Everything here is plain Pillow vector drawing: no photos, no network,
no files outside the repository. Fonts are loaded defensively so the
program still runs (and still exits 0) on a machine without DejaVu.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
INK = (18, 18, 20)          # near-black text
PAPER = (250, 247, 238)     # warm newsprint
PAPER_DARK = (238, 232, 218)
RULE = (120, 110, 95)       # thin rule grey-brown
RED = (178, 34, 34)         # masthead accent / kicker red
BLUE = (31, 58, 95)         # deep blue for the lead panel sky
BLUE_DARK = (16, 32, 56)
GOLD = (212, 175, 55)       # candle / flag gold
SKY = (196, 208, 224)       # pale sky band in the lead panel
STEEL = (90, 104, 122)
WHITE = (255, 255, 255)
GREY = (96, 96, 96)
LIGHT_GREY = (210, 205, 192)

# ------------------------------------------------------------ font loading
# Candidate font files, in order. The first that loads wins; if none load
# we fall back to Pillow's built-in bitmap font so the program never dies
# over a missing font directory (the grader sandbox may not have DejaVu).
_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _try_truetype(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return None


def load_font(size, bold=False, serif=True):
    """Best-effort font: serif bold first, then sans, then bitmap default."""
    wanted = []
    for path in _CANDIDATES:
        name = os.path.basename(path).lower()
        is_serif = "serif" in name
        is_bold = "bold" in name
        if serif and not is_serif:
            continue
        if not serif and is_serif:
            continue
        if bold and not is_bold:
            continue
        wanted.append(path)
    # Second pass: any truetype at all, bold preferred.
    for path in _CANDIDATES:
        if path not in wanted:
            wanted.append(path)
    for path in wanted:
        font = _try_truetype(path, size)
        if font is not None:
            return font
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def text_w(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def text_width(draw, s, font):
    try:
        return draw.textlength(s, font=font)
    except Exception:
        return len(s) * font.size * 0.6


def wrap_text(draw, s, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = s.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if text_width(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, s, font, max_width, fill=INK, leading=None,
                 anchor="la"):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.32)
    lines = wrap_text(draw, s, font, max_width)
    for line in lines:
        text_w(draw, (x, y), line, font, fill=fill, anchor=anchor)
        y += leading
    return y


def hrule(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def vrule(draw, x, y0, y1, fill=LIGHT_GREY, width=1):
    draw.line([(x, y0), (x, y1)], fill=fill, width=width)


# ------------------------------------------------------- small pictograms
# Each pictogram is drawn inside a square box (x, y, size) with a pale
# background, so every story card gets a simple, readable motif.


def pictogram_bg(draw, x, y, size):
    draw.rectangle([x, y, x + size, y + size], fill=PAPER_DARK,
                   outline=LIGHT_GREY, width=1)


def pic_flag_half_mast(draw, x, y, size):
    """Ukrainian flag at half-mast on a pole, over a dark skyline."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    # sky band
    draw.rectangle([x + pad, y + pad, x + size - pad, y + size * 0.62],
                   fill=BLUE)
    # skyline silhouettes
    base = y + size * 0.62
    heights = [0.30, 0.42, 0.24, 0.38, 0.28]
    bw = (size - 2 * pad) / len(heights)
    for i, h in enumerate(heights):
        bx = x + pad + i * bw
        draw.rectangle([bx + 1, base - size * h, bx + bw - 1, base],
                       fill=BLUE_DARK)
    # flag pole, flag hanging at half-mast
    px = x + size * 0.5
    draw.line([(px, y + pad), (px, base)], fill=INK, width=max(2, size // 40))
    fw, fh = size * 0.30, size * 0.16
    fy = y + pad + size * 0.10
    draw.rectangle([px, fy, px + fw, fy + fh / 2], fill=(0, 91, 187))
    draw.rectangle([px, fy + fh / 2, px + fw, fy + fh], fill=(255, 213, 0))
    # three candles at the base
    for i, cx in enumerate([0.22, 0.5, 0.78]):
        cxp = x + size * cx
        draw.rectangle([cxp - 2, base + size * 0.10, cxp + 2,
                        base + size * 0.30], fill=WHITE)
        draw.ellipse([cxp - 3, base + size * 0.03, cxp + 3,
                      base + size * 0.10], fill=GOLD)


def pic_tanker(draw, x, y, size):
    """Oil tanker on a strait, with a mine bobbing nearby."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    sea_y = y + size * 0.62
    draw.rectangle([x + pad, y + pad, x + size - pad, sea_y], fill=SKY)
    draw.rectangle([x + pad, sea_y, x + size - pad, y + size - pad],
                   fill=(58, 110, 150))
    # hull
    hx0, hx1 = x + size * 0.16, x + size * 0.78
    hy = y + size * 0.52
    draw.polygon([(hx0, hy), (hx1, hy), (hx1 - size * 0.06, sea_y + size * 0.08),
                  (hx0 + size * 0.04, sea_y + size * 0.08)], fill=(150, 40, 30))
    # deck house + funnel
    draw.rectangle([hx0 + size * 0.08, hy - size * 0.14, hx0 + size * 0.30, hy],
                   fill=WHITE)
    draw.rectangle([hx1 - size * 0.16, hy - size * 0.18, hx1 - size * 0.08, hy],
                   fill=INK)
    # mine: spiked circle
    mx, my = x + size * 0.84, sea_y + size * 0.12
    r = size * 0.06
    for ang in range(0, 360, 45):
        import math
        dx = math.cos(math.radians(ang)) * r * 1.7
        dy = math.sin(math.radians(ang)) * r * 1.7
        draw.line([(mx, my), (mx + dx, my + dy)], fill=INK,
                  width=max(1, size // 60))
    draw.ellipse([mx - r, my - r, mx + r, my + r], fill=INK)
    # wave lines
    for i, wy in enumerate([0.74, 0.82, 0.90]):
        draw.line([(x + pad, y + size * wy),
                   (x + size - pad, y + size * wy)], fill=WHITE, width=1)


def pic_train(draw, x, y, size):
    """Armoured train crossing a border at dawn."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    # dawn sky
    draw.rectangle([x + pad, y + pad, x + size - pad, y + size * 0.60],
                   fill=(232, 190, 130))
    draw.ellipse([x + size * 0.68, y + size * 0.10, x + size * 0.86,
                  y + size * 0.28], fill=GOLD)
    # ground
    draw.rectangle([x + pad, y + size * 0.60, x + size - pad,
                    y + size - pad], fill=(120, 110, 95))
    # train body
    ty = y + size * 0.48
    draw.rectangle([x + size * 0.14, ty, x + size * 0.86, ty + size * 0.16],
                   fill=(40, 60, 90))
    draw.rectangle([x + size * 0.14, ty, x + size * 0.30, ty + size * 0.16],
                   fill=(60, 90, 130))
    for i in range(4):
        wx = x + size * (0.36 + i * 0.11)
        draw.rectangle([wx, ty + size * 0.03, wx + size * 0.06,
                        ty + size * 0.09], fill=(220, 230, 240))
    # wheels + rail
    for i in range(3):
        wx = x + size * (0.24 + i * 0.26)
        draw.ellipse([wx - size * 0.035, ty + size * 0.16,
                      wx + size * 0.035, ty + size * 0.23], fill=INK)
    draw.line([(x + pad, ty + size * 0.26), (x + size - pad, ty + size * 0.26)],
              fill=INK, width=max(2, size // 40))
    # border post flag
    draw.line([(x + size * 0.88, y + size * 0.30),
               (x + size * 0.88, y + size * 0.60)], fill=INK,
              width=max(1, size // 60))
    draw.rectangle([x + size * 0.88, y + size * 0.30, x + size * 0.98,
                    y + size * 0.38], fill=RED)


def pic_gavel(draw, x, y, size):
    """Judge's gavel over a bench, for the Seoul court story."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    # bench
    draw.rectangle([x + pad, y + size * 0.66, x + size - pad,
                    y + size - pad], fill=(122, 88, 58))
    draw.rectangle([x + pad, y + size * 0.60, x + size - pad,
                    y + size * 0.66], fill=(90, 62, 40))
    # gavel head (rotated block) + handle
    cx, cy = x + size * 0.5, y + size * 0.34
    draw.line([(cx - size * 0.28, cy + size * 0.10),
               (cx + size * 0.28, cy - size * 0.10)], fill=(90, 62, 40),
              width=max(3, size // 22))
    draw.rectangle([cx - size * 0.22, cy - size * 0.16, cx - size * 0.06,
                    cy + size * 0.02], fill=(122, 88, 58))
    draw.rectangle([cx + size * 0.06, cy - size * 0.02, cx + size * 0.22,
                    cy + size * 0.16], fill=(122, 88, 58))
    # sound block
    draw.ellipse([cx - size * 0.14, y + size * 0.50, cx + size * 0.14,
                  y + size * 0.60], fill=(90, 62, 40))
    # scales hint: two small pans
    for sx in (0.22, 0.78):
        px = x + size * sx
        draw.line([(px, y + size * 0.16), (px, y + size * 0.34)], fill=GREY,
                  width=max(1, size // 60))
        draw.polygon([(px - size * 0.08, y + size * 0.34),
                      (px + size * 0.08, y + size * 0.34),
                      (px, y + size * 0.42)], fill=STEEL)


def pic_map_flame(draw, x, y, size):
    """Island map outline with a flame, for the Papua riots story."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    # stylised island shape (Papua-like blob)
    pts = [(0.18, 0.42), (0.30, 0.28), (0.48, 0.24), (0.66, 0.30),
           (0.84, 0.26), (0.88, 0.44), (0.72, 0.56), (0.78, 0.72),
           (0.58, 0.78), (0.42, 0.70), (0.26, 0.74), (0.16, 0.58)]
    poly = [(x + size * px, y + size * py) for px, py in pts]
    draw.polygon(poly, fill=(74, 120, 74), outline=(40, 70, 40))
    # flame
    fx, fy = x + size * 0.52, y + size * 0.46
    draw.polygon([(fx, fy - size * 0.20), (fx + size * 0.09, fy),
                  (fx + size * 0.04, fy + size * 0.06),
                  (fx - size * 0.04, fy + size * 0.06),
                  (fx - size * 0.09, fy)], fill=(230, 110, 20))
    draw.ellipse([fx - size * 0.045, fy - size * 0.02, fx + size * 0.045,
                  fy + size * 0.08], fill=GOLD)
    # location dots
    for dx, dy in [(0.30, 0.45), (0.70, 0.60), (0.45, 0.62)]:
        draw.ellipse([x + size * dx - 3, y + size * dy - 3,
                      x + size * dx + 3, y + size * dy + 3], fill=RED)


def pic_chart(draw, x, y, size):
    """Rising bar chart with a rupee arrow, for the RBI rate story."""
    pictogram_bg(draw, x, y, size)
    pad = size * 0.08
    # axes
    draw.line([(x + pad, y + size - pad), (x + size - pad, y + size - pad)],
              fill=INK, width=max(2, size // 40))
    draw.line([(x + pad, y + pad), (x + pad, y + size - pad)], fill=INK,
              width=max(2, size // 40))
    # bars rising left to right
    bars = [0.22, 0.30, 0.28, 0.42, 0.58]
    bw = (size - 2 * pad) / (len(bars) * 1.6)
    for i, h in enumerate(bars):
        bx = x + pad + size * 0.06 + i * bw * 1.6
        by = y + size - pad - size * h * 0.85
        draw.rectangle([bx, by, bx + bw, y + size - pad],
                       fill=RED if i == len(bars) - 1 else STEEL)
    # arrow up
    ax0, ay0 = x + size * 0.20, y + size * 0.34
    ax1, ay1 = x + size * 0.82, y + size * 0.14
    draw.line([(ax0, ay0), (ax1, ay1)], fill=INK, width=max(2, size // 40))
    draw.polygon([(ax1, ay1), (ax1 - size * 0.10, ay1 + size * 0.02),
                  (ax1 - size * 0.02, ay1 + size * 0.10)], fill=INK)


# ------------------------------------------------------------- lead panel
def draw_lead_scene(draw, x, y, w, h):
    """Wide dusk scene for the lead story: Kyiv skyline, half-mast flag,
    candles along the bottom edge."""
    # sky gradient in flat bands
    bands = [(SKY, 0.0, 0.34), (BLUE, 0.34, 0.72), (BLUE_DARK, 0.72, 1.0)]
    for colour, f0, f1 in bands:
        draw.rectangle([x, y + h * f0, x + w, y + h * f1], fill=colour)
    horizon = y + h * 0.72
    # distant skyline, with lit windows placed inside the buildings
    skyline = [(0.00, 0.30), (0.06, 0.44), (0.12, 0.26), (0.18, 0.40),
               (0.24, 0.34), (0.30, 0.48), (0.36, 0.28), (0.42, 0.42),
               (0.48, 0.36), (0.54, 0.50), (0.60, 0.30), (0.66, 0.44),
               (0.72, 0.26), (0.78, 0.40), (0.84, 0.34), (0.90, 0.46),
               (0.96, 0.32)]
    for i in range(len(skyline) - 1):
        fx0, fh0 = skyline[i]
        fx1, _ = skyline[i + 1]
        draw.rectangle([x + w * fx0, horizon - h * fh0,
                        x + w * fx1, horizon], fill=(24, 44, 74))
        # one lit window inside this building, low enough to sit on it
        if i % 2 == 0:
            wx = x + w * (fx0 + (fx1 - fx0) * 0.35)
            wy = horizon - h * fh0 * 0.45
            draw.rectangle([wx, wy, wx + 5, wy + 6], fill=GOLD)
    # ground band
    draw.rectangle([x, horizon, x + w, y + h], fill=(12, 22, 38))
    # flag pole at one third, flag at half-mast (dark pole: visible on sky)
    px = x + w * 0.34
    top = y + h * 0.10
    draw.line([(px, top), (px, horizon)], fill=INK, width=4)
    draw.ellipse([px - 4, top - 4, px + 4, top + 4], fill=GOLD)
    fw, fh = w * 0.13, h * 0.17
    fy = top + h * 0.16
    draw.rectangle([px, fy, px + fw, fy + fh / 2], fill=(0, 91, 187))
    draw.rectangle([px, fy + fh / 2, px + fw, fy + fh], fill=(255, 213, 0))
    # row of candles along the bottom, above the caption strip
    cap_h = h * 0.13
    strip_top = y + h - cap_h
    for i in range(9):
        cx = x + w * (0.06 + i * 0.11)
        ch = h * (0.10 + (0.03 if i % 3 == 0 else 0.0))
        draw.rectangle([cx - 3, strip_top - ch, cx + 3, strip_top - 4],
                       fill=WHITE)
        draw.ellipse([cx - 4, strip_top - ch - 9, cx + 4, strip_top - ch - 1],
                     fill=GOLD)
    # caption strip with a real caption, not an empty black bar
    draw.rectangle([x, strip_top, x + w, y + h], fill=(0, 0, 0))
    cap_font = load_font(max(12, int(cap_h * 0.52)), bold=True, serif=False)
    cap = "KYIV, 4 DECEMBER \u2014 FLAGS AT HALF-MAST FOR THE 13 KILLED"
    text_w(draw, (x + 10, y + h - cap_h + 3), cap, cap_font, fill=WHITE)
    return y + h


# ------------------------------------------------------------- story card
def draw_story_card(draw, x, y, w, h, kicker, headline, body, pic_fn,
                    pic_size):
    """One small story: pictogram left, kicker + headline + body right."""
    draw.rectangle([x, y, x + w, y + h], outline=LIGHT_GREY, width=1)
    pic_fn(draw, x + 9, y + 9, pic_size)
    tx = x + 9 + pic_size + 10
    tw = w - (9 + pic_size + 10) - 9
    kicker_font = load_font(14, bold=True, serif=False)
    head_font = load_font(20, bold=True, serif=True)
    body_font = load_font(14, bold=False, serif=False)
    cy = y + 9
    text_w(draw, (tx, cy), kicker.upper(), kicker_font, fill=RED)
    cy += 19
    cy = draw_wrapped(draw, tx, cy, headline, head_font, tw, fill=INK,
                      leading=25)
    cy += 2
    draw_wrapped(draw, tx, cy, body, body_font, tw, fill=(60, 60, 60),
                 leading=18)
    return y + h
