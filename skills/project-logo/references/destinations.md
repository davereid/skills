# Logo destinations

## drupal.org Project Browser

drupal.org shows `logo.png` from the root of the project's default branch in Project Browser, as the project's avatar on git.drupalcode.org and on its project page, within about an hour of the merge. See drupal.org's [logo guidelines](https://www.drupal.org/docs/extending-drupal/contributed-modules/contributed-module-documentation/project-browser/module-maintainers-how-to-update-projects-to-be-compatible-with-project-browser#s-logo).

- `logo.png`: 512×512 PNG, not animated, at the repository root. drupal.org suggests 10 KB or less.
- `logo_svg.txt`: the SVG source, at the repository root, which drupal.org asks for with vector logos. Few projects include it, so it's easy to miss.
- No rounded corners: drupal.org rounds them.
- Check an existing logo with `git ls-tree origin/<default branch> logo.png`.
- After it merges, remove any logo added as the first image on the project page: Project Browser no longer uses it.

## GitHub repository

- Social preview: 1280×640 PNG (at least 640×320), under 1 MB, uploaded in the repository's Settings > General > Social preview. It can't be set through the API. Put the square logo in the middle of a background of the same color, leaving room for GitHub's crops.
- An organization's or user's avatar is a square image, which GitHub shows in a circle in places: keep the symbol inside the middle circle.
- Commit the SVG source (for example `docs/logo.svg`) so it's easy to change later.

## Documentation site and favicon

- MkDocs Material: `theme.logo` and `theme.favicon` in `mkdocs.yml`, pointing at files in `docs/` (for example `docs/assets/logo.svg`). An SVG works for both.
- A plain site: an SVG favicon (`<link rel="icon" href="/favicon.svg" type="image/svg+xml">`), plus a 32×32 PNG or ICO for older browsers.
- Favicons are shown at 16 to 32 px: check the symbol still reads at 32 px, and simplify it for the favicon if it doesn't.
