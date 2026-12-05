#!/usr/bin/env python3
"""Draw THE WORLD TODAY - Evening Edition, Saturday 5 December 2026.

Six world-news stories, all first reported on Sat 5 Dec 2026.
Renders a 1024x1024 newspaper front page to entry.png.
Written from scratch for the v2 evening refresh (news-image-20261204).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: warm newsprint paper, deep navy masthead, signal red ---
PAPER = (247, 243, 234)
INK = (18, 18, 18)
NAVY = (13, 42, 71)
NAVY_LT = (27, 68, 104)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
GREY = (96, 96, 96)
RULE = (180, 174, 158)
PANEL = (255, 255, 255)
PANEL_EDGE = (205, 199, 184)
EMBER = (232, 116, 28)
SMOKE = (70, 70, 78)


def load_font(size, bold=False):
    """Never hard-fail on fonts: try DejaVu, fall back to the default font."""
    names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"] if bold else [
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
    for name in names:
        for base in ("/usr/share/fonts/truetype/dejavu",
                     "/usr/share/fonts", "/usr/local/share/fonts"):
            path = os.path.join(base, name)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except Exception:
        return ImageFont.load_default()


F_TITLE = load_font(64, bold=True)
F_SUB = load_font(21, bold=True)
F_KICK = load_font(17, bold=True)
F_HEAD = load_font(26, bold=True)
F_HEAD_SM = load_font(22, bold=True)
F_BODY = load_font(18)
F_BODY_SM = load_font(16)
F_FOOT = load_font(14)
F_NUM = load_font(15, bold=True)


def wrap(draw, text, font, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, max_w, leading, color=INK):
    """Draw a wrapped paragraph; return the y after the last line."""
    for line in wrap(draw, text, font, max_w):
        draw.text((x, y), line, font=font, fill=color)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, color=RULE):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def kicker(draw, x, y, text, bg):
    """Small coloured tag with white caps text; returns width used."""
    w = int(draw.textlength(text, font=F_KICK)) + 18
    draw.rounded_rectangle([x, y, x + w, y + 24], radius=4, fill=bg)
    draw.text((x + 9, y + 4), text, font=F_KICK, fill=(255, 255, 255))
    return w


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=F_TITLE)
    d.text(((W - tw) / 2, 14), title, font=F_TITLE, fill=(255, 255, 255))
    sub = "EVENING EDITION  •  SATURDAY 5 DECEMBER 2026"
    sw = d.textlength(sub, font=F_SUB)
    d.text(((W - sw) / 2, 88), sub, font=F_SUB, fill=GOLD)
    return img, d


def draw_lead(d):
    """Full-width lead panel: Fujian tunnel fire. Returns bottom y."""
    x0, y0, x1, y1 = 28, 136, 996, 424
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=PANEL,
                        outline=PANEL_EDGE, width=2)
    # --- illustration: tunnel mouth at night, fire glow, road ---
    ix0, iy0, ix1, iy1 = x0 + 14, y0 + 14, x0 + 430, y1 - 14
    d.rectangle([ix0, iy0, ix1, iy1], fill=(12, 14, 22))
    # tunnel arch
    d.pieslice([ix0 + 60, iy0 + 30, ix1 - 60, iy1 + 60], 180, 360,
               fill=(38, 40, 52))
    d.pieslice([ix0 + 95, iy0 + 70, ix1 - 95, iy1 + 40], 180, 360,
               fill=(16, 16, 24))
    # fire glow inside the arch
    for r, col in ((78, (120, 40, 8)), (58, (210, 84, 16)),
                   (38, (246, 158, 40)), (20, (255, 214, 90))):
        d.ellipse([ix0 + 208 - r, iy1 - 96 - r, ix0 + 208 + r, iy1 - 96 + r],
                  fill=col)
    # smoke curls
    for cx, cy, r in ((150, 90, 26), (185, 66, 20), (285, 82, 24),
                      (315, 60, 16)):
        d.ellipse([ix0 + cx - r, iy0 + cy - r, ix0 + cx + r, iy0 + cy + r],
                  fill=SMOKE)
    # road with dashed centre line
    d.rectangle([ix0, iy1 - 46, ix1, iy1], fill=(44, 44, 50))
    for bx in range(ix0 + 12, ix1 - 20, 44):
        d.rectangle([bx, iy1 - 25, bx + 24, iy1 - 21], fill=(230, 200, 60))
    d.text((ix0 + 10, iy1 - 118), "JIKENG TUNNEL • FUJIAN",
           font=F_KICK, fill=(255, 255, 255))
    # --- text column ---
    tx = x0 + 460
    kicker(d, tx, y0 + 18, "LEAD  •  CHINA", RED)
    y = y0 + 52
    y = para(d, tx, y, "26 killed in Fujian", F_HEAD, x1 - tx - 18, 32)
    y = para(d, tx, y, "tunnel fire", F_HEAD, x1 - tx - 18, 32)
    y += 6
    rule(d, tx, y, x1 - 18, width=2, color=RED)
    y += 10
    y = para(d, tx, y,
             "A semi-trailer caught fire inside the Jikeng Tunnel on the "
             "Shenhai Expressway late on Friday night. State media said "
             "26 people died, most from smoke inhalation, in one of "
             "China's deadliest road tunnel fires.",
             F_BODY, x1 - tx - 18, 23)
    y += 8
    d.text((tx, y), "CCTV  •  5 DEC", font=F_FOOT, fill=GREY)
    return y1


def story_panel(d, x0, y0, x1, y1, num, tag, tag_bg, headline, body, source):
    """One bordered story card with number, tag, headline, body, source."""
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=PANEL,
                        outline=PANEL_EDGE, width=2)
    d.text((x0 + 14, y0 + 10), num, font=F_NUM, fill=tag_bg)
    kicker(d, x0 + 44, y0 + 10, tag, tag_bg)
    y = y0 + 44
    y = para(d, x0 + 14, y, headline, F_HEAD_SM, x1 - x0 - 28, 27)
    y += 4
    y = para(d, x0 + 14, y, body, F_BODY_SM, x1 - x0 - 28, 21)
    d.text((x0 + 14, y1 - 24), source, font=F_FOOT, fill=GREY)


def draw_middle(d):
    """Two rows of two story cards each. Returns bottom y."""
    gap, top = 16, 440
    col_w = (996 - 28 - gap) // 2
    row_h, row_gap = 188, 12
    stories = [
        ("02", "PAKISTAN", NAVY_LT,
         "Gunmen storm mine camp, 5 dead",
         "Militants attacked Barrick's Reko Diq copper-gold camp in "
         "Balochistan before dawn. Four civilians and one guard were "
         "killed; about two dozen hostages are still held.",
         "AP  •  5 DEC"),
        ("03", "RED SEA", RED,
         "Houthi missile hits Saudi port pier",
         "A ballistic missile struck the floating pier at Farasan Port, "
         "the Saudi-led coalition said. Damage was limited and nobody "
         "was hurt; a missile and a drone aimed at Riyadh were stopped.",
         "XINHUA  •  5 DEC"),
        ("04", "THE GAMBIA", (46, 110, 62),
         "Gambia votes as Barrow seeks 3rd term",
         "More than 1.1 million voters cast marbles in a tense "
         "presidential poll. Incumbent Adama Barrow faces Ousainou "
         "Darboe and Talib Bensouda at 1,773 stations.",
         "ATLANTIC DIGEST  •  5 DEC"),
        ("05", "QATAR", (122, 84, 20),
         "Doha Forum opens: 'Redefining Trust'",
         "The 24th Doha Forum opened under the patronage of the Amir, "
         "with the UN chief receiving the Forum Award as leaders debate "
         "how to rebuild global trust.",
         "QNA  •  5 DEC"),
    ]
    for i, s in enumerate(stories):
        r, c = divmod(i, 2)
        x0 = 28 + c * (col_w + gap)
        y0 = top + r * (row_h + row_gap)
        story_panel(d, x0, y0, x0 + col_w, y0 + row_h, *s)
    return top + 2 * row_h + row_gap


def draw_bottom(d, y0):
    """Full-width closing panel: Kaniv strikes and Ukraine power cuts."""
    x0, x1, y1 = 28, 996, y0 + 112
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=NAVY,
                        outline=NAVY, width=2)
    d.text((x0 + 16, y0 + 12), "06", font=F_NUM, fill=GOLD)
    kicker(d, x0 + 48, y0 + 12, "UKRAINE", GOLD)
    para(d, x0 + 16, y0 + 40,
         "Kaniv hit as Ukraine faces day-long blackouts",
         F_HEAD_SM, x1 - x0 - 32, 27, color=(255, 255, 255))
    para(d, x0 + 16, y0 + 70,
         "Russian strikes hit Kaniv on Saturday morning and police closed the dam "
         "crossing; grid operator Ukrenergo ordered round-the-clock outages.",
         F_BODY_SM, x1 - x0 - 32, 20, color=(214, 222, 232))
    return y1


def draw_footer(d, y):
    rule(d, 28, y, 996, width=2, color=NAVY)
    d.text((28, y + 8),
           "THE WORLD TODAY — EVENING EDITION  •  All six stories first "
           "reported Saturday 5 December 2026.",
           font=F_FOOT, fill=GREY)
    d.text((28, y + 26),
           "Sources: CCTV • AP • Xinhua • Atlantic Digest • QNA • Ukrenergo",
           font=F_FOOT, fill=GREY)


if __name__ == "__main__":
    img, d = build()
    bottom = draw_lead(d)
    bottom = draw_middle(d)
    bottom = draw_bottom(d, bottom + 16)
    draw_footer(d, bottom + 14)
    img.save(OUT, "PNG")
    print("wrote", OUT, img.size)
