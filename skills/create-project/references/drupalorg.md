# drupal.org

For Drupal modules and themes published on drupal.org.

## Conventions to read

Drupal's coding standards and the user's conventions for Drupal code and for drupal.org projects, plus `setup-checkout`'s `references/best-practices.md`, which lists what each starting file should hold.

## Existing projects

- Drupal core's own modules and APIs: core may already do the job, or provide the API a module would wrap.
- drupal.org's project search for [modules](https://www.drupal.org/project/project_module) or [themes](https://www.drupal.org/project/project_theme), and a web search limited to `drupal.org`. drupal.org's pages can answer with a short bot check instead of results, so a search page of a few kilobytes with no results doesn't mean there are none.
- The "Similar projects" section of each match's project page, which often lists more.
- For each match, its usage count, latest release, supported core versions and maintenance status are on its project page. Clone its code from `https://git.drupalcode.org/project/<name>.git`.
- Issues go in the project's issue queue: on GitLab work items (`https://git.drupalcode.org/project/<name>/-/work_items`), or drupal.org's own queue (`https://www.drupal.org/project/issues/<name>`) for projects not moved yet. Search it first for an issue that already proposes the change.

## Name

The machine name (short name) uses lowercase letters, numbers and underscores. Check it's free:

- `https://www.drupal.org/api-d7/node.json?field_project_machine_name=<name>` returns an empty `list`. The project page itself can't tell: drupal.org redirects missing projects rather than answering 404.
- `git ls-remote git@git.drupal.org:project/<name>.git` fails.

## Branch

`<major>.x` (`1.x`), not `1.0.x`, following drupal.org's [release naming conventions](https://www.drupal.org/docs/develop/git/git-for-drupal-project-maintainers/release-naming-conventions). Get it right before the first push: drupal.org can't delete a branch once it has a development release. Protect it with a `<major>.*` rule, which also covers a `<major>.<minor>.x` bug-fix branch later.

## Starting files

- `<name>.info.yml`: `core_version_requirement` set to the lowest core the project and its dependencies support (a dependency that requires Drupal 11.3 sets the floor), and its dependencies as `project:module`.
- `composer.json`: `drupal/<name>`, type and license; dependencies in `require` only when a version is needed, and in `require-dev` for CI, which ignores `.info.yml`.
- `.gitlab-ci.yml`, from drupal.org's [current template](https://git.drupalcode.org/project/gitlab_templates/-/raw/default-ref/gitlab-ci/template.gitlab-ci.yml), testing only the core versions the project supports, plus the other versions in the `drupalorg.ci.test_other_versions` preference.
- `phpstan.neon`, and a spelling dictionary if the project needs one, where the `drupalorg.ci.cspell_dictionary` preference says.
- `README.md`, following drupal.org's [README template](https://www.drupal.org/docs/develop/managing-a-drupalorg-theme-module-or-distribution-project/documenting-your-project/readmemd-template).
- `AGENTS.md`, with the project's architecture and how to run its checks.

## Setup and publishing

Set up the checkout with `setup-checkout`, which works on a local repository with no remote yet. Publish it with `publish-project` once its first code works.
