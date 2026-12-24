#!/usr/bin/env python3
"""Export glyph outlines and kerning to scripts/glyphs.json. Only needed when adding characters.

GitHub's image proxy blocks web fonts, so every letter inside an image is drawn as a path.

  npm i @fontsource/zen-antique-soft @fontsource/zen-maru-gothic
  pip install fonttools brotli uharfbuzz
  python3 scripts/fonts.py node_modules/@fontsource

Both families are SIL Open Font License 1.1.
"""
import io
import json
import pathlib
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

CHARS = "".join(chr(c) for c in range(32, 127)) + "’‘“”–—"
FACES = {
    "title": "zen-antique-soft/files/zen-antique-soft-latin-400-normal.woff2",
    "body": "zen-maru-gothic/files/zen-maru-gothic-latin-500-normal.woff2",
    "bold": "zen-maru-gothic/files/zen-maru-gothic-latin-700-normal.woff2",
}


def export(path):
    font = TTFont(path)
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    raw = buf.getvalue()
    font = TTFont(io.BytesIO(raw))
    cmap, gs = font.getBestCmap(), font.getGlyphSet()
    glyphs = {}
    for ch in CHARS:
        name = cmap.get(ord(ch))
        if name:
            pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
            gs[name].draw(pen)
            glyphs[ch] = [round(gs[name].width), pen.getCommands()]
    hbfont = hb.Font(hb.Face(raw))

    def advance(s):
        b = hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(hbfont, b, {"liga": False})
        return sum(p.x_advance for p in b.glyph_positions)

    upm, kern = font["head"].unitsPerEm, {}
    for a in glyphs:
        for c in glyphs:
            d = advance(a + c) - glyphs[a][0] - glyphs[c][0]
            if abs(d) >= upm * .004:
                kern[a + c] = d
    return {"upm": upm, "g": glyphs, "k": kern}


if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1])
    out = {k: export(base / v) for k, v in FACES.items()}
    dest = pathlib.Path(__file__).resolve().parent / "glyphs.json"
    dest.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(dest, dest.stat().st_size // 1024, "KB", {k: len(v["g"]) for k, v in out.items()})
