"""Run python make_motion.py with Pillow installed to rebuild motion.gif.

Count distinct labels between consecutive occurrences of zero in A268755.
"""

from functools import lru_cache
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, S = 840, 420, 2
NAVY = "#0B192B"
PAPER, MUTED = "#FFF6E5", "#AFBDD0"
MINT, GOLD, CORAL = "#4EE2C2", "#FFC85C", "#FF8071"
LINE, SLATE = "#35506A", "#172E45"


@lru_cache(None)
def font(size, bold):
    names = (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else
             ("segoeui.ttf", "DejaVuSans.ttf"))
    for name in names:
        try:
            return ImageFont.truetype(name, size * S)
        except OSError:
            pass
    return ImageFont.load_default(size=size * S)


def label(d, x, y, value, size=20, color=PAPER, bold=False, anchor="mm"):
    d.text((round(S*x), round(S*y)), str(value), font=font(size, bold),
           fill=color, anchor=anchor)


def line(d, points, color=LINE, width=2):
    d.line([(round(S*x), round(S*y)) for x, y in points],
           fill=color, width=round(S*width), joint="curve")


def dot(d, x, y, r, color, outline=None, width=2):
    d.ellipse(tuple(round(S*v) for v in (x-r, y-r, x+r, y+r)),
              fill=color, outline=outline, width=round(S*width))


def smooth(t):
    t = min(1., max(0., t))
    return t*t*(3 - 2*t)


def sequence(n):
    a, last = [0], {}
    while len(a) < n:
        x = a[-1]
        answer = len(set(a[last[x]:])) if x in last else 0
        last[x] = len(a) - 1
        a.append(answer)
    return a


A = sequence(12)
END = len(A) - 2
START = max(i for i in range(END) if A[i] == A[END])
WINDOW = A[START:END + 1]
KEYS = list(dict.fromkeys(WINDOW))
assert WINDOW == [0, 2, 2, 1, 3, 0]
assert len(KEYS) == A[-1] == 4
FRAMES = 132


def cell(d, x, y, value, fill, ink=NAVY):
    d.rounded_rectangle(((x-25)*S, (y-27)*S, (x+25)*S, (y+27)*S),
                        radius=11*S, fill=fill)
    label(d, x, y-1, value, 29, ink, True)


def render(frame):
    im = Image.new("RGB", (W*S, H*S), NAVY)
    d = ImageDraw.Draw(im)
    label(d, 40, 35, "Between two zeros", 27, PAPER, True, "lm")
    label(d, 800, 35, "A268755", 19, MUTED, True, "rm")
    xpos = [68 + 64*i for i in range(len(A))]
    line(d, [(xpos[START], 133), (xpos[START], 150),
             (xpos[END], 150), (xpos[END], 133)], GOLD)
    for i, value in enumerate(A[:-1]):
        if i < START:
            cell(d, xpos[i], 100, value, SLATE, MUTED)
        else:
            cell(d, xpos[i], 100, value, GOLD if value == 0 else PAPER)

    line(d, [(513, 195), (513, 384)], LINE)
    line(d, [(40, 379), (473, 379)], LINE)
    label(d, 40, 201, "One stack per label", 21, MUTED, True, "lm")
    label(d, 664, 208, "Distinct labels", 21, MUTED, True)
    cell(d, xpos[-1], 100, "?", SLATE, MINT)

    # Move one copy at a time into its column. Repeats only add height.
    arrived = []
    for j, value in enumerate(WINDOW):
        t = (frame - 3 - j*15)/14
        if t < 0:
            break
        u = smooth(t)
        x0 = xpos[START+j]
        x1 = 90 + 110*KEYS.index(value)
        y1 = 354 - 48*WINDOW[:j].count(value)
        x = x0 + smooth(t*2)*(402-x0) + smooth(t*2-1)*(x1-402)
        y = 100 + (y1-100)*u + 15*sin(pi*u)
        if t < 1:
            line(d, [(x0-20, 66), (x0+20, 66)], MINT, 4)
        else:
            arrived.append(value)
        color = MINT if value not in WINDOW[:j] else GOLD
        dot(d, x, y, 19, color)
        label(d, x, y-1, value, 23, NAVY, True)

    count = len(set(arrived))
    label(d, 664, 280, count, 84, MINT, True)
    label(d, 664, 360, f"{len(arrived)} of 6 terms", 20, PAPER)
    if frame >= 97:
        u = smooth((frame-97)/13)
        x = 736 + (xpos[-1]-736)*u + 26*sin(pi*u)
        y = 280 + (100-280)*u
        cell(d, x, y, count, MINT)
    return im.resize((W, H), Image.Resampling.LANCZOS)

def main():
    # A shared palette keeps type and antialiased edges stable between frames.
    sample = Image.new("RGB", (W, H * 3))
    for j, index in enumerate((0, FRAMES // 2, FRAMES - 1)):
        sample.paste(render(index), (0, H * j))
    palette = sample.quantize(192)
    frames = [render(i).quantize(palette=palette, dither=Image.Dither.NONE)
              for i in range(FRAMES)]
    # Pillow may assign the background to a nearby antialiasing color.
    colors = frames[0].getpalette()
    offset = 3 * frames[0].getpixel((0, 0))
    colors[offset:offset+3] = bytes.fromhex(NAVY[1:])
    for frame in frames:
        frame.putpalette(colors)
    frames[0].save(Path(__file__).with_name("motion.gif"), save_all=True,
                   append_images=frames[1:], loop=0, duration=60,
                   optimize=True, disposal=1)


if __name__ == "__main__":
    main()
