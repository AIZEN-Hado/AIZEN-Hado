"""Small SVG toolkit: outlined text, smooth curves, and saving. Standard library only."""
import json
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))


NBSP = "\u00a0"                          # keeps names such as "Spring Boot" on one line
for _font in FONTS.values():
    _font["g"][NBSP] = _font["g"][" "]


def f(x):
    s = f"{x:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def measure(s, size, face="body"):
    font = FONTS[face]
    w = sum(font["g"][c][0] for c in s) + sum(font["k"].get(s[i:i + 2], 0) for i in range(len(s) - 1))
    return w * size / font["upm"]


def wrap(s, size, face, max_w):
    lines, cur = [], ""
    for word in s.split(" "):
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, size, face) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def balanced(s, size, face, max_w):
    """Wrap into the fewest lines, then narrow the measure until the lines are about even."""
    lines = wrap(s, size, face, max_w)
    n, w = len(lines), max_w
    while w > 60:
        trial = wrap(s, size, face, w)
        if len(trial) > n:
            break
        lines, w = trial, w - 6
    return lines


def curve(pts, closed=False):
    """Catmull-Rom spline through pts as an SVG path (no closing Z unless closed)."""
    n = len(pts)
    at = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += (f"C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} "
              f"{f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}")
    return d + ("Z" if closed else "")


class Doc:
    def __init__(self, w, h, alt, radius=28):
        self.w, self.h, self.alt, self.radius, self.mirror = w, h, alt, radius, []
        self.body, self.defs, self.css, self.glyphs, self.n = [], [], {}, {}, 0

    def add(self, *parts):
        self.body.extend(parts)

    def uid(self):
        self.n += 1
        return f"i{self.n}"

    def anim(self, name, keyframes, rule):
        """Register a class `name` with its keyframes. The un-animated drawing must already look finished."""
        self.css[name] = f"@keyframes {name}{{{keyframes}}}.{name}{{{rule.replace('$', name)}}}"

    def gradient(self, stops, vertical=True):
        g = self.uid()
        xy = 'x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
        self.defs.append(f'<linearGradient id="{g}" x1="0" y1="0" {xy}>' + "".join(
            f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a != 1 else "") + "/>"
            for o, c, a in stops) + "</linearGradient>")
        return f"url(#{g})"

    def text(self, s, x, y, size, face, fill, anchor="start", extra=""):
        font = FONTS[face]
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * measure(s, size, face)
        k, pen, uses = size / font["upm"], 0, []
        for i, ch in enumerate(s):
            adv, d = font["g"][ch]
            if d:
                gid = self.glyphs.setdefault((face, ch), (f"g{len(self.glyphs)}", d))[0]
                uses.append(f'<use href="#{gid}" x="{round(pen)}"/>')
            pen += adv + font["k"].get(s[i:i + 2], 0)
        return (f'<g fill="{fill}" {extra} transform="translate({f(x)} {f(y)}) scale({k:.5f} {-k:.5f})">'
                + "".join(uses) + "</g>")

    def render(self, still=False):
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.values())
        body, css = "".join(self.body), "".join(self.css.values())
        # .fx marks moving extras (falling leaves) that only make sense in motion, so the still leaves them out.
        css = ".fx{display:none}" if still else css + "@media (prefers-reduced-motion:reduce){*{animation:none!important}.fx{display:none}}"
        if still:
            body = re.sub(r"<animate(?:Motion|Transform)?\b[^>]*/>", "", body)
        # data-still holds the resting place of something that swims along a path
        body = body.replace('data-still="', 'transform="') if still else re.sub(r' data-still="[^"]*"', "", body)
        r = self.radius
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'role="img" aria-label="{esc(self.alt)}" fill="none"><title>{esc(self.alt)}</title><style>{css}</style>'
                f'<defs><clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="{r}"/></clipPath>{glyphs}{"".join(self.defs)}</defs>'
                f'<g clip-path="url(#frame)">{body}</g></svg>\n')

    def save(self, name):
        (ROOT / "assets" / f"{name}.svg").write_text(self.render(), encoding="utf-8")
        if self.css:
            (ROOT / "assets" / f"{name}-still.svg").write_text(self.render(still=True), encoding="utf-8")
        return bool(self.css)


def ellipse_pebble(cx, cy, w, h, seed):
    """A rounded, slightly uneven pebble outline."""
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        c, s = math.cos(a), math.sin(a)
        e = 2 / 2.9
        wob = 1 + .018 * math.sin(a * 3 + seed) + .012 * math.sin(a * 2 + seed * 2.3)
        pts.append((cx + math.copysign(abs(c) ** e, c) * w / 2 * wob, cy + math.copysign(abs(s) ** e, s) * h / 2 * wob))
    return curve(pts, closed=True)
