---
name: project-logo
description: Design a project logo: draw ideas, compare them, iterate, and export files.
---

# Project logo

Designs a logo for a software project: draws a few ideas as SVG, shows them side by side so the user picks from pictures rather than descriptions, iterates on the one they choose, and exports the files each destination needs, such as drupal.org's Project Browser `logo.png`.

Arguments (optional): the project's directory, and a destination from [references/destinations.md](references/destinations.md). Defaults: the current directory, and the destination its host suggests (a drupal.org project gets Project Browser).

The user can save a color scheme for all their logos, and how many ideas to start with, as [preferences](references/preferences.md). Read them before drawing (`scripts/prefs.py --project <id> get any.branding`, and `any.logo`).

## Requirements

- An SVG renderer: `rsvg-convert` (librsvg, best), or a Chromium-based browser (Chrome, Edge, Chromium) that runs headless, or ImageMagick as a last resort, which renders SVG poorly without librsvg.
- ImageMagick (`magick` and `montage`) for comparison boards.
- Optional: `pngquant` for smaller PNGs. ImageMagick is the fallback.
- Python 3.11 or later, only to read a saved preferences file.

The `scripts/` and `references/` paths are in this skill's own directory. Run the scripts with `sh`. Keep work files in a temporary directory outside the project (your tool's scratch directory, or `mktemp -d`), and write only the final files into the project.

## Rules for every logo

- A square SVG, `viewBox="0 0 512 512"`, with a solid, colored background filling the square, and the symbol inside it with about 64 px of margin. A colored square reads the same on light and dark pages, where transparent logos with dark parts disappear and white squares stand out as blocks.
- A simple symbol for what the project does, such as a megaphone for announcements. Flat shapes, a few colors, and strokes thick enough to survive at 32 px, the size of browser tabs and small avatars.
- No text or project name: it can't be read at thumbnail size, and logo guidelines such as drupal.org's discourage it.
- No rounded corners on the background when the destination rounds them itself (see the destination).
- Don't copy another project's logo, a trademark, or a specific artist's style.

## 1. Understand the project

Read the project's README (and `*.info.yml`, `package.json` or `composer.json` description) and say in one sentence what it does. List two to four concepts a symbol could show, such as "a date", "an action running", "many kinds of content". Check whether the project already has a logo or an open issue or merge request about one; if so, say so and ask whether to continue.

If the user already has ideas, such as earlier drawings, start from them: include them on the first board as they are, next to new ones.

## 2. Draw a first round

Draw three ideas (or `any.logo.first_round_ideas`), each from a different concept, as SVG files following the rules, in the colors from `any.branding` when they're set. Give each a letter and a two- to four-word name, such as "A: calendar with play".

Render each to a 512 px PNG:

```
sh scripts/render.sh <idea>.svg <idea>.png 512
```

## 3. Show a comparison board

```
sh scripts/board.sh board.png "A: calendar with play=a.png" "B: clock with bolt=b.png" ...
```

The board shows each idea at full size with its label, and as 64 px and 32 px thumbnails on a light and a dark background. Look at it yourself before showing it, and fix anything cut off, unreadable at 32 px, or lost against either background. Then show it to the user (open it, or give its full path) and describe each idea in a line: what it shows, and its strengths and weaknesses at small size.

Ask which to take further, with your tool's multiple-choice prompt if it has one. If the user turns the whole round down, draw a fresh board of six to nine different ideas, from concepts not tried yet, rather than variations of the same ones.

## 4. Iterate

Change the chosen idea as the user asks, or suggest two or three variations yourself: colors, simpler shapes, a bolder symbol, a different badge. Show each round as a board with the previous version first, so changes are easy to compare. Keep earlier versions' files, so the user can go back.

## 5. Export

For the destination, follow [references/destinations.md](references/destinations.md): file names, sizes and size limits. In general:

1. Render the final PNG at the destination's size with `scripts/render.sh`.
2. Shrink it with `sh scripts/compress.sh <file>.png`, which uses `pngquant` or ImageMagick with dithering off (dithering speckles flat colors). Flat logos end up around 2 to 8 KB at 512 px.
3. Look at the result again on a board (`scripts/board.sh` with only the final file) before writing it into the project.
4. Keep the SVG source in the project where the destination expects it, so the logo is easy to change later.

Say which files you wrote. Don't commit them: the logo usually goes in a change of its own, with an issue such as "Add a project logo".

## Reviewing a logo someone else made

Check it against the destination's requirements and the rules above. A transparent background or text isn't a reason to hold it back, but mention a background it disappears against, and ask for its SVG source if it was drawn as a vector.
