---
name: update-docs
description: Update a drupal.org project's README, docs and project page, e.g. for releases.
---

# Update docs

Keeps a drupal.org project's documentation in step with its code: the `README.md`, the `docs/` directory, and the project page HTML generated from the README (`README.html`), whose opening paragraph is the project's summary. It also looks for what the documentation is missing.

Use it whenever the docs may be out of date: when a change adds or changes a feature (a setting, service, public method, plugin or Drush command), when asked to update the README, docs or project page, and always before tagging a release (the `create-release` skill runs it).


## Steps

1. Find the project root: the directory with the main `*.info.yml` and `README.md`. If there's no `*.info.yml`, this isn't a Drupal project: say so and stop.
2. Work out what to document: the change at hand, or everything since the last release (`git describe --tags --abbrev=0`, then `git log` and `git diff --stat` from that tag).
3. **Find what's missing.** List what the changes add or change that users or developers rely on, and check each is documented in the README or `docs/`:
   - for site builders: settings and configuration forms, `$settings` keys in `settings.php`, permissions, pages and their paths, Drush commands and options, new requirements or a higher minimum Drupal core version;
   - for developers: plugin types and attributes, services, public methods on interfaces and base classes, hooks (`*.api.php`), events, render elements, theme hooks and libraries meant for reuse.

   Also check the other way: documented features, settings, commands or methods that were renamed or removed. List the gaps, with where each belongs (README section or `docs/` page). Document the ones the changes added; for older gaps, suggest them and ask before writing.
4. Update `README.md` to follow the template (below), and `docs/` (see README or docs/). Don't name client projects, sites or organizations: describe features generically.
5. If `README.html` exists, or the user asks for it, regenerate it:
   ```
   python3 <this skill's directory>/scripts/readme2html.py --base=https://git.drupalcode.org/project/<name>/-/blob/<default branch>/ [--docs=https://project.pages.drupalcode.org/<name>/] [--sidebar=<url> ...] README.md > README.html
   ```
   `--base` turns the README's relative links, such as `LICENSE`, into full URLs that work on drupal.org. Add `--docs` when the project publishes its docs with MkDocs (the `setup-docs` skill sets it up): links to `docs/<page>.md` then go to the page on the docs site. Pass each link the project page's sidebar already has as `--sidebar`, so the Resources section doesn't repeat it: read them from `https://www.drupal.org/api-d7/node.json?field_project_machine_name=<name>` (with a browser `User-Agent`), as the `url` of each `field_project_*` link field except `field_project_license`, such as a demo video in `field_project_documentation`. Get the default branch from `git ls-remote --symref origin HEAD`, or ask when the project has no remote yet. If `README.html` is tracked by git, ask before writing it: it's meant to be an untracked working file.

   The script arranges the README's sections in drupal.org's project page template (see "README.html"). Check where it put each `##` section, and move the ones it guessed wrong with `--section="<heading>=<section>"`: a section headed "Configuring the server" belongs in `post-installation`, not as a feature. Run `scripts/test_readme2html.py` after changing the script.

   If it's untracked and not ignored (`git check-ignore -q README.html` fails), offer to ignore it so it isn't committed by accident: by default in `.git/info/exclude`, which only affects this checkout, or in the project's `.gitignore` if it has one and other maintainers use this skill too.
6. **Check the README's opening paragraph**, which is the project's summary: drupal.org shows its first 200 characters when browsing projects. Keep it within 200 characters (count them with a script), and change it only when the README's changes affect it. Write it for people new to Drupal, answering "What solution does this module provide?": open with what the module gives them, in concrete terms ("see each site's Drupal and PHP versions on a dashboard"), not a vague benefit ("keeps your site in good shape", "healthy", "powerful", "easy"): every claim should say what someone can see or do. No technical terms (plugins, APIs, Drush, cache tags, class names), no requirements, US English. The paragraphs after it can explain how the module works.
7. **Screenshots**, when the project has a UI (settings forms, dialogs, pages) and a local site that runs it, such as DDEV: take `project.png` for the project page, and retake the `docs/` screenshots that `check_screenshots.py` lists (see "Screenshots"). Without a running site, list them as missing or out of date instead.
8. Older versions of this skill wrote `project.html` and `summary.html`, and a `<!-- Summary: … -->` comment at the top of `README.html`. If the README's opening paragraph is weaker than that summary, suggest its wording for the opening paragraph. Then the regenerated `README.html` replaces them: ask before deleting untracked `project.html` or `summary.html`.
9. Remind the user to paste `README.html` into the project page's description once the change is released, and to clear the project's summary field (Edit summary) if it's set, so the opening paragraph shows instead. To copy it: `pbcopy < README.html` on macOS, or `xclip -selection clipboard < README.html` on Linux. If `project.png` changed, remind them to upload it to the project page's images on its edit form (`https://www.drupal.org/node/<project nid>/edit`).


