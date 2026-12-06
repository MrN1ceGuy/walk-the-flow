"""Render a small silent handoff animation from a JSON scene. Requires Pillow 10.1+."""
import argparse
import json
import math
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 680, 286
OPENING_TICKS, HANDOFF_TICKS, OUTCOME_TICKS = 7, 12, 16
INK, MUTED, PAPER = "#172d35", "#596c70", "#faf8f0"
ACCENT, GOLD = "#087568", "#fad079"


@lru_cache(maxsize=32)
def font(size):
    return ImageFont.load_default(size=size)


def label(draw, xy, value, size, space, color=INK, anchor="mm"):
    face = font(size)
    while draw.textlength(value, font=face) > space and size > 14:
        size -= 1
        face = font(size)
    if draw.textlength(value, font=face) > space:
        raise ValueError(f"Shorten the label {value!r} to fit the scene")
    draw.text(xy, value, fill=color, font=face, anchor=anchor)


def stick_figure(draw, x, reach, color):
    # As the token travels, sender and receiver extend their arms toward it.
    y = 139
    draw.ellipse((x-10, y-29, x+10, y-9), outline=color, width=3)
    draw.line((x, y-8, x, y+19), fill=color, width=3)
    draw.line((x-11, y+41, x, y+19, x+12, y+41), fill=color, width=3)
    for side in (-1, 1):
        extension = max(0, side * reach)
        hand = (x + side*(14 + 12*extension), y+12-16*extension)
        draw.line([(x, y-3), (x+side*8, y+2), hand], fill=color, width=3)


def frame(item, actors, phase, route, outcome, tick):
    t = max(0, tick - OPENING_TICKS)
    arrived = t >= (len(route) - 1) * HANDOFF_TICKS
    step = min(t // HANDOFF_TICKS, len(route)-1)
    a, b = route[step], route[min(step+1, len(route)-1)]
    progress = 0 if arrived or tick < OPENING_TICKS else (t % HANDOFF_TICKS) / HANDOFF_TICKS
    ease = progress**2 * (3-2*progress)
    centers = [round((i+.5)*WIDTH/len(actors)) for i in range(len(actors))]
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    label(draw, (22, 24), phase, 22, WIDTH-44, ACCENT, "lm")
    label(draw, (22, 58), item, 26, WIDTH-44, INK, "lm")
    draw.line((22, 85, WIDTH-22, 85), fill="#d1d8cd", width=2)
    reach = math.sin(math.pi*progress)
    direction = 1 if b > a else -1
    for i, actor in enumerate(actors):
        arm = reach*direction if i == a else -reach*direction if i == b else 0
        stick_figure(draw, centers[i], arm, ACCENT if i in (a,b) else MUTED)
        label(draw, (centers[i], 208), actor, 20, WIDTH/len(actors)-12)
    x = centers[a]+(centers[b]-centers[a])*ease
    y = 145 - 27*math.sin(math.pi*progress)
    draw.rounded_rectangle((x-11,y-8,x+11,y+8),radius=3,fill=GOLD,outline=INK,width=2)
    draw.line((x-6,y-2,x+6,y-2),fill=INK,width=1)
    draw.rounded_rectangle((14,233,WIDTH-14,HEIGHT-11),radius=9,fill="#e0ede7")
    status = outcome if arrived else f"{actors[a]} to {actors[b]}"
    label(draw,(WIDTH/2,254),status,22,WIDTH-56)
    return image


def render(spec, output):
    actors, paths = spec["actors"], spec["paths"]
    if not 2 <= len(actors) <= 4 or len(set(actors)) != len(actors):
        raise ValueError("Provide two to four distinct actor labels")
    if not 1 <= len(paths) <= 3:
        raise ValueError("Provide one to three paths")
    frames = []
    for path in paths:
        route = [actors.index(actor) for actor in path["route"]]
        if not 2 <= len(route) <= 6 or any(a == b for a,b in zip(route,route[1:])):
            raise ValueError("Each route needs two to six successive, distinct stops")
        end = OPENING_TICKS + HANDOFF_TICKS * (len(route) - 1)
        frames.extend(frame(spec["item"], actors, path["label"], route, path["outcome"], t)
                      for t in range(end+1))
        frames.extend([frames[-1]] * OUTCOME_TICKS)
    output.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, suffix=".gif", delete=False) as tmp:
        scratch = Path(tmp.name)
    try:
        frames[0].save(scratch, save_all=True, append_images=frames[1:], duration=80, loop=0)
        with Image.open(scratch) as gif:
            if gif.n_frames < 2:
                raise ValueError("Export produced a still image")
            gif.seek(gif.n_frames-1)
            gif.load()
        scratch.replace(output)
    finally:
        scratch.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(json.loads(args.scene.read_text(encoding="utf-8")), args.output)
