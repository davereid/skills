---
name: publish-project
description: Publish a local Drupal module as a new drupal.org project, with CI and docs.
---

# Publish project

Takes a Drupal module that only exists locally and publishes it as a new drupal.org project: it checks the checkout is ready, gives the details for drupal.org's project form, pushes the first branch, and sees the first pipeline and docs site through. Drupal.org has no API for creating projects or editing project pages, so those steps end with text for the user to paste and a link to the form.

Never push without asking first.

The user may have saved answers in `~/.config/maintainer-skills/preferences.toml` (or under `$XDG_CONFIG_HOME`), a file other maintainer skills share. Values under `[projects."git.drupalcode.org/project/<name>"]` override the user's for this project. A value is applied without asking and listed in the report; a missing key or `"ask"` means ask as usual. The keys this skill uses:

- `drupalorg.docs.mkdocs` (step 1, from `setup-docs`): when `false`, don't list missing `docs/` and `mkdocs.yml`.
- `any.agents.commit_agents_md` (step 3, from `setup-checkout`): whether the first commit includes `AGENTS.md`.


## Steps

1. **Check the checkout is ready.** Find the project root (the directory with the main `*.info.yml`) and its machine name. List what's missing, and suggest the skill that adds it:
   - a `README.md` in drupal.org's template, whose opening paragraph (at most 200 characters) is the project's summary: `update-docs`;
   - a `.gitlab-ci.yml` that includes drupal.org's GitLab CI templates, tests, and checks that pass (phpcs, phpstan, phpunit): `setup-checkout`;
   - `docs/` and `mkdocs.yml`, if the project has developer documentation: `setup-docs`;
   - a `logo.png` for Project Browser, with its source in `logo_svg.txt`: `setup-checkout`'s logo step;
   - `core_version_requirement` and the CI jobs for the core versions it claims.
2. **Give the project details** for drupal.org's [new module form](https://www.drupal.org/node/add/project-module), as a list the user can copy from:
   - project type (module) and name;
   - short name: the machine name. Check it's free first: `https://www.drupal.org/api-d7/node.json?field_project_machine_name=<name>` should return an empty `list` (the project page itself can't tell, since drupal.org redirects missing projects rather than answering 404), and `git ls-remote git@git.drupal.org:project/<name>.git` should fail;
   - up to three [module categories](https://www.drupal.org/docs/develop/managing-a-drupalorg-theme-module-or-distribution-project/maintainership/module-categories);
   - summary: leave it empty, so drupal.org shows the README's opening paragraph instead;
   - maintenance and development status, which are Project Browser filters;
   - the description: `README.html` from `update-docs` (its `readme2html.py`), and the command to copy it (`pbcopy < README.html` on macOS, `xclip -selection clipboard < README.html` on Linux).

   Ask the user to create the project and send its URL.
3. **First push.** Add the remote, `git remote add origin git@git.drupal.org:project/<name>.git`, and check `git ls-remote origin` prints nothing. List what the first commit will hold (`git status --short --untracked-files=all`): it must leave out the local site (`web/`, `vendor/`, `.ddev/`), `composer.lock`, the generated `README.html`, generated docs, and personal notes. Give the commit and `git push -u origin <branch>` commands for the default branch, and ask before running them. Name it `<major>.x` (`1.x`), not `1.0.x`, as drupal.org's [release naming conventions](https://www.drupal.org/docs/develop/git/git-for-drupal-project-maintainers/release-naming-conventions) recommend: check `git branch --show-current` before the first commit, since `git init` and older habits give other names, and drupal.org can't delete a branch once it has a dev release.
4. **Watch the first pipeline** on git.drupalcode.org until it ends, e.g. with `glab api --hostname git.drupalcode.org "projects/project%2F<name>/pipelines?ref=<branch>&per_page=1"` (`glab api` has no `--jq`: pipe its JSON to a script), then list the jobs that failed and read their logs (`.../jobs/<id>/trace`). Failures that are common on a first run:
   - CSpell words, including URL-encoded paths in tests, such as `group%2Fmodule`: build those with `rawurlencode()`, or add real words to the project's `_CSPELL_DICTIONARY`;
   - "composer (next major)", when a dependency doesn't allow the next core major in its `core_version_requirement`.
5. **Publish the docs**, if the project has them. After the first `pages` job passes, ask the user to turn off _Deploy > Pages > Domains & settings > Use unique domain_ (the setting only appears after the first deployment). The change takes effect when the site is next published, so run the `pages` job again (`glab api --hostname git.drupalcode.org -X POST "projects/project%2F<name>/jobs/<id>/retry"`), then check `https://project.pages.drupalcode.org/<name>/` answers 200 rather than redirecting.
6. **Releases for dependents.** If other new projects will require this one, Composer can only install it from drupal.org once it has a release; a development release (such as `1.x-dev`) counts. Ask the user to create one before the dependents' first pipelines.
7. **Issues.** Projects created on GitLab work items number their issues from 1, and have no version label until drupal.org creates one with the first release: file early issues without it, and add it later.
8. **Replacing an old project.** If the new project replaces one, mark the old package abandoned in its `composer.json` (`"abandoned": "drupal/<new name>"`), and ask the user to set the old project page to deprecated, pointing to the new project. Whether drupal.org's Composer repository passes `abandoned` on to Composer hasn't been checked, so don't promise it. Once the new project has a release, the user can ask drupal.org's site moderators to unpublish the old one.
9. **Report** the project's URL, the pushed commit, the pipeline's result, the docs site's URL, and what's left for the user, such as pasting the project page or creating a release.
