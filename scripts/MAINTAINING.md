# Maintaining the profile

One lake, two times of day: visitors using GitHub's light mode see dawn, dark mode sees a moonlit night.
`README.md` and `assets/` are generated, so edit the sources below instead.

| To change | Edit |
|---|---|
| Any words, links, projects, tools or questions | `scripts/profile.json` |
| Colours (`DAWN`, `NIGHT`) or any illustration | `scripts/scenes.py` |
| Section order, or which text is plain Markdown | `scripts/build.py` |

Then run `python3 scripts/build.py` (Python 3.10+, standard library only).

## How it stays readable

- Long text is real Markdown, so it follows the reader's font size and theme.
- Wide images have a second, narrower drawing for tablets and phones (`-narrow`). The calendar becomes three rows
  of 18 weeks there, so a day is about the same size on a phone as on a laptop.
- Text inside a 1200-wide image is at least 22 units, and in a 600-wide one too. Keep it that way.
- Project cards have a fixed width, so two sit side by side when there is room and stack when there is not.

## Images

- `build.picture()` writes every variant (day or night, wide or narrow, moving or `-still`) and the `<picture>` that
  picks one. `-still` files are for visitors who ask their system for reduced motion.
- Motion is CSS inside the SVG. Do not use `<mask>` or `<filter>`: browsers repaint the whole image every frame.
- Letters are outlines from `scripts/glyphs.json` (Zen Antique Soft and Zen Maru Gothic, SIL Open Font License),
  because GitHub blocks web fonts in images. To add characters, see `scripts/fonts.py`.
- A new project needs an illustration function in `ART` (`scripts/scenes.py`).

## Contribution calendar

`.github/workflows/telemetry.yml` runs daily at 03:17 UTC, or from the Actions tab. It fetches the calendar GitHub
itself shows on the profile, redraws, and commits only if something changed. If GitHub's API fails, the previous
images stay up.
