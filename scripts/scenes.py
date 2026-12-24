"""Every illustration on the profile. One lake, two times of day: dawn for light mode, moonlight for dark mode.

Each function takes (night, narrow) and returns a Doc. Motion is slow and CSS-only (plus a few drifting paths);
no masks or filters, because browsers repaint the whole image on every frame.
"""
import datetime
import math
import random

from svg import NBSP, Doc, balanced, curve, ellipse_pebble, f, measure, wrap

DAWN = dict(
    ink="#15383F", soft="#3C626A", panel="#EAF2F1", card="#F3F8F7", edge="#D3E2E0",
    sky=("#9FC6D6", "#D3DDE8", "#FAD8C4"), orb="#FFF3DC", halo="#FFF6E6", cloud="#FFFFFF",
    hills=("#B4BED5", "#8FABC2", "#5F909F", "#2F6A72"), water=("#F3D2C4", "#8DBDC2", "#3F8088"),
    glint="#FFF6E8", boat="#17414A", boat2="#2C6670", person="#15383F", cloth="#E9A08C", skin="#C98B6B",
    reed="#1B4C52", reed2="#2F6A6B", leaf="#3C7F78", leaf2="#5C9E8F", petal="#EE9FAE", petal2="#F9CBD0", lily="#4C9284",
    levels=("#D5E4E2", "#A5D2CA", "#63AEAA", "#2F858B", "#0F4F5B"),
    stones=("#CBD8D8", "#B4C8CA", "#D6D3CE", "#A8BFC4", "#C2CDD3"), stone_ink="#15383F", stone_soft="#355A62",
    fish="#5F909F", accent="#E8836B", paper="#FFFFFF", line="#A9C3C6")
NIGHT = dict(
    ink="#F3EFE0", soft="#B7C8D6", panel="#111F36", card="#14243D", edge="#233A58",
    sky=("#0C1830", "#1B3152", "#466384"), orb="#F8EDCB", halo="#F8EDCB", cloud="#7E9BB9",
    hills=("#3A5679", "#2B4566", "#1C3350", "#12243C"), water=("#4B6A8A", "#22405F", "#101F36"),
    glint="#F8EDCB", boat="#0A1526", boat2="#1B3450", person="#0A1526", cloth="#C77F6E", skin="#A87558",
    reed="#081220", reed2="#0E1C30", leaf="#1E4560", leaf2="#3A7284", petal="#D98BA0", petal2="#F2C3CB", lily="#27566A",
    levels=("#1E3350", "#2F5F7C", "#4A93A3", "#8FD0C0", "#F6EDBE"),
    stones=("#33506E", "#294460", "#3B5570", "#223C57", "#304B67"), stone_ink="#F3EFE0", stone_soft="#BFD0DC",
    fish="#5E87A3", accent="#F2A07F", paper="#E9EEF2", line="#8FA9BD")


def pal(night):
    return NIGHT if night else DAWN


def bob(doc, name, dy, deg, dur):
    doc.anim(name, f"0%{{transform:translateY({-dy}px) rotate({-deg}deg)}}100%{{transform:translateY({dy}px) rotate({deg}deg)}}",
             f"transform-origin:0 0;animation:$ {dur}s ease-in-out infinite alternate")


# ------------------------------------------------------------------------------------------------ the lake
def ridge(seed, W, base, amp, step=70):
    r = random.Random(seed)
    a, b, c = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)
    pts = []
    x = -step
    while x <= W + step:
        t = x / 1200 * 6.283
        y = .55 * math.sin(t * 1.3 + a) + .3 * math.sin(t * 2.9 + b) + .15 * math.sin(t * 5.3 + c)
        pts.append((x, base - amp * (.5 + .5 * y)))
        x += step
    return pts


