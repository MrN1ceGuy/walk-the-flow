"""Draw audio-timed handoffs, decisions, and quantities with Pillow."""

from bisect import bisect_right
from functools import lru_cache
import math

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS = 1280, 720, 24
NAVY, PANEL, BAND = "#102039", "#1a3049", "#0b182a"
INK, MUTED, LINE = "#f5f6f3", "#bccddb", "#486079"
BLUE, TEAL, GOLD, RED = "#a7caff", "#7be3cb", "#ffcd90", "#ffaaaa"
COLORS = {"neutral": BLUE, "positive": TEAL, "warning": GOLD, "adverse": RED}


@lru_cache(maxsize=96)
def font(size, bold=False):
    for family in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
                   ("Arial Bold.ttf" if bold else "Arial.ttf"),
                   ("arialbd.ttf" if bold else "arial.ttf")):
        try:
            return ImageFont.truetype(family, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@lru_cache(maxsize=512)
def layout(words, width, size, minimum, max_lines, bold):
    for point_size in range(size, minimum - 1, -2):
        face = font(point_size, bold)
        lines = [""]
        for word in words.split():
            line = (lines[-1] + " " + word).strip()
            if lines[-1] and face.getlength(line) > width:
                lines.append(word)
            else:
                lines[-1] = line
        if len(lines) <= max_lines and all(face.getlength(line) <= width for line in lines):
            return face, tuple(lines), point_size + 7
    raise ValueError(f"Shorten the on-screen text to fit: {words!r}")


def block(draw, xy, words, width, size, minimum, max_lines=1, color=INK, bold=False, center=False):
    face, lines, height = layout(words, width, size, minimum, max_lines, bold)
    x, y = xy
    for row, line in enumerate(lines):
        draw.text((x, y + (row - (len(lines) - 1) / 2) * height), line, font=face,
                  fill=color, anchor="mm" if center else "lm")


def actors_for(story, scene):
    return scene.get("actors", story["actors"])


def positions(actors):
    if len(actors) == 1:
        return {actors[0]: WIDTH / 2}
    return {actor: 190 + i * 900 / (len(actors) - 1) for i, actor in enumerate(actors)}


def flight(start, finish, progress):
    # The arch keeps a skipped actor visually distinct from a stop on the route.
    return (start + (finish - start) * progress, 347 - math.sin(math.pi * progress) * 84)


def track(draw, start, finish, color, fraction=1):
    points = [flight(start, finish, fraction * n / 48) for n in range(49)]
    draw.line(points, fill=color, width=3)


def panel(draw, x, name, active=None):
    draw.rounded_rectangle((x - 121, 351, x + 121, 435), radius=17,
                           fill=PANEL, outline=active or LINE, width=3 if active else 2)
    block(draw, (x, 393), name, 215, 27, 19, 2, bold=True, center=True)


def packet(draw, x, y, color):
    draw.rounded_rectangle((x-17, y-12, x+17, y+12), radius=5, fill=color, outline=NAVY, width=2)
    draw.line((x-10, y-3, x+8, y-3), fill=NAVY, width=2)
    draw.line((x-10, y+3, x+3, y+3), fill=NAVY, width=2)


def number(value):
    return f"{value:,}".removesuffix(".0")


class Frames:
    def __init__(self, story, timeline):
        self.story = story
        self.cues = timeline["cues"]
        self.starts = [cue["caption_start"] for cue in self.cues]
        self.duration = timeline["duration"]
        self.previous = None
        self.base = None

    def background(self, scene, idx, xs, color):
        image = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
        draw = ImageDraw.Draw(image)
        block(draw, (64, 44), self.story["title"], 900, 22, 16, color=MUTED)
        if scene.get("phase"):
            block(draw, (1102, 44), scene["phase"], 250, 22, 16, color=color, bold=True, center=True)
        block(draw, (64, 108), scene["title"], 1152, 46, 30, bold=True)
        draw.line((64, 158, 1216, 158), fill=LINE, width=2)
        block(draw, (64, 204), self.story["example"], 1152, 30, 23, bold=True)
        for step in scene["steps"][:idx+1]:
            if "from" in step:
                track(draw, xs[step["from"]], xs[step["to"]], LINE)
        for name, x in xs.items():
            panel(draw, x, name)
        draw.rectangle((0, 592, WIDTH, HEIGHT), fill=BAND)
        return image

    def frame(self, t):
        cue = self.cues[max(0, bisect_right(self.starts, t) - 1)]
        scene = self.story["scenes"][cue["scene"]]
        step = scene["steps"][cue["step"]]
        color = COLORS[step.get("tone", "neutral")]
        xs = positions(actors_for(self.story, scene))
        key = cue["scene"], cue["step"]
        if key != self.previous:
            self.base = self.background(scene, cue["step"], xs, color)
            self.previous = key
        im = self.base.copy()
        draw = ImageDraw.Draw(im)
        span = cue["caption_end"] - cue["caption_start"]
        u = min(1, max(0, (t - cue["caption_start"]) / max(.1, span * .75)))
        progress = u * u * (3 - 2 * u)
        if "from" in step:
            source, target = step["from"], step["to"]
            track(draw, xs[source], xs[target], color, progress)
            actor = source if progress < .85 else target
            panel(draw, xs[actor], actor, color)
            x, y = flight(xs[source], xs[target], progress)
            packet(draw, x, y, color)
        else:
            name = step["at"]
            x = xs[name]
            panel(draw, x, name, color)
            radius = 12 + 24 * math.sin(math.pi * progress)
            draw.ellipse((x-radius, 291-radius, x+radius, 291+radius), outline=color, width=3)
            packet(draw, x, 291, color)
        meter = step.get("meter")
        if meter:
            value = meter["from"] + (meter["to"] - meter["from"]) * progress
            block(draw, (64, 495), step["label"], 830, 31, 22, 2, bold=True)
            limits = f"{number(meter['from'])} → {number(meter['to'])} {meter.get('unit', '')}".strip()
            block(draw, (1070, 495), limits,
                  280, 28, 18, color=color, bold=True, center=True)
            draw.rounded_rectangle((64, 547, 1216, 559), radius=6, fill=LINE)
            end = 64 + (1216 - 64) * value / meter["max"]
            if end > 65:
                draw.rounded_rectangle((64, 547, end, 559), radius=6, fill=color)
        else:
            draw.line((65, 510, 96, 510), fill=color, width=5)
            block(draw, (117, 510), step["label"], 1080, 33, 23, 2, color=color, bold=True)
        if cue["caption_start"] <= t < cue["caption_end"]:
            block(draw, (640, 652), cue["text"], 1148, 30, 24, 2, center=True)
        draw.rectangle((0, 716, round(WIDTH * t / self.duration), 719), fill=TEAL)
        return im
