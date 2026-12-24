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
    glint="#FFF6E8", boat="#17414A", boat2="#2C6670", person="#15383F", straw="#EFD39C", cloth="#E9A08C", skin="#C98B6B",
    reed="#1B4C52", reed2="#2F6A6B", leaf="#3C7F78", leaf2="#5C9E8F", petal="#EE9FAE", petal2="#F9CBD0", lily="#4C9284",
    snow="#F7F4F0", peaks=("#8FAFC4", "#4C8296"), depth=("#4A9099", "#3B7F8A", "#2E6D79", "#225B68", "#184A57", "#103B48"), bed="#C9B79C", pebbles=("#EFE7DA", "#DCE4E4", "#E6D9CB", "#D3DEE0", "#EDE2D6"),
    chip="#F3FAF9", chip_ink="#15383F", fish="#A5D2CA", accent="#E8836B", paper="#FFFFFF", line="#A9C3C6")
NIGHT = dict(
    ink="#F3EFE0", soft="#B7C8D6", panel="#111F36", card="#14243D", edge="#233A58",
    sky=("#0C1830", "#1B3152", "#466384"), orb="#F8EDCB", halo="#F8EDCB", cloud="#7E9BB9",
    hills=("#3A5679", "#2B4566", "#1C3350", "#12243C"), water=("#4B6A8A", "#22405F", "#101F36"),
    glint="#F8EDCB", boat="#0A1526", boat2="#1B3450", person="#0A1526", straw="#CDB27E", cloth="#C77F6E", skin="#A87558",
    reed="#081220", reed2="#0E1C30", leaf="#1E4560", leaf2="#3A7284", petal="#D98BA0", petal2="#F2C3CB", lily="#27566A",
    snow="#DDE6EE", peaks=("#6F93B4", "#34557A"), depth=("#24466A", "#1E3C5D", "#193350", "#142A44", "#102239", "#0C1A2D"), bed="#33465C", pebbles=("#5A7289", "#4C657E", "#647A8C", "#506B84", "#5D7388"),
    chip="#40698D", chip_ink="#F3EFE0", fish="#5E87A3", accent="#F2A07F", paper="#E9EEF2", line="#8FA9BD")