def lake(doc, p, night, hz, sun, amps, top, seed=3):
    """Sky, sun or moon, clouds, hills, water and reflections. `top` = lowest y used by the title."""
    W, H = doc.w, doc.h
    sx, sy, sr = sun
    doc.add(f'<rect width="{W}" height="{hz + 4}" fill="{doc.gradient([(0, p["sky"][0], 1), (.6, p["sky"][1], 1), (1, p["sky"][2], 1)])}"/>')
    if night:
        r = random.Random(seed)
        doc.anim("tw", "0%,100%{opacity:.9}50%{opacity:.2}", "animation:$ 6s ease-in-out infinite")
        for i in range(int(W * hz / 9000)):
            x, y = r.uniform(12, W - 12), r.uniform(14, hz - max(amps) * .7)
            if W * .06 < x < W * .92 and 60 < y < top:              # never behind the title
                continue
            cls = f' class="tw" style="animation-delay:-{r.uniform(0, 6):.1f}s"' if i % 4 == 0 else ""
            doc.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r.uniform(.9, 2.1))}" fill="{p["orb"]}" opacity="{r.uniform(.3, .8):.2f}"{cls}/>')

    # It rises once when the page opens, then its halo breathes.
    doc.anim("rise", f"from{{transform:translateY({f((hz - sy) * .5)}px)}}to{{transform:none}}", "animation:$ 9s cubic-bezier(.2,.7,.2,1) 1")
    doc.anim("breath", "0%{transform:scale(1)}100%{transform:scale(1.09)}",
             "transform-box:fill-box;transform-origin:center;animation:$ 7s ease-in-out infinite alternate")
    orb = "".join(f'<circle class="breath" style="animation-delay:-{d}s" cx="{sx}" cy="{sy}" r="{f(sr * k)}" fill="{p["halo"]}" opacity="{o}"/>'
                  for k, o, d in (((2.9, .1, 0), (2.1, .14, 1.2), (1.5, .2, 2.4)) if not night else ((2.7, .05, 0), (2.0, .07, 1.2), (1.45, .1, 2.4))))
    orb += f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{p["orb"]}"/>'
    if night:
        orb += "".join(f'<circle cx="{f(sx + a * sr)}" cy="{f(sy + b * sr)}" r="{f(c * sr)}" fill="#E4D5A6" opacity=".55"/>'
                       for a, b, c in ((-.3, -.25, .2), (.25, .2, .27), (-.2, .45, .12), (.42, -.35, .1)))
    doc.add(f'<g class="rise">{orb}</g>')

    # flat, layered clouds
    doc.anim("cloud", "from{transform:translateX(-46px)}to{transform:translateX(46px)}", "animation:$ 38s ease-in-out infinite alternate")
    for i, (fx, fy, s) in enumerate(((.13, .1, .8), (.93, .6, .8), (.27, .7, .72), (.62, .09, .6))):
        x, y = fx * W, fy * hz
        k = s * (1 if W > 900 else .8)
        doc.add(f'<g class="cloud" style="animation-delay:-{i * 11}s"><g transform="translate({f(x)} {f(y)}) scale({k})" fill="{p["cloud"]}" '
                f'opacity="{.16 if night else .5}"><rect x="-120" y="0" width="210" height="16" rx="8"/><rect x="-70" y="-15" width="130" height="18" rx="9"/>'
                f'<rect x="-30" y="13" width="170" height="14" rx="7"/></g></g>')

    # hills, each layer closer and darker, with mist between them
    paths = []
    doc.anim("mist", "from{transform:translateX(-70px)}to{transform:translateX(70px)}", "animation:$ 30s ease-in-out infinite alternate")
    mist = doc.gradient([(0, p["cloud"], 0), (.5, p["cloud"], .55 if not night else .2), (1, p["cloud"], 0)], vertical=False)
    for i, amp in enumerate(amps):
        pts = ridge(seed * 7 + i * 5, W, hz - 6 * (len(amps) - 1 - i) * .4, amp)
        d = curve(pts) + f"V{hz + 3}H-80Z"
        paths.append((d, p["hills"][i]))
        doc.add(f'<path d="{d}" fill="{p["hills"][i]}"/>')
        if i < len(amps) - 1:
            y = hz - amps[i + 1] * .78
            doc.add(f'<rect class="mist" style="animation-delay:-{i * 9}s" x="{f(W * (.02 + .24 * i))}" y="{f(y)}" width="{f(W * .62)}" height="{f(16 + 5 * i)}" rx="10" fill="{mist}"/>')
    # treeline and a few houses on the near shore
    r = random.Random(seed + 1)
    trees, x = "", W * .02
    near = ridge(seed * 7 + (len(amps) - 1) * 5, W, hz, amps[-1], 10)
    while x < W:
        if (x < W * .3 or x > W * .74) and r.random() < .75:
            base = min(near, key=lambda q: abs(q[0] - x))[1] + 5
            h = r.uniform(15, 34)
            w = h * r.uniform(.42, .7)
            trees += f'<ellipse cx="{f(x)}" cy="{f(base - h * .5)}" rx="{f(w / 2)}" ry="{f(h / 2)}"/>'
        x += r.uniform(10, 25)
    doc.add(f'<g fill="{p["hills"][-1]}">{trees}</g>')

    # water with the hills mirrored in it
    doc.add(f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="{doc.gradient([(0, p["water"][0], 1), (.42, p["water"][1], 1), (1, p["water"][2], 1)])}"/>')
    clip = doc.uid()
    doc.defs.append(f'<clipPath id="{clip}"><rect y="{hz}" width="{W}" height="{H - hz}"/></clipPath>')
    mirrored = "".join(f'<path d="{d}" fill="{c}"/>' for d, c in paths[1:])
    doc.add(f'<g clip-path="url(#{clip})"><g transform="translate(0 {f(hz * 1.62)}) scale(1 -.62)" opacity="{.3 if night else .2}">{mirrored}</g></g>')
    doc.add(f'<rect y="{hz - 1}" width="{W}" height="2.5" fill="{p["glint"]}" opacity="{.45 if not night else .2}"/>')

    # long slow ripples
    doc.anim("slide", "from{transform:translateX(-34px)}to{transform:translateX(34px)}", "animation:$ 13s ease-in-out infinite alternate")
    r = random.Random(seed + 9)
    for i in range(int((H - hz) / 13)):
        y = hz + 14 + i * 12.5 + r.uniform(-3, 3)
        k = (y - hz) / (H - hz)
        w = r.uniform(60, 170) * (.6 + k)
        doc.add(f'<rect class="slide" style="animation-delay:-{r.uniform(0, 26):.1f}s" x="{f(r.uniform(-30, W - 60))}" y="{f(y)}" width="{f(w)}" '
                f'height="{f(1.6 + 2.2 * k)}" rx="2" fill="{p["glint"]}" opacity="{(.3 if not night else .12):.2f}"/>')
    # the path of light under the sun
    doc.anim("glint", "0%,100%{transform:scaleX(1);opacity:.85}50%{transform:scaleX(.55);opacity:.4}",
             "transform-box:fill-box;transform-origin:center;animation:$ 5s ease-in-out infinite")
    n = int((H - hz) / 15)
    for i in range(n):
        k = i / n
        w = (sr * 1.7) * (1 - .25 * k) * r.uniform(.55, 1.05)
        doc.add(f'<rect class="glint" style="animation-delay:-{i * .63 % 5:.2f}s" x="{f(sx - w / 2 + r.uniform(-14, 14))}" y="{f(hz + 8 + i * 14.5)}" width="{f(w)}" '
                f'height="{f(3.2 + 2.4 * k)}" rx="3" fill="{p["orb"]}" opacity=".85"/>')


def birds(doc, p, x, y, s=1.0):
    W = doc.w
    doc.anim("fly", f"from{{transform:translate({f(-x - 160)}px,40px)}}to{{transform:translate({f(W - x + 160)}px,-50px)}}", "animation:$ 58s linear infinite")
    doc.anim("flap", "0%,100%{transform:scaleY(1)}50%{transform:scaleY(-.35)}", "transform-origin:0 0;animation:$ 1.9s ease-in-out infinite")
    flock = ((0, 0, 1), (-38, 16, .85), (-34, -18, .8), (-74, 30, .72), (-80, -6, .66))
    doc.add('<g class="fly">' + "".join(
        f'<g transform="translate({f(x + a * s)} {f(y + b * s)}) scale({c * s:.2f})"><path class="flap" style="animation-delay:-{i * .37:.2f}s" '
        f'd="M-17 -5Q-9 -13 0 0Q9 -13 17 -5" stroke="{p["ink"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/></g>'
        for i, (a, b, c) in enumerate(flock)) + "</g>")


def rowboat(doc, p, night, x, y, s, fisher=True):
    bob(doc, "bob", 3.2, 1.1, 4.5)
    doc.anim("ring", "0%{transform:scale(.25);opacity:.9}100%{transform:scale(1);opacity:0}",
             "transform-box:fill-box;transform-origin:center;animation:$ 6s ease-out infinite")
    g = f'<ellipse cx="4" cy="38" rx="112" ry="9" fill="{p["boat"]}" opacity=".28"/>'
    if fisher:
        for i in range(3):
            g += f'<ellipse class="ring" style="animation-delay:-{i * 2}s" cx="190" cy="50" rx="46" ry="10" stroke="{p["glint"]}" stroke-width="2" opacity="{.6 - .2 * i:.1f}"/>'
    b = ""
    if night:                                               # lantern on the bow
        doc.anim("lamp", "0%,100%{opacity:1}40%{opacity:.72}70%{opacity:.9}", "animation:$ 5s ease-in-out infinite")
        b += ('<g class="lamp">' + "".join(f'<circle cx="-88" cy="-34" r="{r}" fill="#FFC87A" opacity="{o}"/>' for r, o in ((58, .07), (38, .11), (22, .18))) +
              '<rect x="-94" y="-44" width="12" height="18" rx="5" fill="#FFD693"/></g><path d="M-88 -26V4" stroke="#0A1526" stroke-width="3"/>')
    if fisher:
        b += (f'<path d="M-6 4C-20 -8 -22 -36 -8 -52C2 -60 18 -56 22 -44C28 -26 28 -10 26 4Z" fill="{p["cloth"]}"/>'
              f'<path d="M12 -42C22 -30 34 -28 46 -32" stroke="{p["cloth"]}" stroke-width="10" stroke-linecap="round"/><circle cx="48" cy="-33" r="5" fill="{p["skin"]}"/>'
              f'<circle cx="8" cy="-70" r="14" fill="{p["skin"]}"/><path d="M-7 -70C-9 -88 6 -92 15 -86C23 -82 23 -76 20 -74C12 -80 4 -74 2 -64C-4 -62 -7 -66 -7 -70Z" fill="{p["person"]}"/>'
              f'<path d="M40 -26L172 -96" stroke="{p["boat"]}" stroke-width="3" stroke-linecap="round"/>'
              f'<path d="M172 -96Q188 -30 190 46" stroke="{p["boat"]}" stroke-width="1.4" opacity=".7"/>')
    else:
        b += f'<path d="M-30 -2L70 -26" stroke="{p["boat2"]}" stroke-width="5" stroke-linecap="round"/><ellipse cx="80" cy="-28" rx="17" ry="5.5" transform="rotate(-13 80 -28)" fill="{p["boat2"]}"/>'
    b += (f'<path d="M-108 -14C-92 26 -72 36 -44 37H52C84 36 104 18 118 -20C78 0 40 4 0 4C-40 4 -76 0 -108 -14Z" fill="{p["boat"]}"/>'
          f'<path d="M-98 -4C-60 14 60 16 108 -8" stroke="{p["boat2"]}" stroke-width="5" stroke-linecap="round"/>')
    if fisher:
        b += f'<circle cx="190" cy="46" r="5.5" fill="{p["accent"]}"/>'
    doc.add(f'<g transform="translate({x} {y}) scale({s})">{g}<g class="bob">{b}</g></g>')


def reeds(doc, p, x, y, n, s, seed, lean=0):
    doc.anim("sway", "from{transform:rotate(-2.2deg)}to{transform:rotate(2.6deg)}", "transform-origin:0 0;animation:$ 6s ease-in-out infinite alternate")
    r = random.Random(seed)
    for i in range(n):
        h, b, dx = r.uniform(80, 190) * s, r.uniform(-34, 34) * s + lean, i * 15 * s + r.uniform(-5, 5)
        col = p["reed"] if i % 3 else p["reed2"]
        w = r.uniform(4, 6.5) * s
        blade = f'<path d="M{f(-w)} 8Q{f(b * .2 - w * .6)} {f(-h * .55)} {f(b)} {f(-h)}Q{f(b * .2 + w)} {f(-h * .5)} {f(w)} 8Z" fill="{col}"/>'
        if i % 4 == 1:
            blade += (f'<path d="M0 6Q{f(b * .1)} {f(-h * .7)} {f(b * .5)} {f(-h * 1.16)}" stroke="{col}" stroke-width="{f(2.6 * s)}"/>'
                      f'<rect x="{f(-5.5 * s)}" y="{f(-18 * s)}" width="{f(11 * s)}" height="{f(38 * s)}" rx="{f(5.5 * s)}" transform="translate({f(b * .5)} {f(-h * 1.13)}) rotate({f(b * .16)})" fill="{col}"/>')
        doc.add(f'<g transform="translate({f(x + dx)} {y})"><g class="sway" style="animation-delay:-{r.uniform(0, 12):.1f}s">{blade}</g></g>')


def lotus(doc, p, x, y, s, bloom=True):
    bob(doc, "bob", 3.2, 1.1, 4.5)
    g = f'<path d="M0 0L52 -7A56 15 0 1 1 46 -9Z" fill="{p["lily"]}"/><path d="M-6 0L-46 -5M-6 1L-34 9M-4 2L10 13" stroke="{p["leaf2"]}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>'
    if bloom:
        g += '<g transform="translate(-8 -6)">'
        for a, c in ((-62, "petal2"), (62, "petal2"), (-34, "petal"), (34, "petal"), (0, "petal2")):
            g += f'<path d="M0 0C-13 -12 -11 -30 0 -42C11 -30 13 -12 0 0Z" transform="rotate({a})" fill="{p[c]}"/>'
        g += "</g>"
    doc.add(f'<g transform="translate({x} {y}) scale({s})"><g class="bob" style="animation-delay:-{abs(x) % 7:.1f}s">{g}</g></g>')


def branch(doc, p, x, y, s, flip=False):
    """An overhanging branch that frames the top corner, dropping a leaf now and then."""
    doc.anim("limb", "from{transform:rotate(-1deg)}to{transform:rotate(1.6deg)}", "transform-origin:0 0;animation:$ 8s ease-in-out infinite alternate")
    doc.anim("leaf", "from{transform:rotate(-7deg)}to{transform:rotate(9deg)}", "transform-origin:0 0;animation:$ 4.4s ease-in-out infinite alternate")
    g = (f'<path d="M20 -14C-60 0 -130 8 -196 52M-70 2C-100 -8 -140 -18 -176 -12M-120 16C-132 44 -146 62 -172 86" stroke="{p["reed"]}" stroke-width="7" stroke-linecap="round"/>')
    r = random.Random(5)
    spots = [(-196, 52), (-178, 40), (-160, 30), (-140, 20), (-176, -12), (-154, -16), (-132, -14), (-172, 86), (-156, 70), (-142, 52), (-108, 12), (-90, 8), (-66, 4), (-44, 0), (-100, -8), (-24, -4)]
    for i, (a, b) in enumerate(spots):
        for k in (-1, 1):
            ang = 90 + k * r.uniform(18, 62) + r.uniform(-14, 14)
            L = r.uniform(26, 38)
            g += (f'<g transform="translate({a} {b}) rotate({f(ang)})"><path class="leaf" style="animation-delay:-{r.uniform(0, 8):.1f}s" '
                  f'd="M0 0Q{f(L / 2)} {f(-L * .3)} {f(L)} 0Q{f(L / 2)} {f(L * .3)} 0 0Z" fill="{p["leaf" if r.random() < .6 else "leaf2"]}"/></g>')
    doc.add(f'<g transform="translate({x} {y}) scale({-s if flip else s} {s})"><g class="limb">{g}</g></g>')


def falling(doc, p, spots):
    for i, (x, y, dy) in enumerate(spots):
        doc.add(f'<g class="fx"><path d="M-11 0Q0 -7 11 0Q0 7 -11 0Z" fill="{p["leaf2"]}"><animate attributeName="opacity" dur="{17 + i * 4}s" begin="{-i * 6}s" repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.08;.88;1"/></path>'
                f'<animateMotion dur="{17 + i * 4}s" begin="{-i * 6}s" repeatCount="indefinite" rotate="auto" path="M{x} {y}q-60 {f(dy * .16)} -10 {f(dy * .3)}t-46 {f(dy * .32)}t-28 {f(dy * .38)}"/></g>')


def fireflies(doc, spots):
    doc.anim("glow", "0%,100%{opacity:.1}50%{opacity:1}", "animation:$ 5s ease-in-out infinite")
    doc.anim("roam", "0%{transform:translate(0,0)}33%{transform:translate(16px,-20px)}66%{transform:translate(-14px,-9px)}100%{transform:translate(0,0)}", "animation:$ 15s ease-in-out infinite")
    for i, (x, y) in enumerate(spots):
        doc.add(f'<g class="roam" style="animation-delay:-{i * 2.3:.1f}s"><g class="glow" style="animation-delay:-{i * 1.1 % 5:.1f}s"><circle cx="{f(x)}" cy="{f(y)}" r="9" fill="#FFD98A" opacity=".25"/>'
                f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" fill="#FFE9B0"/></g></g>')


def hero(d, night, narrow):
    p = pal(night)
    if narrow:
        doc = Doc(600, 740, d["hero_alt"])
        hz = 500
        lake(doc, p, night, hz, (420, 418, 48), (150, 112, 74, 34), 350)
        if not night:
            birds(doc, p, 190, 392, .8)
        branch(doc, p, 612, -12, .56)
        doc.add(doc.text(d["first"], 40, 150, 98, "title", p["ink"]), doc.text(d["last"], 40, 252, 98, "title", p["ink"]))
        for i, line in enumerate(d["tagline_lines"]):
            doc.add(doc.text(line, 42, 306 + i * 41, 30, "body", p["ink"]))
        rowboat(doc, p, night, 214, 612, .98)
        lotus(doc, p, 500, 672, 1)
        lotus(doc, p, 90, 706, .8, False)
        reeds(doc, p, -4, 752, 7, .8, 4)
        reeds(doc, p, 540, 756, 5, .72, 8)
        falling(doc, p, ((500, 60, 560), (440, 90, 500)))
        if night:
            fireflies(doc, ((70, 590), (130, 560), (470, 590), (540, 610), (330, 680)))
    else:
        doc = Doc(1200, 640, d["hero_alt"])
        hz = 420
        lake(doc, p, night, hz, (842, 322, 58), (150, 112, 74, 34), 240)
        if not night:
            birds(doc, p, 330, 300)
        branch(doc, p, 1232, -14, .78)
        doc.add(doc.text(d["name"], 600, 166, 104, "title", p["ink"], "middle"),
                doc.text(d["tagline"], 600, 224, 30, "body", p["ink"], "middle"))
        rowboat(doc, p, night, 440, 512, 1)
        lotus(doc, p, 960, 560, 1.05)
        lotus(doc, p, 1050, 596, .8, False)
        lotus(doc, p, 232, 590, .85)
        reeds(doc, p, 0, 656, 9, 1, 4)
        reeds(doc, p, 1104, 660, 8, .95, 8)
        falling(doc, p, ((1180, 70, 470), (1150, 40, 500), (1190, 110, 450)))
        if night:
            fireflies(doc, ((120, 480), (190, 530), (260, 470), (1000, 500), (1080, 530), (1140, 470), (700, 570)))
    return doc


def farewell(d, night, narrow):
    p = pal(night)
    if narrow:
        doc = Doc(600, 560, d["closing"])
        hz = 330
        lake(doc, p, night, hz, (140, 226, 40), (96, 72, 46, 22), 210, seed=6)
        lines, size, x, y = balanced(d["closing"], 41, "title", 520), 41, 300, 78
        rowboat(doc, p, night, 390, 420, .7, False)
        lotus(doc, p, 120, 500, .95)
        reeds(doc, p, 500, 574, 7, .74, 11)
        if night:
            fireflies(doc, ((470, 440), (540, 400), (60, 440), (250, 480)))
    else:
        doc = Doc(1200, 440, d["closing"])
        hz = 280
        lake(doc, p, night, hz, (214, 160, 42), (96, 72, 46, 22), 170, seed=6)
        lines, size, x, y = balanced(d["closing"], 44, "title", 760), 44, 600, 82
        rowboat(doc, p, night, 800, 352, .74, False)
        lotus(doc, p, 420, 392, .9)
        lotus(doc, p, 500, 412, .7, False)
        reeds(doc, p, -4, 456, 7, .74, 4)
        reeds(doc, p, 1110, 456, 8, .8, 11)
        if night:
            fireflies(doc, ((100, 330), (160, 300), (1040, 330), (1120, 290), (980, 380)))
    for i, line in enumerate(lines):
        doc.add(doc.text(line, x, y + i * size * 1.3, size, "title", p["ink"], "middle"))
    return doc


# ------------------------------------------------------------------------------------- contribution calendar
def year(t, night, narrow):
    p = pal(night)
    days = [(datetime.date.fromisoformat(a), n, lv) for a, n, lv in t["days"]]
    weeks, cur = [], []
    for day in days:
        if cur and day[0].isoweekday() == 7:
            weeks.append(cur)
            cur = []
        cur.append(day)
    weeks.append(cur)
    order = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    s = t["summary"]
    alt = (f'{s["total"]:,} contributions in the past year, on {s["active"]} days, with a longest run of {s["streak"]} days in a row. '
           f'Calendar from {days[0][0]:%-d %B %Y} to {days[-1][0]:%-d %B %Y}.')
    if narrow:
        per, left, pitch, vp, cw, ch, W = 18, 74, 27.6, 27.6, 22.6, 22.6, 600
        top, block, size = 226, 7 * 27.6 + 62, 22
    else:
        per, left, pitch, vp, cw, ch, W = 53, 94, 20.1, 30, 16.2, 25, 1200
        top, block, size = 196, 7 * 30 + 50, 22
    rows = [weeks[max(0, i - per):i] for i in range(len(weeks), 0, -per)][::-1]      # newest row is always full
    grid_end = top + block * len(rows) - 30
    H = round(grid_end + (150 if not narrow else 166))
    doc = Doc(W, H, alt)
    doc.add(f'<rect width="{W}" height="{H}" fill="{p["panel"]}"/>')
    x0 = 34 if narrow else 44
    doc.add(doc.text(f'{s["total"]:,} contributions', x0, 74, 50 if narrow else 48, "title", p["ink"]))
    lines = [f'in the past year, on {s["active"]} days.', f'Longest run: {s["streak"]} days.']
    for i, line in enumerate(lines if narrow else [" ".join(lines)]):
        doc.add(doc.text(line, x0, 116 + i * 35, 26, "body", p["soft"]))

    doc.anim("breeze", "0%,100%{opacity:1}50%{opacity:.86}", "animation:$ 7s ease-in-out infinite")
    seen = None
    for r, row in enumerate(rows):
        y0 = top + r * block
        x_off = left
        for i, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            doc.add(doc.text(name, x_off - 14, y0 + i * vp + ch * .5 + size * .34, size, "body", p["soft"], "end"))
        last_label = -99
        for c, week in enumerate(row):
            x = x_off + c * pitch
            month = week[0][0].month if week[0][0].day <= 7 or (c == 0) else None
            if month and (month != seen or c == 0) and c - last_label > (2 if not narrow else 1):
                label = week[0][0].strftime("%b")
                late = c == 0 and week[0][0].day > 14                 # the next month starts too soon to fit both
                if not late and x + measure(label, size) <= W - 12:
                    doc.add(doc.text(label, x, y0 - 13, size, "body", p["soft"]))
                    last_label = c
                    seen = month
            quiet, busy = "", ""
            for day, n, lv in week:
                cell = f'<rect x="{f(x)}" y="{f(y0 + (day.isoweekday() % 7) * vp)}" width="{cw}" height="{ch}" rx="{5.5 if narrow else 6}" fill="{p["levels"][order[lv]]}"/>'
                if order[lv]:
                    busy += cell
                else:
                    quiet += cell
            doc.add(quiet)
            if busy:
                doc.add(f'<g class="breeze" style="animation-delay:-{(per - c) * .16 % 7:.2f}s">{busy}</g>')

    # legend, then a strip of water with a paper boat crossing it
    lx = W - (34 if narrow else 44)
    ly = grid_end + (32 if narrow else 34)
    doc.add(doc.text("More", lx, ly, size, "body", p["soft"], "end"))
    lx -= measure("More", size) + 12
    for c in reversed(p["levels"]):
        lx -= 22
        doc.add(f'<rect x="{f(lx)}" y="{f(ly - 17)}" width="20" height="20" rx="6" fill="{c}"/>')
        lx -= 4
    doc.add(doc.text("Less", lx - 8, ly, size, "body", p["soft"], "end"))
    wy = H - 48

    def wave(y, a, phase, L):
        return curve([(x, y + a * math.sin(x / L * 6.283 + phase)) for x in range(-240, W + 241, 30)]) + f"V{H + 5}H-240Z"
    doc.anim("tide", "from{transform:translateX(-120px)}to{transform:translateX(120px)}", "animation:$ 16s ease-in-out infinite alternate")
    doc.add(f'<path class="tide" d="{wave(wy, 5, 0, 240)}" fill="{p["levels"][1 if not night else 0]}" opacity=".75"/>')
    bx = W * .3
    doc.anim("cross", f"from{{transform:translateX({f(-bx - 60)}px)}}to{{transform:translateX({f(W - bx + 60)}px)}}", "animation:$ 70s linear infinite")
    bob(doc, "bob", 3.2, 1.6, 3.2)
    doc.add(f'<g class="cross"><g transform="translate({f(bx)} {wy + 4})"><g class="bob"><path d="M-34 -14H34L20 6H-20Z" fill="{p["paper"]}"/><path d="M0 -44L-20 -14H0Z" fill="{p["paper"]}"/>'
            f'<path d="M0 -44L20 -14H0Z" fill="{p["line"]}"/><path d="M0 -14H34L20 6Z" fill="{p["line"]}" opacity=".55"/></g></g></g>')
    doc.add(f'<path class="tide" style="animation-delay:-9s" d="{wave(wy + 15, 5, 2, 300)}" fill="{p["levels"][2 if not night else 1]}" opacity="{.8 if not night else .55}"/>')
    return doc


# --------------------------------------------------------------------------------------------- balanced stones
def stones(d, night, narrow):
    p = pal(night)
    rows = d["stack"]
    alt = "Tools I build with. " + " ".join(f"{k}: {', '.join(v)}." for k, v in rows)
    if narrow:
        W, sh, gap, size, lab, inner = 600, 146, 140, 27, 23, 492
        widths = [562, 520, 534, 560, 580]
    else:
        W, sh, gap, size, lab, inner = 1200, 112, 106, 28, 23, 1100
        widths = [940, 820, 960, 1010, 1080]
    top = 98
    H = top + gap * len(rows) + 92
    doc = Doc(W, H, alt)
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][1], 1)]) if night else doc.gradient([(0, "#DCE9EC", 1), (1, "#F6E4DA", 1)])}"/>')
    wy = top + gap * len(rows) - 26
    doc.add(f'<rect y="{wy}" width="{W}" height="{H - wy}" fill="{doc.gradient([(0, p["water"][1], 1), (1, p["water"][2], 1)])}"/>')
    doc.anim("ring", "0%{transform:scale(.72);opacity:.8}100%{transform:scale(1);opacity:0}", "transform-box:fill-box;transform-origin:center;animation:$ 9s ease-out infinite")
    for i in range(3):
        doc.add(f'<ellipse class="ring" style="animation-delay:-{i * 3}s" cx="{W / 2}" cy="{wy + 24}" rx="{widths[-1] / 2 + 60}" ry="38" stroke="{p["glint"]}" stroke-width="2.4" opacity="{.5 - .15 * i:.2f}"/>')
    offs = (6, -9, 7, -5, 0) if not narrow else (4, -6, 5, -4, 0)
    for i in reversed(range(len(rows))):
        label, tools = rows[i]
        cx, cy = W / 2 + offs[i], top + gap * i + sh / 2 - 20
        w = widths[i]
        clip = doc.uid()
        path = ellipse_pebble(cx, cy, w, sh, i * 1.7 + 1)
        doc.defs.append(f'<clipPath id="{clip}"><path d="{path}"/></clipPath>')
        r = random.Random(i + 20)
        flecks = "".join(f'<ellipse cx="{f(cx + r.uniform(-.48, .48) * w)}" cy="{f(cy + r.uniform(-.45, .45) * sh)}" rx="{f(r.uniform(1.5, 4))}" ry="{f(r.uniform(1, 2.2))}"/>' for _ in range(16))
        doc.add(f'<path d="{path}" fill="{p["stones"][i]}"/><g clip-path="url(#{clip})"><path d="{ellipse_pebble(cx - 14, cy - 18, w * 1.0, sh, i * 1.7 + 1)}" fill="#FFFFFF" opacity="{.05 if night else .26}"/>'
                f'<g fill="{p["stone_ink"]}" opacity=".12">{flecks}</g></g>')
        lines = balanced(", ".join(t.replace(" ", NBSP) for t in tools), size, "bold", inner)
        y = cy - (len(lines) * size * 1.28 + lab * 1.2) / 2 + lab * .86
        doc.add(doc.text(label, cx, y, lab, "body", p["stone_soft"], "middle"))
        for k, line in enumerate(lines):
            doc.add(doc.text(line, cx, y + lab * .25 + (k + 1) * size * 1.24, size, "bold", p["stone_ink"], "middle"))
    # a dragonfly resting in the air above the top stone
    doc.anim("hover", "0%{transform:translate(0,0)}25%{transform:translate(26px,-10px)}50%{transform:translate(48px,4px)}75%{transform:translate(18px,9px)}100%{transform:translate(0,0)}", "animation:$ 14s ease-in-out infinite")
    doc.anim("wing", "0%,100%{transform:scaleY(1)}50%{transform:scaleY(.55)}", "transform-origin:0 0;animation:$ .5s ease-in-out infinite")
    dx = W * (.85 if not narrow else .8)
    doc.add(f'<g class="hover"><g transform="translate({f(dx)} 62) rotate(-12) scale({.95 if not narrow else .85})"><path d="M-46 3L14 0" stroke="{p["accent"]}" stroke-width="5" stroke-linecap="round"/><circle cx="19" cy="0" r="6" fill="{p["accent"]}"/>'
            f'<g class="wing" fill="{p["cloud"] if not night else p["soft"]}" opacity=".85"><ellipse cx="-2" cy="-19" rx="6.5" ry="20" transform="rotate(-24 0 0)"/><ellipse cx="6" cy="-19" rx="6.5" ry="20" transform="rotate(14 6 0)"/><ellipse cx="2" cy="13" rx="4.5" ry="13" transform="rotate(26 0 0)"/></g></g></g>')
    return doc


