"""Draw the sidebar and rounded cards that sit behind the charts."""

from PIL import Image, ImageDraw

NAVY, CARD, PANEL, ACTIVE = "#2B2566", "#FDEEFB", "#FFFFFF", "#C2379E"
PAGES = ["Weekly list", "Does it work"]

# boxes are (x, y, width, height) on a 1400 x 800 page
TOP_CARDS = [(224, 86, 372, 124), (614, 86, 372, 124), (1004, 86, 372, 124)]
CARDS = {
    "Weekly list": [*TOP_CARDS, (224, 222, 656, 414), (894, 222, 482, 414), (224, 648, 1152, 138)],
    "Does it work": [*TOP_CARDS, (224, 222, 572, 564), (810, 222, 566, 284), (810, 518, 566, 268)],
}


def draw_background(page, panels, path, scale=2):
    image = Image.new("RGB", (1400 * scale, 800 * scale), "#FFFFFF")
    draw = ImageDraw.Draw(image)

    def box(area, colour, radius=0):
        x, y, w, h = (v * scale for v in area)
        draw.rounded_rectangle((x, y, x + w, y + h), radius * scale, fill=colour)

    box((0, 0, 210, 800), NAVY)
    box((0, 212 + PAGES.index(page) * 48, 210, 40), ACTIVE)
    for card in CARDS[page]:
        box(card, CARD, 18)
    for panel in panels:
        box(panel, PANEL, 12)

    # logo: a white circle with three bars
    cx, cy, r = 105 * scale, 84 * scale, 46 * scale
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#FFFFFF")
    for i, colour in enumerate(("#E0318C", "#7C3AED", "#3B82C4")):
        box((82 + i * 17, 64, 12, 40), colour, 6)
    image.save(path)
