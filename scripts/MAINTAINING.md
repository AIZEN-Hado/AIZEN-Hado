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
- Wide images have a second, narrower drawing for tablets and phones (`-narrow`).
- Text inside a 1200-wide image is at least 22 units, and in a 600-wide one too. Keep it that way.
- Project cards have a fixed width, so two sit side by side when there is room and stack when there is not.

## Images

- `build.picture()` writes every variant (day or night, wide or narrow, moving or `-still`) and the `<picture>` that
  picks one. `-still` files are for visitors who ask their system for reduced motion.
- Motion is CSS inside the SVG. Do not use `<mask>` or `<filter>`: browsers repaint the whole image every frame.
- Letters are outlines from `scripts/glyphs.json` (Zen Antique Soft and Zen Maru Gothic, SIL Open Font License),
  because GitHub blocks web fonts in images. To add characters, see `scripts/fonts.py`.
- A new project needs an illustration function in `ART` (`scripts/scenes.py`).

- A project with no public repository has `"code": null` in `profile.json`; its card then links to the live site.

## The year picture

One mountain a month, as tall as that month's contributions; the flag marks the busiest. Each lantern on the water is
one day of the longest streak, and the picture grows taller if the streak needs more rows. The numbers are the ones
GitHub shows on the profile, so private work counts only while "Private contributions" is on in GitHub's settings.

`.github/workflows/telemetry.yml` refreshes it daily at 03:17 UTC, or from the Actions tab, and commits only if
something changed. If GitHub's API fails, the previous images stay up.

## The stack picture

`profile.json → stack` is ordered from the surface down. The last layer is drawn as stones on the lake bed.