# ------------------------------------------------------------------------------------------------ project cards
def card(project, night, narrow=False):
    p = pal(night)
    W, H, ah = 410, 322, 196
    doc = Doc(W, H, f'{project["name"]}: {project["line"]}.', radius=22)
    doc.add(f'<rect width="{W}" height="{H}" fill="{p["card"]}"/>')
    clip = doc.uid()
    doc.defs.append(f'<clipPath id="{clip}"><rect width="{W}" height="{ah}"/></clipPath>')
    doc.add(f'<g clip-path="url(#{clip})">')
    ART[project["art"]](doc, p, night, W, ah)
    doc.add("</g>")
    doc.add(doc.text(project["name"], 24, ah + 44, 31, "title", p["ink"]))
    for i, line in enumerate(balanced(project["line"], 18, "body", W - 48)):
        doc.add(doc.text(line, 24, ah + 74 + i * 25, 18, "body", p["soft"]))
    doc.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" stroke="{p["edge"]}" stroke-width="2"/>')
    return doc


def art_fisherman(doc, p, night, W, H):
    """Under the surface: a school swimming one way, and the one fish that is different, found."""
    doc.add(f'<rect width="{W}" height="44" fill="{p["sky"][2]}"/><rect y="40" width="{W}" height="{H - 40}" fill="{doc.gradient([(0, p["water"][1], 1), (1, p["water"][2], 1)])}"/>')
    bob(doc, "bob", 3, 2, 3)
    doc.anim("swim", "from{transform:translateX(-16px)}to{transform:translateX(16px)}", "animation:$ 7s ease-in-out infinite alternate")
    doc.anim("tail", "from{transform:scaleX(1)}to{transform:scaleX(.6)}", "transform-origin:-18px 0;animation:$ .9s ease-in-out infinite alternate")

    def fish(x, y, s, c, delay):
        return (f'<g class="swim" style="animation-delay:-{delay}s"><g transform="translate({x} {y}) scale({s})"><path class="tail" d="M-16 0L-36 -12Q-30 0 -36 12Z" fill="{c}"/>'
                f'<path d="M-22 0Q0 -20 26 0Q0 20 -22 0Z" fill="{c}"/><circle cx="14" cy="-3" r="2.2" fill="{p["water"][2]}"/></g></g>')
    pale = p["levels"][1] if not night else p["fish"]
    for i, (x, y, s) in enumerate(((70, 84, .85), (142, 112, 1), (66, 138, .9), (138, 166, .8), (334, 88, .8), (352, 158, .95), (212, 80, .7))):
        doc.add(fish(x, y, s, pale, i * 1.3))
    doc.add(f'<g transform="translate(262 40)"><g class="bob"><path d="M2 -60V0" stroke="{p["boat"]}" stroke-width="1.6"/><path d="M2 6V84q0 10 -9 10t-9 -9" stroke="{p["glint"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M-8 0A10 10 0 0 0 12 0Z" fill="{p["paper"]}"/><path d="M-8 0A10 10 0 0 1 12 0Z" fill="{p["accent"]}"/></g></g>')
    doc.add(fish(218, 134, 1.15, p["accent"], 3))