## README template

Follow drupal.org's [README.md template](https://www.drupal.org/docs/develop/managing-a-drupalorg-theme-module-or-distribution-project/documenting-your-project/readmemd-template):

- The project name is the only `#` heading.
- The introduction opens with a summary of at most 200 characters (step 6), which drupal.org shows when browsing projects.
- A "Resources" section, just before Maintainers, lists the issue queue and the docs site, with the `docs/` pages as sub-items, plus any other links worth having, such as a demo video. `readme2html.py` leaves the issue queue and docs items out of the project page, whose sidebar links both, as well as any other link the sidebar has (step 5's `--sidebar`), and leaves the section out when nothing else is in it. Elsewhere, link `docs/` pages where they fit in the text, such as a setup step.
- Leave out the template's "For a full description of the module, visit the project page" link: the project page is generated from the README's own content.
- Required sections are Requirements (every dependency outside core, or say there are none), Installation (link to the standard steps and only note what's different), and Configuration.
- Optional sections are a table of contents, Recommended modules, Troubleshooting and FAQ, and Maintainers. Leave out supporting organizations, since the project page lists them.
- Headings use sentence case with two blank lines before them, and lists use `-` and `1.`. Don't wrap lines at 80 columns: it's hard to maintain and makes diffs noisy.


## README or docs/

The README, and the project page made from it, is for site builders: what the module does, requirements, installation, configuration, the features it includes and its Drush commands. Developer documentation goes in `docs/`, one Markdown page per topic: plugin APIs and how to write plugins, hooks, data formats, guides to extending the module, and long code examples.

- When the README's developer sections run past about a screen, or the project has `docs/` but no `mkdocs.yml`, suggest the `setup-docs` skill from [drupal-gitlab-api-docs](https://github.com/davereid/drupal-gitlab-api-docs): list the pages you'd create and what each holds. It moves the text, and publishes `docs/` as a site at `https://project.pages.drupalcode.org/<name>/`.
- When a change adds developer-facing API to a project that already has `docs/`, document it there, not in the README, and add new pages to `docs/index.md`. If `docs/` or the page's folder has a `.nav.yml` with a `nav` list (the awesome-nav plugin, which `setup-docs` sets up), add the page there too: a page missing from a list without a `"*"` entry doesn't show in the sidebar. Also add or remove a page's entries in both when renaming or removing it. Put pages for setting the project up (installing, configuring, placing blocks) in a section called "Getting started", in a `getting-started` folder, with the main setup page as its `index.md`, titled "Getting started", so the section title opens it, as `setup-docs` does. When a project's docs call that section "Setting up", "Setup" or "Guides", offer to rename it.
- When a change adds, removes, or rewords a log message, or changes what's kept, update `docs/logs.md` if the project has one. The page shows how the project can be audited: each event logged, its severity, who and what the entry names, what isn't logged, and other records such as revisions. If the project has `docs/` but no `docs/logs.md`, offer to add it.
- In `docs/`, link to code with absolute URLs, since MkDocs' strict build fails on relative links outside `docs/`: the project's classes and files to GitLab (`https://git.drupalcode.org/project/<name>/-/blob/<default branch>/<path>`), and other projects' classes and methods to their published API docs when they have them (e.g. `https://project.pages.drupalcode.org/helper/api/EntityHelper/#getstate`), or to their code on GitLab when they don't.
- Link from the README to `docs/` pages with relative links (`docs/<page>.md`), so they work on GitLab, in a checkout and on every branch. In `README.html`, `readme2html.py --docs` points them at the docs site (or `--base` at GitLab, without one).


## README.html

`README.html` follows drupal.org's project page template: the introduction, then "Features", "Post-Installation", "Additional Requirements", "Recommended modules/libraries", and "Similar projects", as `<h3>` headings with the template's IDs (e.g. `module-project--features`), then anything else, such as Troubleshooting. Sections with nothing to say are left out. `readme2html.py` matches the README's sections by their headings (its `--help` lists them), and puts any other section under "Features" as an `<h4>` subsection.

It also leaves out the title, the table of contents, Maintainers (the project page lists them), a Documentation section and the Resources section's issue queue, docs and other sidebar links (the sidebar has them), sections left empty, an Installation section that only links to the standard steps (the project page shows how to install), and that project page link. Every heading gets an ID in the template's style (`module-project--<heading>`), and the README's in-page links go to them; links to sections that are left out become plain text.

The introduction's first 200 characters show when browsing projects, unless the project's summary field is set, so the README's opening paragraph (step 6) is the summary, and the summary field stays empty.


## Screenshots

- **Where they go:**
  - `project.png` at the project root: one image of the module's main feature, for the project page's images. drupal.org takes it as an upload, not from the repository, so keep it untracked like `README.html`, and offer to ignore it the same way (step 5).
  - `docs/images/<page>-<subject>.png`, committed: screenshots that `docs/` pages embed next to the text describing that screen, with alt text saying what it shows.
- **The site:** log in as a user with the role the docs are written for, with real-looking content (generic names such as "About us", never a client's), and the module configured as the screenshot needs. Log in before capturing: Drupal's one-time login link (`drush uli`) opens the user's account form, with their email address.
- **Taking them:** use a headless browser, such as Playwright, which the `drupal-demo-recorder` skill sets up for DDEV sites when it's installed. Use the narrowest viewport that still shows the subject without awkward wrapping, often about 1440 pixels wide: drupal.org shows project images scaled down, so text in a 1920-pixel screenshot is too small to read. Collapse the admin sidebar to make room (Claro's **Collapse sidebar** button), take focus off it so no focus ring shows, and crop the empty space below the subject. Scroll the subject into view and capture the viewport, not the full page, which overlaps fixed toolbars. Frame each crop on the subject's elements (their bounding boxes plus padding), not fixed coordinates, since a reload can change the scroll position, and use the same framing for every variant. After changing config between shots, such as a setting's before and after, clear caches (`drush cr`): rendered forms and pages can stay cached when the config has no cache tag on them. Move the mouse off the subject first. Shrink each PNG (`pngquant`, or ImageMagick without dithering) and look at it before saving: real content, nothing cut off, no error messages.
- **Recording what each shows:** list every image in `docs/images/` in `docs/images/screenshots.toml`, with the code it depends on and how to retake it, and add new images to it when taking them:
  ```toml
  ["index-layout-builder-form-actions-after.png"]
  url = "/node/1/layout"
  setup = "Claro as the default theme, layout_builder_form_actions on, a page with layout overrides."
  sources = ["src/Hook/LayoutBuilderHooks.php"]
  variants = { "gin" = "Gin as the admin theme.", "gin-dark" = "Gin as the admin theme, in dark mode." }
  ```
  `sources` are paths or git pathspecs, such as the form, template, CSS, JavaScript or hook that draws the screen. `variants` lists other images of the same screen, such as another theme or a theme's dark mode, each named with its suffix (`index-layout-builder-form-actions-after-gin-dark.png`) and saying how its setup differs: list a screen once with its variants, rather than repeating its `url` and `sources` for each one. Take a dark mode variant in every theme that has one. Exclude the file from the docs site with `exclude_docs: images/screenshots.toml` in `mkdocs.yml`.
- **Keeping them current:** run `python3 <this skill's directory>/scripts/check_screenshots.py` from the project root. It lists images that are missing, not in the manifest, or older than a commit or uncommitted change to their sources, with the commits. Retake what it lists, from each entry's `url` and `setup`, or say why one still matches (a change to a comment, for example). Retake `project.png` when it no longer shows the main feature as it looks now. Run `scripts/test_check_screenshots.py` after changing the script.