def mix(a, b, k):
    """Blend two hex colours; k = 0 gives a, k = 1 gives b."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02X}" for i in (1, 3, 5))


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


def lake(doc, p, night, hz, sun, amps, top, seed=3, plain=False, quiet=()):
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
    for i, (fx, fy, s) in enumerate(((.5, .12, .7), (.95, .2, .7), (.1, .52, .6)) if plain else ((.13, .1, .8), (.93, .6, .8), (.27, .7, .72), (.62, .09, .6))):
        x, y = fx * W, fy * hz
        k = s * (1 if W > 900 else .8)
        doc.add(f'<g class="cloud" style="animation-delay:-{i * 11}s"><g transform="translate({f(x)} {f(y)}) scale({k})" fill="{p["cloud"]}" '
                f'opacity="{.16 if night else .5}"><rect x="-120" y="0" width="210" height="16" rx="8"/><rect x="-70" y="-15" width="130" height="18" rx="9"/>'
                f'<rect x="-30" y="13" width="170" height="14" rx="7"/></g></g>')

    if not plain:
        shore(doc, p, night, hz, amps, seed)
    water(doc, p, night, hz, sun, seed, plain, quiet)


def shore(doc, p, night, hz, amps, seed):
    W, H = doc.w, doc.h
    # hills, each layer closer and darker, with mist between them
    paths = []
    doc.anim("mist", "from{transform:translateX(-70px)}to{transform:translateX(70px)}", "animation:$ 30s ease-in-out infinite alternate")
    mist = doc.gradient([(0, p["cloud"], 0), (.5, p["cloud"], .55 if not night else .2), (1, p["cloud"], 0)], vertical=False)
    for i, amp in enumerate(amps):
        pts = ridge(seed * 7 + i * 5, W, hz - 6 * (len(amps) - 1 - i) * .4, amp)
        d = curve(pts) + f"V{hz + 3}H-80Z"
        paths.append((d, p["hills"][i]))
        haze = mix(p["hills"][i], p["sky"][2], (.62, .5, .34, .1)[i])           # each hill melts into the mist at its foot
        doc.add(f'<path d="{d}" fill="{doc.gradient([(0, p["hills"][i], 1), (1, haze, 1)])}"/>')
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

    doc.mirror = paths[1:]


def water(doc, p, night, hz, sun, seed, plain=False, quiet=()):
    W, H = doc.w, doc.h
    sx, sy, sr = sun
    # water with the hills mirrored in it
    doc.add(f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="{doc.gradient([(0, p["water"][0], 1), (.42, p["water"][1], 1), (1, p["water"][2], 1)])}"/>')
    if doc.mirror:
        clip = doc.uid()
        doc.defs.append(f'<clipPath id="{clip}"><rect y="{hz}" width="{W}" height="{H - hz}"/></clipPath>')
        mirrored = "".join(f'<path d="{d}" fill="{c}"/>' for d, c in doc.mirror)
        doc.add(f'<g clip-path="url(#{clip})"><g transform="translate(0 {f(hz * 1.62)}) scale(1 -.62)" opacity="{.3 if night else .2}">{mirrored}</g></g>')
    doc.add(f'<rect y="{hz - 1}" width="{W}" height="2.5" fill="{p["glint"]}" opacity="{.45 if not night else .2}"/>')

    # long slow ripples
    doc.anim("slide", "from{transform:translateX(-34px)}to{transform:translateX(34px)}", "animation:$ 13s ease-in-out infinite alternate")
    r = random.Random(seed + 9)
    for i in range(int((H - hz) / 13)):
        y = hz + 14 + i * 12.5 + r.uniform(-3, 3)
        k = (y - hz) / (H - hz)
        w = r.uniform(60, 170) * (.6 + k)
        x = r.uniform(-30, W - 60)
        delay = r.uniform(0, 26)
        if any(a - 40 < x + w and x < c + 40 and b < y < d for a, b, c, d in quiet):          # never through a word
            continue
        doc.add(f'<rect class="slide" style="animation-delay:-{delay:.1f}s" x="{f(x)}" y="{f(y)}" width="{f(w)}" '
                f'height="{f(1.6 + 2.2 * k)}" rx="2" fill="{p["glint"]}" opacity="{(.3 if not night else .12):.2f}"/>')
    # the path of light under the sun
    doc.anim("glint", "0%,100%{transform:scaleX(1);opacity:.85}50%{transform:scaleX(.55);opacity:.4}",
             "transform-box:fill-box;transform-origin:center;animation:$ 5s ease-in-out infinite")
    n = 0 if plain else int((H - hz) / 15)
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
        shade = mix(p["cloth"], p["boat"], .22)
        b += (f'<path d="M4 6C10 -16 34 -20 52 -8L50 8Z" fill="{p["boat2"]}"/><path d="M3 -60h12v14h-12z" fill="{mix(p["skin"], p["boat"], .2)}"/>'
              f'<path d="M-10 6C-20 -10 -20 -36 -8 -48C2 -55 18 -54 24 -43C30 -26 28 -10 26 6Z" fill="{p["cloth"]}"/><path d="M-10 6C-20 -10 -20 -36 -8 -48C-10 -30 -6 -10 4 6Z" fill="{shade}"/>'
              f'<path d="M12 -40C20 -28 32 -26 46 -31" stroke="{shade}" stroke-width="10" stroke-linecap="round"/><circle cx="48" cy="-32" r="5" fill="{p["skin"]}"/>'
              f'<circle cx="10" cy="-70" r="13" fill="{p["skin"]}"/><path d="M-4 -72C-5 -62 -2 -58 3 -58C5 -64 4 -70 8 -76Z" fill="{p["person"]}"/>'
              f'<path d="M-4 -78C-3 -94 22 -95 25 -79Z" fill="{p["straw"]}"/><path d="M-17 -74C-6 -83 28 -84 40 -76C28 -73 -4 -71 -17 -74Z" fill="{p["straw"]}"/><path d="M-4 -78C6 -81 16 -81 25 -79" stroke="{p["accent"]}" stroke-width="3"/>'
              f'<path d="M40 -26L172 -96" stroke="{p["boat"]}" stroke-width="3" stroke-linecap="round"/>'
              f'<path d="M172 -96Q188 -30 190 46" stroke="{p["boat"]}" stroke-width="1.4" opacity=".7"/>')
    else:
        b += f'<path d="M-30 -2L70 -26" stroke="{p["boat2"]}" stroke-width="5" stroke-linecap="round"/><ellipse cx="80" cy="-28" rx="17" ry="5.5" transform="rotate(-13 80 -28)" fill="{p["boat2"]}"/>'
    b += (f'<path d="M-108 -14C-92 26 -72 36 -44 37H52C84 36 104 18 118 -20C78 0 40 4 0 4C-40 4 -76 0 -108 -14Z" fill="{p["boat"]}"/>'
          f'<path d="M-98 -4C-60 14 60 16 108 -8" stroke="{p["boat2"]}" stroke-width="5" stroke-linecap="round"/>')
    if fisher:
        b += f'<circle cx="190" cy="46" r="5.5" fill="{p["accent"]}"/>'
    doc.add(f'<g transform="translate({x} {y}) scale({s})">{g}<g class="bob">{b}</g></g>')


def reeds(doc, p, x, y, n, s, seed, lean=0, heads=True):
    doc.anim("sway", "from{transform:rotate(-2.2deg)}to{transform:rotate(2.6deg)}", "transform-origin:0 0;animation:$ 6s ease-in-out infinite alternate")
    r = random.Random(seed)
    for i in range(n):
        h, b, dx = r.uniform(80, 190) * s, r.uniform(-34, 34) * s + lean, i * 15 * s + r.uniform(-5, 5)
        col = p["reed"] if i % 3 else p["reed2"]
        w = r.uniform(4, 6.5) * s
        blade = f'<path d="M{f(-w)} 8Q{f(b * .2 - w * .6)} {f(-h * .55)} {f(b)} {f(-h)}Q{f(b * .2 + w)} {f(-h * .5)} {f(w)} 8Z" fill="{col}"/>'
        if heads and i % 4 == 1:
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
        falling(doc, p, ((612, 60, 560), (596, 100, 500)))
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
        lake(doc, p, night, hz, (116, 262, 34), (96, 72, 46, 22), 210, seed=6)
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


# --------------------------------------------------------------------------------------------- the year as hills
def lantern(p, x, y, s, delay):
    """A paper lantern floating on the water, with its light spilling under it."""
    glow = "".join(f'<ellipse cy="-10" rx="{r}" ry="{r}" fill="#FFC87A" opacity="{o}"/>' for r, o in ((38, .1), (26, .16)))
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(s) if s >= 1 else round(s, 2)})"><path d="M-9 8H9L5 34H-5Z" fill="#FFD38F" opacity=".3"/>'
            f'<g class="bob" style="animation-delay:-{delay:.1f}s">{glow}<path d="M-13 -30H13L15 2H-15Z" fill="#FFC06A"/><path d="M-6 -27H6L8 -1H-8Z" fill="#FFE9B8"/>'
            f'<path d="M-13 -30H13M-14 -14H14" stroke="#D98B4A" stroke-width="1.8"/><path d="M-20 1H20L15 9H-15Z" fill="{p["boat"]}"/></g></g>')


def mountain(doc, p, cx, base, half, h, seed):
    """One soft peak with a lit side, a shaded side, and snow once it is tall enough."""
    r = random.Random(seed)
    lit, dark = p["peaks"]
    lean = r.uniform(-.1, .1) * half
    foot, prof = doc.gradient([(0, lit, 1), (1, mix(lit, p["sky"][2], .55), 1)]), ((1, 0), (.8, .1), (.56, .34), (.36, .62), (.17, .87), (.05, .985))
    jig = [r.uniform(-.03, .03) for _ in range(12)]
    left = [(cx - half * a + lean * b, base - h * (b + (jig[i] if 0 < i < 5 else 0))) for i, (a, b) in enumerate(prof)]
    right = [(cx + half * a + lean * b, base - h * (b + (jig[i + 6] if 0 < i < 5 else 0))) for i, (a, b) in enumerate(prof)][::-1]
    top = (cx + lean, base - h)
    out = f'<path d="{curve(left + [top] + right)}Z" fill="{foot}"/>'
    if h > 26:
        ridge = [top, (cx + lean - .05 * half, base - h * .8), (cx + lean + .08 * half, base - h * .58), (cx - .05 * half, base - h * .34), (cx + .1 * half, base)]
        tail = curve([right[-1]] + right[-2::-1] + [top])
        out += f'<path d="{curve(ridge)}L{tail[1:]}Z" fill="{doc.gradient([(0, dark, 1), (1, mix(dark, p["sky"][2], .4), 1)])}"/>'
    if h > 90:
        a, b = left[4], right[1]
        out += (f'<path d="{curve([a, left[5], top, right[0], b])}L{f(cx + lean + half * .09)} {f(b[1] - h * .035)}L{f(cx + lean + half * .03)} {f(b[1] + h * .05)}'
                f'L{f(cx + lean - half * .05)} {f(b[1] - h * .02)}L{f(cx + lean - half * .1)} {f(b[1] + h * .04)}Z" fill="{p["snow"]}"/>')
    return out


def year(t, night, narrow):
    """Each month is a mountain as tall as its contributions; every lantern is a day of the longest streak."""
    p, s, months = pal(night), t["summary"], t["months"]                          # months = [(first day, contributions)]
    best = max(months, key=lambda m: m[1])
    day = "day" if s["streak"] == 1 else "days"
    alt = (f'{s["total"]:,} contributions in the past year, across {s["active"]} days. Busiest month: {best[0]:%B}, with {best[1]:,}. '
           f'Longest streak: {s["streak"]} {day} in a row. Drawn as a mountain range beside a lake, one mountain a month.')
    if narrow:
        W, H, shore, tall, x0, x1, sun = 600, 800, 490, 176, 46, 554, (128, 356, 34)
    else:
        W, H, shore, tall, x0, x1, sun = 1200, 610, 400, 196, 92, 1108, (420, 268, 40)
    tx, n = (36 if narrow else 58), max(1, s["streak"])
    beside = not narrow and n <= 8                                               # room for the words next to the lanterns
    per = n if n <= (9 if narrow else 20) else math.ceil(n / math.ceil(n / (12 if narrow else 24)))
    lines = math.ceil(n / per)
    ly = shore + (110 if narrow else 112)
    gap = min(76, (W - 2 * tx - 30) / per)
    scale = min(1.12, gap / 50) / (1 if lines < 3 else 1.3)
    foot = ly + (lines - 1) * 52 * scale                                         # the lowest row of lanterns
    if not beside:
        H = max(H, round(foot + 178))                                            # grow, so a long streak never hides its caption
    quiet = [(0, shore + 4, W, shore + 46), (400, shore + 50, 1000, H - 40) if beside else (0, foot + 30, 620, H)]
    doc = Doc(W, H, alt)
    lake(doc, p, night, shore, sun, (0, 0, 0, 0), 240 if not narrow else 330, seed=11, plain=True, quiet=quiet)

    step = (x1 - x0) / (len(months) - 1)
    order = sorted(range(len(months)), key=lambda i: -months[i][1])                # tall ones stand at the back
    height = [9 + tall * m[1] / max(1, best[1]) for m in months]
    peaks = "".join(mountain(doc, p, x0 + i * step, shore + 2, step * (.92 if height[i] < 40 else 1.18), height[i], i * 7 + 2) for i in order)
    clip = doc.uid()
    doc.defs.append(f'<clipPath id="{clip}"><rect y="{shore}" width="{W}" height="{H - shore}"/></clipPath><g id="range">{peaks}</g>')
    doc.add(f'<g clip-path="url(#{clip})"><use href="#range" transform="translate(0 {f(shore * 1.45)}) scale(1 -.45)" opacity=".28"/></g>')
    base = mix(p["peaks"][1], p["sky"][2], .3)
    doc.add(f'<path d="{curve(ridge(5, W, shore, 16))}V{shore + 2}H-80Z" fill="{mix(p["peaks"][0], p["sky"][2], .45)}"/><use href="#range"/>'
            f'<rect y="{shore - 3}" width="{W}" height="5" fill="{base}"/>')

    # months along the shore
    size = 23
    for i, (first, _) in enumerate(months):
        if not narrow or (len(months) - 1 - i) % 2 == 0:
            doc.add(doc.text(first.strftime("%b"), x0 + i * step, shore + 34, size, "bold", p["ink"], "middle"))

    # a flag on the summit
    i = months.index(best)
    left_side = i >= len(months) / 2
    fx = x0 + i * step + random.Random(i * 7 + 2).uniform(-.1, .1) * step * 1.18
    fy = shore + 2 - height[i]
    doc.anim("flag", "from{transform:skewY(-7deg)}to{transform:skewY(9deg)}", "transform-origin:0 0;animation:$ 2.6s ease-in-out infinite alternate")
    doc.add(f'<g transform="translate({f(fx)} {f(fy)})"><path d="M0 4V-42" stroke="{p["ink"]}" stroke-width="3" stroke-linecap="round"/><path class="flag" d="M1 -42L{"-" if left_side else ""}30 -32L1 -22Z" fill="{p["accent"]}"/></g>')
    side, dx = ("end", -42) if left_side else ("start", 42)
    doc.add(doc.text(f"{best[1]:,} in {best[0]:%B}", fx + dx, fy - 26, 28, "bold", p["ink"], side), doc.text("my busiest month", fx + dx, fy + 5, 24, "body", p["ink"], side))

    # the total, in the open sky
    doc.add(doc.text(f'{s["total"]:,}', tx, 116 if narrow else 122, 108, "title", p["ink"]))
    if narrow:
        doc.add(doc.text("contributions in the past year,", tx, 162, 28, "body", p["ink"]), doc.text(f'across {s["active"]} days', tx, 200, 28, "body", p["ink"]))
    else:
        doc.add(doc.text(f'contributions in the past year, across {s["active"]} days', tx, 176, 28, "body", p["ink"]))

    # one lantern per day of the longest streak
    bob(doc, "bob", 3.2, 1.6, 3.4)
    r = random.Random(3)
    left = tx + 24
    for k in range(n):
        row, col = divmod(k, per)
        doc.add(lantern(p, left + col * gap + (row % 2) * gap * .4, ly + row * 52 * scale + r.uniform(-7, 7), scale, k * .7 % 7))
    big, small = f'{s["streak"]} {day} in a row', "My longest streak, one lantern for each day"
    if not beside:
        cy = H - 92
        doc.add(doc.text(big, tx, cy, 42, "title", p["ink"]), doc.text(small, tx, cy + 40, 26, "body", p["ink"]))
    else:
        cx = left + per * gap + 14
        doc.add(doc.text(big, cx, ly - 2, 44, "title", p["ink"]), doc.text(small, cx, ly + 36, 26, "body", p["ink"]))
    if not narrow:
        lotus(doc, p, 1136, 572, .78)
    return doc


# ----------------------------------------------------------------------------------------------- the stack, by depth
def stack(d, night, narrow):
    """A dive under the boat: each layer of the stack lies deeper than the one it supports, down to the lake bed."""
    p, layers = pal(night), d["stack"]
    alt = "What I build with, from the surface down. " + " ".join(f"{k}: {', '.join(v)}." for k, v in layers)
    W, size, ph, pitch, gap = (600, 27, 56, 70, 12) if narrow else (1200, 26, 54, 70, 12)
    x0, x1 = (34, 572) if narrow else (276, 1152)

    def flow(items, bold=0):
        rows, cur, x = [], [], x0
        for it in items:
            w = measure(it, size, "bold") + (44 if narrow else 38) + bold
            if cur and x + w > x1:
                rows.append(cur)
                cur, x = [], x0
            cur.append((it, x, w))
            x += w + gap
        return rows + [cur]
    surface = 150 if narrow else 158
    plan, y = [], surface
    for i, (name, items) in enumerate(layers):
        rows = flow(items, 14 if i == len(layers) - 1 else 0)
        h = (len(rows) * pitch + (106 if narrow else 62)) + (40 if i == len(layers) - 1 else 0)
        plan.append((name, rows, y, h))
        y += h
    H = round(y + 10)
    doc = Doc(W, H, alt)
    doc.add(f'<rect width="{W}" height="{surface + 20}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][2], 1)])}"/>')
    doc.add(f'<circle cx="{W * .84:.0f}" cy="{surface - 62}" r="30" fill="{p["orb"]}"/><circle cx="{W * .84:.0f}" cy="{surface - 62}" r="52" fill="{p["halo"]}" opacity=".15"/>')
    for seed, amp, c in ((4, 58, 0), (8, 34, 1)):
        doc.add(f'<path d="{curve(ridge(seed, W, surface, amp))}V{surface + 20}H-80Z" fill="{doc.gradient([(0, p["hills"][c], 1), (1, mix(p["hills"][c], p["sky"][2], .5), 1)])}"/>')
    rowboat(doc, p, night, W * (.36 if narrow else .3), surface - 18, .62 if narrow else .74, False)

    def wave(yy, a, ph0, L):
        return curve([(x, yy + a * math.sin(x / L * 6.283 + ph0)) for x in range(-180, W + 181, 40)])
    doc.anim("tide", "from{transform:translateX(-60px)}to{transform:translateX(60px)}", "animation:$ 14s ease-in-out infinite alternate")
    for i, (_, _, top, h) in enumerate(plan):
        doc.add(f'<path class="tide" style="animation-delay:-{i * 5}s" d="{wave(top, 6 if i else 5, i * 1.9, 420 + 60 * (i % 3))}V{H + 20}H-180Z" fill="{p["depth"][i]}"/>')
    # light falling through the water
    doc.anim("ray", "0%,100%{opacity:.35}50%{opacity:1}", "animation:$ 9s ease-in-out infinite")
    beam = doc.gradient([(0, "#FFFFFF", .16 if not night else .07), (1, "#FFFFFF", 0)])
    for i, (a, b) in enumerate(((.5, 90), (.64, 60), (.78, 120), (.93, 70))):
        x = a * W
        doc.add(f'<path class="ray" style="animation-delay:-{i * 2.4}s" d="M{f(x)} {surface + 8}h{b * .5:.0f}l{-H * .2 + b:.0f} {H * .62:.0f}h{-b * 1.7:.0f}Z" fill="{beam}"/>')

    # the bed, plants, fish and bubbles
    bed = plan[-1][2] + plan[-1][3] - 46
    doc.add(f'<path d="{wave(bed, 9, 1, 700)}V{H + 20}H-180Z" fill="{p["bed"]}"/>')
    for x, n, seed in ((W - (64 if narrow else 128), 5 if narrow else 7, 21), (10 if narrow else 0, 3, 5)):
        reeds(doc, dict(p, reed=p["leaf"], reed2=p["leaf2"]), x, bed + 22, n, .55 if narrow else .7, seed, heads=False)
    doc.anim("swim", "from{transform:translateX(-26px)}to{transform:translateX(26px)}", "animation:$ 11s ease-in-out infinite alternate")
    doc.anim("tail", "from{transform:scaleX(1)}to{transform:scaleX(.6)}", "transform-origin:-18px 0;animation:$ .9s ease-in-out infinite alternate")
    for i, (_, rows, top, h) in enumerate(plan[1:-1]):
        used = rows[-1][-1][1] + rows[-1][-1][2]
        if x1 - used > 130:
            fy = top + h - pitch * .5 - (24 if not narrow else 14)
            for k in range(2 if x1 - used > 200 else 1):
                doc.add(f'<g class="swim" style="animation-delay:-{i * 3 + k * 2}s">{fish_shape(p, x1 - 56 - k * 78, fy + k * 17 - 8, .95 - k * .2, p["accent"] if (i, k) == (1, 0) else p["fish"], p["depth"][-1])}</g>')
    for i in range(7):
        x = (.8 + .028 * i) * W
        doc.add(f'<circle class="fx" cx="{f(x)}" cy="{bed}" r="{3 + i % 3 * 1.6}" stroke="#FFFFFF" stroke-width="1.6" opacity="0"><animate attributeName="cy" from="{bed}" to="{surface + 24}" dur="{15 + i * 2}s" begin="-{i * 4}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.45;.45;0" keyTimes="0;.1;.85;1" dur="{15 + i * 2}s" begin="-{i * 4}s" repeatCount="indefinite"/></circle>')

    doc.anim("float", "from{transform:translateY(-2.5px)}to{transform:translateY(2.5px)}", "animation:$ 4.5s ease-in-out infinite alternate")
    light, n = ("#FFFFFF" if not night else p["ink"]), 0
    for i, (name, rows, top, h) in enumerate(plan):
        base = top + (92 if narrow else 40)
        ly = top + 62 if narrow else base + ph / 2 + 11
        doc.add(doc.text(name, x0 if narrow else 58, ly, 34 if narrow else 33, "title", light))
        for r, row in enumerate(rows):
            for it, x, w in row:
                yy = base + r * pitch
                if i == len(plan) - 1:                          # languages: stones on the bed
                    path = ellipse_pebble(x + w / 2, yy + ph / 2, w, ph + 6, n * 1.3)
                    col = p["pebbles"][n % 5]
                    g = f'<path d="{path}" fill="{mix(col, p["boat"], .22)}" transform="translate(0 5)"/><path d="{path}" fill="{col}"/>'
                    doc.add(g, doc.text(it, x + w / 2, yy + ph / 2 + size * .35, size, "bold", p["chip_ink"], "middle"))
                else:
                    doc.add(f'<g class="float" style="animation-delay:-{n * 1.3 % 9:.1f}s"><rect x="{f(x)}" y="{f(yy)}" width="{f(w)}" height="{ph}" rx="{ph / 2}" fill="{p["chip"]}"/>'
                            + doc.text(it, x + w / 2, yy + ph / 2 + size * .35, size, "bold", p["chip_ink"], "middle") + "</g>")
                n += 1
    return doc


def heading(text, night, narrow=False):
    """A section title in the same lettering as the hero, over a small wave."""
    p = pal(night)
    W = math.ceil(max(measure(text, 44, "title"), 90)) + 6
    doc = Doc(W, 74, text, radius=0)
    doc.add(doc.text(text, 1, 42, 44, "title", p["ink"]))
    doc.add(f'<path d="M3 64q9 -9 18 0t18 0t18 0t18 0" stroke="{p["accent"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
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
    pale = p["fish"]
    for i, (x, y, s) in enumerate(((70, 84, .85), (142, 112, 1), (66, 138, .9), (138, 166, .8), (334, 88, .8), (352, 158, .95), (212, 80, .7))):
        doc.add(fish(x, y, s, pale, i * 1.3))
    doc.add(f'<g transform="translate(262 40)"><g class="bob"><path d="M2 -60V0" stroke="{p["boat"]}" stroke-width="1.6"/><path d="M2 6V84q0 10 -9 10t-9 -9" stroke="{p["glint"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M-8 0A10 10 0 0 0 12 0Z" fill="{p["paper"]}"/><path d="M-8 0A10 10 0 0 1 12 0Z" fill="{p["accent"]}"/></g></g>')
    doc.add(fish(218, 134, 1.15, p["accent"], 3))


def fish_shape(p, x, y, s, c, eye):
    return (f'<g transform="translate({f(x)} {f(y)}) scale({s:.2f})"><path class="tail" d="M-16 0L-36 -12Q-30 0 -36 12Z" fill="{c}"/>'
            f'<path d="M-22 0Q0 -20 26 0Q0 20 -22 0Z" fill="{c}"/><circle cx="14" cy="-3" r="2.2" fill="{eye}"/></g>')


def art_athena(doc, p, night, W, H):
    """Three sensors on the shore, one drone, one track."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][2], 1)])}"/>')
    for seed, amp, c in ((3, 70, 0), (9, 38, 2)):
        doc.add(f'<path d="{curve(ridge(seed, W, H - 14, amp))}V{H}H-80Z" fill="{p["hills"][c]}"/>')
    doc.add(f'<path d="M0 {H - 22}Q200 {H - 34} {W} {H - 20}V{H}H0Z" fill="{p["hills"][3]}"/>')
    dx, dy = 258, 66
    doc.anim("beam", "0%,100%{opacity:.75}50%{opacity:.2}", "animation:$ 4.5s ease-in-out infinite")
    for i, (x, c) in enumerate(((84, "accent"), (168, "glint"), (330, "petal"))):
        doc.add(f'<path class="beam" style="animation-delay:-{i * 1.5}s" d="M{x} {H - 36}L{dx - 26} {dy + 8}H{dx + 26}Z" fill="{p[c]}" opacity=".6"/>')
    doc.add(f'<path d="M30 118C90 60 130 128 180 92S230 70 {dx - 40} {dy + 2}" stroke="{p["ink"]}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>')
    bob(doc, "bob", 4, 2, 2.8)
    doc.anim("spin", "from{transform:scaleX(1)}to{transform:scaleX(.35)}", "transform-box:fill-box;transform-origin:center;animation:$ .22s linear infinite alternate")
    b = p["person"] if not night else p["cloud"]
    doc.add(f'<g transform="translate({dx} {dy})"><g class="bob"><path d="M-36 -8L0 0L36 -8M-12 6L-20 20M12 6L20 20" stroke="{b}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/><rect x="-16" y="-9" width="32" height="18" rx="8" fill="{b}"/><circle cy="3" r="5" fill="{p["accent"]}"/>'
            f'<ellipse class="spin" cx="-36" cy="-14" rx="20" ry="3" fill="{b}"/><ellipse class="spin" cx="36" cy="-14" rx="20" ry="3" fill="{b}"/></g></g>')
    ink = p["boat"]
    doc.add(f'<path d="M70 {H - 18}L84 {H - 40}L98 {H - 18}M154 {H - 20}L168 {H - 42}L182 {H - 20}M316 {H - 16}L330 {H - 40}L344 {H - 16}" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M66 {H - 50}A20 20 0 0 0 102 {H - 50}Z" fill="{p["accent"]}"/><rect x="155" y="{H - 56}" width="26" height="17" rx="5" fill="{p["orb"]}"/><circle cx="330" cy="{H - 47}" r="11" fill="{p["petal"]}"/><circle cx="330" cy="{H - 47}" r="4.5" fill="{ink}"/>')


