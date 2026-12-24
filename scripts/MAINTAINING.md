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

## The lantern festival (contributions and streak)

Every day with a contribution in the past year is one sky lantern let go from the boat, newest nearest. A bigger lantern
is a busier day. The longest streak is rose-coloured and tied together with a string. The numbers are the ones GitHub
shows on the profile, so private work counts only while "Private contributions" is on in GitHub's settings.

## The koi pond (public repositories)

One koi for every public repository that is not a fork, coloured by the main language GitHub reports. This profile
repository is left out. Colours are in `KOI` (`scripts/scenes.py`); a language without one is counted as "Other".

`.github/workflows/telemetry.yml` refreshes both daily at 03:17 UTC, or from the Actions tab, and commits only if
something changed. If GitHub's API fails, the previous images stay up.

## Visitors' lanterns

The "Leave a lantern" button opens a ready-filled issue. When a visitor posts it, `.github/workflows/lantern.yml` adds
their GitHub name to `scripts/guests.json`, redraws the lake, replies and closes the issue. The newest 10 names are
shown (6 on phones).

- To take a name off, delete its line in `scripts/guests.json` and push. To keep someone out, block them on GitHub.
- To stop taking lanterns, disable the `lantern` workflow in the Actions tab and remove the button in `build.py`.
- Only the account name is used. Nothing written in the issue is read, stored, shown or passed to a shell.

## The stack picture

`profile.json → stack` is ordered from the surface down. The last layer is drawn as stones on the lake bed.
