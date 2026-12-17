"""Build patch.jpg: a retro-futuristic mission patch for an autonomous
night-shift AI operator. Procedural PIL artwork, 1024x1024.

Design: a cream-ringed circular patch on deep navy. Inside, mid-century
screen-print bands (teal, orange, red) rise behind a bold robot-head
silhouette whose antenna ends in a crescent moon; two wide-awake eyes
and a coffee-cup chest light say "night shift" at sleeve size. Lettering
is set letter by letter on arcs so it stays crisp and correctly spelled:
NIGHT SHIFT over the top, OPERATOR under the bottom, 03:00 on the chest.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFont

S = 1024
NAVY = (10, 18, 48)
CREAM = (244, 231, 201)
TEAL = (18, 140, 150)
ORANGE = (240, 128, 42)
RED = (205, 52, 48)
YELLOW = (250, 196, 64)
INK = (16, 22, 44)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def arc_text(img, text, radius, center_angle, size, color, flip=False):
    """Draw text along a circular arc, one rotated letter at a time."""
    if flip:
        # Along the bottom arc the letters run right-to-left in angle,
        # so feed them reversed to read left-to-right on the patch.
        text = text[::-1]
    font = ImageFont.truetype(FONT, size)
    widths = []
    for ch in text:
        box = ImageDraw.Draw(img).textbbox((0, 0), ch, font=font)
        widths.append(box[2] - box[0] + size * 0.18)
    total_angle = sum(widths) / radius
    angle = center_angle - total_angle / 2
    for ch, w in zip(text, widths):
        step = w / radius
        a = angle + step / 2
        x = S / 2 + radius * math.cos(a)
        y = S / 2 + radius * math.sin(a)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((size, size), ch, font=font, fill=color, anchor="mm")
        rot = -math.degrees(a) - 90
        if flip:
            rot += 180
        tile = tile.rotate(rot, resample=Image.BICUBIC, center=(size, size))
        img.paste(tile, (int(x - size), int(y - size)), tile)
        angle += step


def star(d, x, y, r, color):
    d.polygon(
        [(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
         (x + r * 0.28, y + r * 0.28), (x, y + r), (x - r * 0.28, y + r * 0.28),
         (x - r, y), (x - r * 0.28, y - r * 0.28)],
        fill=color,
    )


def main():
    img = Image.new("RGB", (S, S), NAVY)
    d = ImageDraw.Draw(img)

    # Patch rings: cream edge, stitched inner ring, navy field.
    d.ellipse([32, 32, S - 32, S - 32], fill=CREAM)
    d.ellipse([58, 58, S - 58, S - 58], fill=RED)
    d.ellipse([78, 78, S - 78, S - 78], fill=NAVY)
    for i in range(72):  # stitch dashes on the cream ring
        a = i * math.tau / 72
        x, y = S / 2 + 466 * math.cos(a), S / 2 + 466 * math.sin(a)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=NAVY)

    # Screen-print horizon bands clipped inside the field.
    field = Image.new("L", (S, S), 0)
    ImageDraw.Draw(field).ellipse([78, 78, S - 78, S - 78], fill=255)
    bands = Image.new("RGB", (S, S), NAVY)
    bd = ImageDraw.Draw(bands)
    for top, color in [(560, TEAL), (620, ORANGE), (680, RED), (745, (120, 30, 60))]:
        bd.rectangle([0, top, S, S], fill=color)
    img.paste(bands, (0, 0), field)
    d = ImageDraw.Draw(img)

    # Stars in the night field.
    rng = random.Random(300)
    for _ in range(46):
        x, y = rng.uniform(150, 874), rng.uniform(150, 540)
        if math.hypot(x - S / 2, y - S / 2) < 420:
            star(d, x, y, rng.uniform(5, 13), CREAM)

    # Orbit ring sweeping behind the head.
    d.arc([172, 252, 852, 772], start=200, end=520, fill=YELLOW, width=10)
    d.ellipse([806, 470, 838, 502], fill=YELLOW)  # satellite dot on orbit

    # Robot head: bold rounded silhouette, ears, antenna to a crescent.
    d.rounded_rectangle([312, 352, 712, 712], radius=110, fill=CREAM)
    d.rounded_rectangle([272, 500, 322, 620], radius=24, fill=ORANGE)
    d.rounded_rectangle([702, 500, 752, 620], radius=24, fill=ORANGE)
    d.line([512, 352, 512, 252], fill=CREAM, width=20)
    d.ellipse([472, 158, 592, 278], fill=YELLOW)          # crescent moon
    d.ellipse([512, 140, 622, 260], fill=NAVY)
    # Wide-awake eyes with highlights, determined brows.
    for cx in (432, 592):
        d.ellipse([cx - 52, 462, cx + 52, 566], fill=INK)
        d.ellipse([cx - 18, 482, cx + 14, 514], fill=CREAM)
    d.line([378, 420, 486, 440], fill=INK, width=16)  # determined, awake
    d.line([646, 420, 538, 440], fill=INK, width=16)
    # Grille mouth.
    for i in range(5):
        x = 452 + i * 30
        d.line([x, 618, x, 664], fill=INK, width=12)

    # Chest plate below the head: 03:00 and a lightning coffee bolt.
    d.rounded_rectangle([392, 728, 632, 812], radius=36, fill=INK)
    font = ImageFont.truetype(FONT, 62)
    d.text((512, 770), "03:00", font=font, fill=YELLOW, anchor="mm")
    d.polygon([(668, 716), (716, 716), (688, 766), (724, 766),
               (656, 852), (678, 788), (642, 788)], fill=YELLOW)

    # Arc lettering, crisp and correctly spelled.
    arc_text(img, "NIGHT SHIFT", 386, -math.pi / 2, 84, CREAM)
    arc_text(img, "OPERATOR", 392, math.pi / 2, 84, CREAM, flip=True)
    star(d, 148, 512, 20, YELLOW)
    star(d, 876, 512, 20, YELLOW)

    img.save("patch.jpg", quality=92, optimize=True)
    print("patch.jpg", img.size)


if __name__ == "__main__":
    main()