def art_semigit(doc, p, night, W, H):
    """A syntax tree drawn as a real one, with the branch that changed in blossom."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][1 if night else 2], 1)])}"/>')
    doc.add(f'<circle cx="318" cy="66" r="30" fill="{p["orb"]}" opacity="{.95 if not night else .9}"/>')
    doc.add(f'<path d="M0 {H - 30}Q110 {H - 58} 220 {H - 34}T{W} {H - 42}V{H}H0Z" fill="{p["hills"][2]}"/>')
    doc.anim("limb", "from{transform:rotate(-.9deg)}to{transform:rotate(1.1deg)}", "transform-origin:190px 190px;animation:$ 6s ease-in-out infinite alternate")
    doc.anim("bud", "0%,100%{transform:scale(1)}50%{transform:scale(1.13)}", "transform-box:fill-box;transform-origin:center;animation:$ 5s ease-in-out infinite")
    wood, calm, new = p["hills"][0] if night else p["boat"], p["leaf2"], p["petal"]
    lines = (("M188 172C190 146 186 130 190 112", 9), ("M190 118C170 104 142 100 126 84", 6), ("M190 114C200 96 222 92 240 82", 6), ("M126 84C112 76 98 74 82 78", 4), ("M126 84C124 68 120 56 112 44", 4),
             ("M190 114C188 92 180 72 178 40", 5), ("M240 82C256 80 270 84 286 96", 4), ("M240 82C242 66 240 52 246 38", 4))
    g = "".join(f'<path d="{d}" stroke="{wood}" stroke-width="{w}" stroke-linecap="round"/>' for d, w in lines)
    for i, (x, y, r, c) in enumerate(((126, 84, 13, calm), (82, 78, 19, calm), (112, 42, 20, calm), (178, 36, 22, calm), (240, 82, 13, new), (288, 98, 19, new), (248, 36, 21, new), (190, 112, 10, calm))):
        g += f'<circle class="bud" style="animation-delay:-{i * .7:.1f}s" cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
        if c == new:
            g += f'<circle cx="{x}" cy="{y}" r="{f(r * .42)}" fill="{p["petal2"]}"/>'
    doc.add(f'<g class="limb">{g}</g><path d="M150 {H - 20}q38 -12 78 0v24h-78z" fill="{p["hills"][3]}"/>')


def art_pseudocv(doc, p, night, W, H):
    """One page, filled exactly, and a second one folded into a crane."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][1], 1), (1, p["hills"][0], 1)])}"/>')
    doc.add(f'<path d="M0 {H - 26}H{W}V{H}H0Z" fill="{p["hills"][2]}"/>')
    doc.add(f'<rect x="68" y="24" width="120" height="158" rx="5" fill="{p["paper"]}"/><rect x="84" y="40" width="58" height="9" rx="4.5" fill="{p["accent"]}"/>')
    ink = "#8FB0B6"
    doc.anim("write", "0%,100%{transform:scaleX(1)}45%{transform:scaleX(.35)}", "transform-box:fill-box;transform-origin:left;animation:$ 11s ease-in-out infinite")
    for i, w in enumerate((88, 80, 86, 64, 88, 76, 84, 58, 88, 70)):
        doc.add(f'<rect class="write" style="animation-delay:-{i * .35:.2f}s" x="84" y="{60 + i * 11.4:.1f}" width="{w}" height="4.6" rx="2.3" fill="{ink}"/>')
    bob(doc, "bob", 6, 2.5, 3.6)
    a, b, c = p["paper"], p["line"], p["petal"]
    doc.add(f'<ellipse cx="292" cy="{H - 20}" rx="52" ry="5" fill="{p["boat"]}" opacity=".25"/><g transform="translate(290 104)"><g class="bob"><path d="M-10 18L-78 -30L-20 34Z" fill="{b}"/><path d="M10 18L-4 -66L42 6Z" fill="{c}"/>'
            f'<path d="M-10 18L-34 -58L24 6Z" fill="{a}"/><path d="M-24 34L-10 14L36 8L14 40Z" fill="{a}"/><path d="M24 14L66 -26L34 34L14 40Z" fill="{b}"/><path d="M66 -26L84 -20L62 -14Z" fill="{p["accent"]}"/></g></g>')


