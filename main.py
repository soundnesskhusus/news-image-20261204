"""THE WORLD TODAY - 4 DEC 2026.

A newspaper front page drawn from scratch with Pillow. Six world-news
stories, all first reported on Friday 4 December 2026:

  1. Kyiv holds a day of mourning for 13 killed in Russian strikes
  2. Iran claims another tanker hit a mine in the Strait of Hormuz
  3. Kim Jong Un returns home at dawn after his China state visit
  4. Seoul court cuts ex-president Yoon's jail term to 23 years
  5. At least 62 killed in riots in Indonesia's Papua region
  6. India's central bank surprises with a 50bp rate rise to 6%

Runs with no network, no files outside this repository, and only Pillow
plus the standard library. Writes entry.png (1024x1024) to the directory
named by MAKEFUN_OUTPUT_DIR, defaulting to /output, creating it first.
Running it twice writes identical bytes.
"""

import os
import sys

# The grader runs `python3 -P -s /bot/main.py`: -P keeps the script's own
# directory off sys.path, so `import draw` fails unless we add it back.
# __file__ is absolute here, so this works from any working directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw

import draw as D

W, H = 1024, 1024
MARGIN = 34

LEAD_HEADLINE = "KYIV FALLS SILENT"
LEAD_DECK = ("A day of mourning for the 13 killed in two days of Russian "
             "daytime strikes \u2014 flags at half-mast across the capital.")
LEAD_BODY = ("Mayor Vitali Klitschko declared Friday a day of mourning "
             "after Russian drones and missiles struck Kyiv on 2 and 3 "
             "December, hitting a shopping centre and the National Opera. "
             "Thirteen people were killed and dozens wounded.")

STORIES = [
    dict(kicker="Strait of Hormuz",
         headline="Iran claims another tanker hit a mine",
         body=("A tanker caught fire after hitting a mine, the Guards said."),
         pic=D.pic_tanker),
    dict(kicker="Pyongyang \u00b7 Beijing",
         headline="Kim home at dawn after China state visit",
         body=("Kim returned home at dawn after his first state visit to "
               "China in 40 years."),
         pic=D.pic_train),
    dict(kicker="Seoul",
         headline="Yoon jail term cut to 23 years on appeal",
         body=("An appeals court cut ex-president Yoon's term over his "
               "2024 drone flights."),
         pic=D.pic_gavel),
    dict(kicker="Indonesia",
         headline="At least 62 killed in Papua riots",
         body=("Police said at least 62 people died in riots across Papua "
               "over the past few days."),
         pic=D.pic_map_flame),
    dict(kicker="Mumbai \u00b7 Markets",
         headline="India shocks with half-point rate rise",
         body=("The Reserve Bank lifted its repo rate by 50 basis points "
               "to 6%."),
         pic=D.pic_chart),
]


def output_dir():
    """Directory for entry.png: MAKEFUN_OUTPUT_DIR, else /output.

    The directory is created; nothing is assumed to exist, including
    /output itself.
    """
    path = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(path, exist_ok=True)
    return path


def build_page():
    img = Image.new("RGB", (W, H), D.PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # ---------------------------------------------------------- masthead
    # Shrink the title until it fits the page width, so it can never clip
    # on a machine whose serif metrics differ from this one.
    title = "THE WORLD TODAY"
    size = 92
    mast_font = D.load_font(size, bold=True, serif=True)
    while D.text_width(d, title, mast_font) > (x1 - x0) and size > 40:
        size -= 2
        mast_font = D.load_font(size, bold=True, serif=True)
    date_font = D.load_font(21, bold=True, serif=False)
    tw = D.text_width(d, title, mast_font)
    tx = (W - tw) / 2
    D.text_w(d, (tx, 26), title, mast_font, fill=D.INK)
    D.hrule(d, x0, x1, 128, fill=D.INK, width=3)
    D.hrule(d, x0, x1, 134, fill=D.INK, width=1)
    left = "FRIDAY, 4 DECEMBER 2026"
    right = "SIX STORIES \u00b7 ONE DAY"
    D.text_w(d, (x0, 142), left, date_font, fill=D.INK)
    rw = D.text_width(d, right, date_font)
    D.text_w(d, (x1 - rw, 142), right, date_font, fill=D.INK)
    D.hrule(d, x0, x1, 172, fill=D.RULE, width=1)
    return img, d, x0, x1


def draw_lead(img, d, x0, x1):
    """Lead story: big headline, deck, scene, body text."""
    y = 186
    kicker_font = D.load_font(20, bold=True, serif=False)
    head_font = D.load_font(64, bold=True, serif=True)
    deck_font = D.load_font(24, bold=False, serif=True)
    body_font = D.load_font(19, bold=False, serif=False)
    D.text_w(d, (x0, y), "UKRAINE \u00b7 LEAD STORY", kicker_font, fill=D.RED)
    y += 30
    D.text_w(d, (x0, y), LEAD_HEADLINE, head_font, fill=D.INK)
    y += 74
    y = D.draw_wrapped(d, x0, y, LEAD_DECK, deck_font, x1 - x0,
                       fill=(40, 40, 40))
    y += 8
    scene_h = 150
    D.draw_lead_scene(d, x0, y, x1 - x0, scene_h)
    y += scene_h + 12
    y = D.draw_wrapped(d, x0, y, LEAD_BODY, body_font, x1 - x0,
                       fill=(50, 50, 50))
    return y + 6


def draw_grid(d, x0, x1, y):
    """Five smaller stories in a two-column grid."""
    gap = 10
    col_w = (x1 - x0 - gap) // 2
    card_h = 118
    pic = 100
    positions = []
    for i in range(5):
        col = i % 2
        row = i // 2
        px = x0 + col * (col_w + gap)
        py = y + row * (card_h + gap)
        positions.append((px, py))
    for story, (px, py) in zip(STORIES, positions):
        D.draw_story_card(d, px, py, col_w, card_h, story["kicker"],
                          story["headline"], story["body"], story["pic"],
                          pic)
    last_row = (len(STORIES) - 1) // 2
    return y + (last_row + 1) * card_h + last_row * gap


def draw_footer(d, x0, x1, y):
    foot_font = D.load_font(15, bold=False, serif=False)
    D.hrule(d, x0, x1, y, fill=D.RULE, width=1)
    line = ("All six stories first reported Friday 4 December 2026 \u00b7 "
            "Sources: Reuters, KCNA, Yonhap, RBI")
    lw = D.text_width(d, line, foot_font)
    D.text_w(d, ((W - lw) / 2, y + 8), line, foot_font, fill=D.GREY)


def main():
    img, d, x0, x1 = build_page()
    y = draw_lead(img, d, x0, x1)
    y = draw_grid(d, x0, x1, y + 4)
    draw_footer(d, x0, x1, y + 10)
    out = output_dir()
    path = os.path.join(out, "entry.png")
    img.save(path, format="PNG")
    print("wrote " + path)


if __name__ == "__main__":
    main()