def art_policy(doc, p, night, W, H):
    """A value on the left, and the exact line on the page it came from."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][1], 1), (1, p["hills"][0], 1)])}"/><path d="M0 {H - 22}H{W}V{H}H0Z" fill="{p["hills"][2]}"/>')
    ink, paper = "#A9C3C6", p["paper"]
    for i, (x, y, rot) in enumerate(((236, 26, 7), (222, 22, 2))):
        doc.add(f'<rect x="{x}" y="{y}" width="126" height="152" rx="6" fill="{mix(paper, p["hills"][1], .3 - .3 * i)}" transform="rotate({rot} {x + 63} {y + 76})"/>')
    g = f'<g transform="rotate(2 285 98)"><rect x="238" y="38" width="52" height="8" rx="4" fill="#5F909F"/>'
    for i, w in enumerate((94, 84, 92, 70, 90, 80, 60)):
        g += f'<rect x="238" y="{60 + i * 15}" width="{w}" height="5" rx="2.5" fill="{ink}"/>'
    doc.anim("mark", "0%,100%{transform:scaleX(1)}50%{transform:scaleX(.55)}", "transform-box:fill-box;transform-origin:left;animation:$ 7s ease-in-out infinite")
    doc.add(g + '<rect class="mark" x="233" y="100" width="102" height="16" rx="5" fill="#F6CF7A" opacity=".75"/><rect x="238" y="105" width="70" height="5" rx="2.5" fill="#15383F"/></g>')
    doc.anim("dash", "from{stroke-dashoffset:26}to{stroke-dashoffset:0}", "animation:$ 2.4s linear infinite")
    doc.add(f'<path class="dash" d="M172 74C200 74 200 110 230 110" stroke="{p["accent"]}" stroke-width="4" stroke-dasharray="3 10" stroke-linecap="round"/>')
    for i, (y, w, on) in enumerate(((36, 60, 0), (58, 82, 1), (100, 52, 0), (132, 70, 0))):
        if on:
            doc.add(f'<rect x="44" y="{y - 4}" width="128" height="40" rx="10" fill="{paper}"/><rect x="56" y="{y + 7}" width="38" height="6" rx="3" fill="{ink}"/><rect x="56" y="{y + 19}" width="{w}" height="7" rx="3.5" fill="#15383F"/><circle cx="156" cy="{y + 16}" r="7" fill="{p["accent"]}"/>')
        elif i:
            doc.add(f'<rect x="44" y="{y + 4}" width="128" height="26" rx="8" fill="{paper}" opacity=".55"/><rect x="56" y="{y + 14}" width="{w}" height="6" rx="3" fill="#7FA0A8"/>')


def art_clearback(doc, p, night, W, H):
    """A coin that leaves the shopper, and comes back as a ripple."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][2], 1)])}"/><rect y="128" width="{W}" height="{H}" fill="{doc.gradient([(0, p["water"][1], 1), (1, p["water"][2], 1)])}"/>')
    doc.anim("ring", "0%{transform:scale(.3);opacity:.9}100%{transform:scale(1);opacity:0}", "transform-box:fill-box;transform-origin:center;animation:$ 6s ease-out infinite")
    for i in range(3):
        doc.add(f'<ellipse class="ring" style="animation-delay:-{i * 2}s" cx="286" cy="158" rx="96" ry="20" stroke="{p["glint"]}" stroke-width="3" opacity="{.7 - .2 * i:.1f}"/>')
    doc.anim("dash", "from{stroke-dashoffset:0}to{stroke-dashoffset:-26}", "animation:$ 2.4s linear infinite")
    doc.add(f'<path class="dash" d="M270 60C226 8 154 8 126 58" stroke="{p["accent"]}" stroke-width="4.5" stroke-dasharray="3 10" stroke-linecap="round"/><path d="M114 46L125 62L140 50" stroke="{p["accent"]}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
    bob(doc, "bob", 4, 2, 3)
    doc.add(f'<g transform="translate(286 100)"><g class="bob"><circle cx="4" cy="3" r="42" fill="#D79B45"/><circle r="42" fill="#F6CF7A"/><circle r="33" stroke="#D79B45" stroke-width="3"/>'
            f'<path d="M-13 -17H14M-13 -7H14M-13 -17H-4C9 -17 9 4 -4 4H-13L8 21" stroke="#8A5A1E" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    # the receipt, floating as a paper raft
    doc.add(f'<ellipse cx="124" cy="174" rx="62" ry="6" fill="{p["boat"]}" opacity=".25"/><g transform="translate(124 172)"><g class="bob" style="animation-delay:-2s"><path d="M-40 0V-98H40V0L30 -8L20 0L10 -8L0 0L-10 -8L-20 0L-30 -8Z" fill="{p["paper"]}"/>'
            f'<rect x="-28" y="-84" width="34" height="7" rx="3.5" fill="#5F909F"/><rect x="-28" y="-66" width="56" height="5" rx="2.5" fill="#A9C3C6"/><rect x="-28" y="-54" width="44" height="5" rx="2.5" fill="#A9C3C6"/><rect x="-28" y="-38" width="56" height="17" rx="5" fill="{p["accent"]}"/><path d="M-8 -30L-2 -25L9 -34" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g></g>')


def art_everything(doc, p, night, W, H):
    """Every saved version is a paper boat in the wake; any of them can sail again."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][2], 1)])}"/><circle cx="92" cy="64" r="26" fill="{p["orb"]}"/><circle cx="92" cy="64" r="44" fill="{p["halo"]}" opacity=".14"/>')
    doc.add(f'<path d="{curve(ridge(6, W, 128, 40))}V132H-80Z" fill="{p["hills"][0]}"/>')
    doc.anim("tide", "from{transform:translateX(-14px)}to{transform:translateX(14px)}", "animation:$ 7s ease-in-out infinite alternate")

    def wave(y, ph, c):
        return f'<path class="tide" style="animation-delay:-{ph * 2}s" d="{curve([(x, y + 4 * math.sin(x / 26 + ph)) for x in range(-40, W + 41, 14)])}V{H + 4}H-40Z" fill="{c}"/>'
    doc.add(wave(126, 0, p["water"][1]))
    bob(doc, "bob", 3.2, 2.2, 3.2)
    for i, (x, k, o) in enumerate(((52, .62, .45), (122, .76, .65), (204, .92, .85), (314, 1.42, 1))):
        a, b = mix(p["water"][1], p["paper"], o), mix(p["water"][1], p["line"], o)
        doc.add(f'<g transform="translate({x} {148 + i * 3}) scale({k})"><g class="bob" style="animation-delay:-{i * 1.3}s"><path d="M-34 -14H34L20 8H-20Z" fill="{a}"/><path d="M0 -46L-20 -14H0Z" fill="{a}"/><path d="M0 -46L20 -14H0Z" fill="{b}"/><path d="M0 -14H34L20 8Z" fill="{b}" opacity=".6"/>'
                + (f'<path d="M0 -44V-60L16 -54L0 -48" fill="{p["accent"]}" stroke="{p["accent"]}" stroke-width="2" stroke-linejoin="round"/>' if i == 3 else "") + "</g></g>")
    doc.add(wave(160, 2, p["water"][2]))
    doc.anim("dash", "from{stroke-dashoffset:26}to{stroke-dashoffset:0}", "animation:$ 2.4s linear infinite")
    doc.add(f'<path class="dash" d="M122 100C136 34 214 22 262 74" stroke="{p["accent"]}" stroke-width="4.5" stroke-dasharray="3 10" stroke-linecap="round"/><path d="M264 56L265 78L244 73" stroke="{p["accent"]}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')


def art_everyskill(doc, p, night, W, H):
    """A whole fan of guides, opening out of a single lantern."""
    doc.add(f'<rect width="{W}" height="{H}" fill="{doc.gradient([(0, p["sky"][0], 1), (1, p["sky"][1 if night else 2], 1)])}"/><path d="M0 {H - 24}Q200 {H - 40} {W} {H - 22}V{H}H0Z" fill="{p["hills"][2]}"/>')
    doc.anim("fan", "from{transform:rotate(-1.6deg)}to{transform:rotate(1.6deg)}", "transform-origin:0 0;animation:$ 5s ease-in-out infinite alternate")
    cols = (p["hills"][1], p["leaf2"], p["petal2"], p["paper"], p["petal"], p["accent"], p["hills"][1])
    for i, a in enumerate((-66, -44, -22, 0, 22, 44, 66)):
        c = cols[i]
        doc.add(f'<g transform="translate(205 {H - 26}) rotate({a})"><g class="fan" style="animation-delay:-{i * .8:.1f}s"><rect x="-23" y="-148" width="46" height="66" rx="8" fill="{c}"/><rect x="-13" y="-136" width="20" height="5" rx="2.5" fill="{p["boat"]}" opacity=".55"/>'
                f'<rect x="-13" y="-125" width="26" height="4" rx="2" fill="{p["boat"]}" opacity=".3"/><rect x="-13" y="-116" width="22" height="4" rx="2" fill="{p["boat"]}" opacity=".3"/><path d="M0 -80V-40" stroke="{c}" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round"/></g></g>')
    doc.anim("lamp", "0%,100%{opacity:1}40%{opacity:.75}70%{opacity:.92}", "animation:$ 5s ease-in-out infinite")
    doc.add(f'<g class="lamp" transform="translate(205 {H - 34})">' + "".join(f'<circle r="{r}" fill="#FFC87A" opacity="{o}"/>' for r, o in ((62, .12), (44, .18))) +
            f'</g><g transform="translate(205 {H - 16})"><path d="M-22 -44H22L26 0H-26Z" fill="#FFC06A"/><path d="M-10 -40H10L13 -4H-13Z" fill="#FFE9B8"/><path d="M-22 -44H22M-24 -22H24" stroke="#D98B4A" stroke-width="2.4"/><path d="M-28 -50H28V-43H-28ZM-32 0H32V7H-32Z" fill="{p["boat"]}"/></g>')


ART = {"athena": art_athena, "fisherman": art_fisherman, "policy": art_policy, "clearback": art_clearback,
       "everything": art_everything, "everyskill": art_everyskill}


def button(label, night, narrow=False):
    p = pal(night)
    W, H = 148, 52
    doc = Doc(W, H, label, radius=0)
    doc.add(f'<path d="{ellipse_pebble(W / 2, H / 2, W - 6, H - 4, len(label))}" fill="{p["hills"][3] if not night else p["chip"]}"/>')
    doc.add(doc.text(label, W / 2, H / 2 + 7, 20, "bold", "#FFFFFF" if not night else p["ink"], "middle"))
    return doc