def art_classly(doc, p, night, W, H):
    """An open book with a small garden growing out of it."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][1], 1)])}"/><path d="M0 {H - 34}H{W}V{H}H0Z" fill="{p["hills"][1]}"/>')
    doc.add(f'<circle cx="205" cy="92" r="66" fill="{p["orb"]}" opacity="{.75 if not night else .14}"/>')
    doc.anim("sprout", "from{transform:rotate(-3deg)}to{transform:rotate(3.5deg)}", "transform-origin:0 0;animation:$ 5s ease-in-out infinite alternate")
    for i, (x, h, c) in enumerate(((205, 96, "petal"), (164, 66, "accent"), (247, 72, "petal2"), (132, 40, "leaf2"), (280, 44, "leaf2"))):
        g = f'<path d="M0 0Q{-5 + i * 2} {-h / 2} 0 {-h}" stroke="{p["leaf"] if not night else p["leaf2"]}" stroke-width="4" stroke-linecap="round"/>'
        for k, yy in ((-1, .34), (1, .52)):
            g += f'<path d="M0 {f(-h * yy)}q{12 * k} -14 {26 * k} -10q{-8 * k} 14 {-26 * k} 10Z" fill="{p["leaf2"]}"/>'
        if c != "leaf2":
            g += "".join(f'<ellipse cx="0" cy="-11" rx="7" ry="11" transform="translate(0 {-h}) rotate({a})" fill="{p[c]}"/>' for a in range(0, 360, 60)) + f'<circle cy="{-h}" r="6" fill="#F7D98B"/>'
        doc.add(f'<g transform="translate({x} {H - 48})"><g class="sprout" style="animation-delay:-{i * 1.7:.1f}s">{g}</g></g>')
    y = H - 22
    doc.add(f'<path d="M205 {y}C176 {y - 24} 122 {y - 30} 76 {y - 20}V{y + 4}C122 {y - 6} 176 {y} 205 {y + 14}C234 {y} 288 {y - 6} 334 {y + 4}V{y - 20}C288 {y - 30} 234 {y - 24} 205 {y}Z" fill="{p["accent"]}"/>'
            f'<path d="M205 {y}C176 {y - 28} 126 {y - 36} 84 {y - 28}V{y - 6}C126 {y - 14} 176 {y - 8} 205 {y + 8}Z" fill="{p["paper"]}"/><path d="M205 {y}C234 {y - 28} 284 {y - 36} 326 {y - 28}V{y - 6}C284 {y - 14} 234 {y - 8} 205 {y + 8}Z" fill="{p["paper"]}"/>'
            f'<path d="M205 {y}V{y + 8}" stroke="{p["line"]}" stroke-width="2"/><path d="M104 {y - 20}q40 -4 78 10M306 {y - 20}q-40 -4 -78 10" stroke="{p["line"]}" stroke-width="3" stroke-linecap="round"/>')


ART = {"fisherman": art_fisherman, "semigit": art_semigit, "pseudocv": art_pseudocv, "classly": art_classly}


def button(label, night, narrow=False):
    p = pal(night)
    W, H = 148, 52
    doc = Doc(W, H, label, radius=0)
    doc.add(f'<path d="{ellipse_pebble(W / 2, H / 2, W - 6, H - 4, len(label))}" fill="{p["hills"][3] if not night else p["stones"][0]}"/>')
    doc.add(doc.text(label, W / 2, H / 2 + 7, 20, "bold", "#FFFFFF" if not night else p["ink"], "middle"))
    return doc
