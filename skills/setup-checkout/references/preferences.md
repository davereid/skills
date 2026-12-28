# Preferences

The choices `setup-checkout` makes for a project, which the user can set once instead of answering every time. Answers are saved in `~/.config/maintainer-skills/preferences.toml` (or under `$XDG_CONFIG_HOME`), a file other maintainer skills share:

- `scripts/prefs.py get github.repo.allow_rebase_merge` prints the value, or `unset`. `scripts/prefs.py show` prints the whole file, and `scripts/prefs.py path` its path. Reading the file needs Python 3.11 or later.
- To save an answer, edit the file: the key `github.repo.allow_rebase_merge` is `allow_rebase_merge = true` under a `[github.repo]` table. Keep the file's comments, and create it if it doesn't exist. Then run `scripts/prefs.py show` to check it still parses.
- An answer for one project goes under that project's table, e.g. `[projects."github.com/owner/repo".github.repo]`.


## How to ask

Before comparing the project with a group below, read each of its keys:

- **A value:** use it without asking. List the values used in the report ("From your preferences: merge trains off, …"), so the user can see them and change them.
- **`ask`:** ask every time, with the recommended option first. Don't save the answer.
- **`unset`:** ask, with the recommended option first. Then offer to save the answers as preferences, for all the questions at once.

Read each key for the project being set up: `scripts/prefs.py --project <id> get <key>` returns the project's own value if it has one, and the user's otherwise. The project's id is its repository's host and path, from `git remote get-url origin`: `github.com/<owner>/<repo>` or `git.drupalcode.org/project/<name>`. When asking, offer to save each answer for all projects or for this project only. Saving for this project only is how a project opts out of something the user otherwise wants, such as ADRs or weekly schedules.

Ask a group's questions together, in one prompt where the agent has an interactive question tool (most take up to four questions at a time), rather than one at a time. Each question names the setting and what it changes, so it can be answered without reading this file. The audit scripts read the same keys, so save the answers before running them; an answer that wasn't saved has to be applied by hand when reading the script's output.


## Review and CODEOWNERS

Ask these together, since they depend on each other. Before saving, check the combination: when code owners must approve, the authors can't approve their own changes, and the project has one maintainer, nothing can be merged. Point this out and suggest turning self-approval (or the admin bypass) on.

| Key | Question | Options (recommended first) |
|---|---|---|
| `gitlab.codeowners.enabled` | Use a `CODEOWNERS` file in GitLab projects? | `false`: only maintainers can merge, so the merge is the review. `true`: GitLab requests reviews from the owners. |
| `github.codeowners.enabled` | Use a `.github/CODEOWNERS` file naming you in GitHub repositories? | `true`: needed for code owner review. `false` |
| `github.ruleset_pull_request.require_code_owner_review` | Must a code owner approve each PR? | Follows `github.codeowners.enabled` when unset. |
| `gitlab.approvals.merge_requests_author_approval` | Can authors approve their own merge requests? | `true`: a maintainer can approve the merge requests they opened. `false` |
| `github.ruleset_main.admin_bypass` | Can repository admins merge their own PRs without the required review? GitHub never counts an author's approval of their own PR, so this is how a sole code owner merges. | `true`: admins may bypass, only when merging a PR. `false` |
| `github.ruleset_pull_request.required_approving_review_count` | How many approvals must a PR have? | `1`, `0`, `2` |
| `github.ruleset_pull_request.dismiss_stale_reviews_on_push` | Dismiss approvals when new commits are pushed? | `false`. Recommend `true` in client projects. |
| `github.ruleset_pull_request.require_last_push_approval` | Must someone other than the last pusher approve? | `false`. Recommend `true` in client projects. |


## Titles and branches

| Key | Question | Options (recommended first) |
|---|---|---|
| `any.titles.conventional_commits` | Write PR and MR titles (and so the squash commits) as [Conventional Commits](https://www.conventionalcommits.org/)? Prose-only: when `true`, the project's `AGENTS.md` gets a section saying so, as `best-practices.md` describes. | `true`, `false` |
| `gitlab.project.merge_request_title_regex` | Enforce the title format in GitLab's settings? | The Conventional Commits regex in `scripts/drupalorg-audit.py`, or none (`""`). Ask only when `any.titles.conventional_commits` is `true`. |
| `github.title_check.enabled` | Enforce the title format on GitHub with a workflow and a required check? | `true`, `false`. Ask only when `any.titles.conventional_commits` is `true`. |
| `github.title_check.workflow` and `job` | Which workflow file and job check titles? The job's name is the required check's name. | `conventional-commits.yml` and `PR title`, or the user's own. |
| `any.branches.pattern` | How should branches be named? Prose-only. | `<type>/<issue>-<short-description>` with the title's Conventional Commits type, or none. drupal.org issue forks keep `<issue>-<slug>`. |


## Merging

| Key | Question | Options (recommended first) |
|---|---|---|
| `gitlab.project.merge_trains_enabled` | Turn on merge trains in GitLab projects? | `false`: a train reruns the whole pipeline before each merge, which only helps when several are merged at once. `true` |
| `gitlab.project.only_allow_merge_if_all_discussions_are_resolved` | Block merging while threads are unresolved? | `true`, `false` |
| `github.repo.allow_squash_merge`, `allow_merge_commit`, `allow_rebase_merge` | Which merge methods should GitHub allow? | Squash only (`true`, `false`, `false`), rebase only, or several. Keep `github.ruleset_pull_request.allowed_merge_methods` the same (e.g. `["squash"]`). |
| `github.repo.delete_branch_on_merge` | Delete branches after merging? | `true`, `false` |
| `github.release_branches.enabled` and `pattern` | Prepare for release branches before the first one exists? The `main` ruleset covers the pattern, and a `release-branches` ruleset lets only admins create one. | `true` and `[0-9]*.x`. Not `*.x`, which also matches release-please's `release-please--branches--1.x`. `false` |
| `github.required_checks.strict_required_status_checks_policy` | Must branches be up to date before merging? | `false`: auto-merge never updates a branch, so PRs would wait for a manual update. `true` |


## Scheduled tests

| Key | Question | Options (recommended first) |
|---|---|---|
| `gitlab.schedule.enabled` | Test each supported branch on a weekly schedule? | `true`, `false` |
| `gitlab.schedule.window_start` and `window_hours` | When should the weekly tests run? | Sunday 22:00 for 8 hours (`[0, 22]` and `8`; the first number is the cron weekday), so failures are waiting at the start of the work week. |
| `gitlab.schedule.cron_timezone` | Which timezone should schedules use? | The user's timezone, e.g. `America/Chicago`. |


## drupal.org CI

`scripts/drupalorg-audit.py` checks `composer_auth`. The others are prose-only: no script reads them. Compare `.gitlab-ci.yml` with them as `best-practices.md`'s CI section says.

| Key | Question | Options (recommended first) |
|---|---|---|
| `drupalorg.ci.test_other_versions` | Which other core and PHP versions should CI test? | `["previous_minor", "next_minor", "next_major", "max_php"]`, plus `previous_major` when `core_version_requirement` allows it. Each sets `OPT_IN_TEST_<NAME>: 1` and `_AUTORUN_<NAME>: 'all'`. |
| `drupalorg.ci.composer_auth` | Give `composer` jobs a GitHub token, so they don't hit GitHub's anonymous rate limit? | `true`: a `COMPOSER_AUTH` CI/CD variable, as `best-practices.md`'s CI section describes. `false` |
| `drupalorg.ci.composer_auth_token_env` | Which environment variable holds the GitHub token for `COMPOSER_AUTH`? Prose-only. | Its name, e.g. `COMPOSER_AUTH_GITHUB_TOKEN`, so the skill can give a command that copies the value without printing the token; or `""` to describe the value only. |
| `drupalorg.ci.cspell_dictionary` | Where should project words for spell checking go? | `.cspell-project-words.txt`, the CI template's default, which needs no `_CSPELL_DICTIONARY`; or inline in `_CSPELL_WORDS` (`""`). |


## GitHub Actions and dependencies

| Key | Question | Options (recommended first) |
|---|---|---|
| `github.actions.sha_pinning_required` | Require actions to be pinned to full commit SHAs? | `true`, `false` |
| `github.workflow.default_workflow_permissions` | Default permission of the workflow token? | `read`, `write` |
| `github.fork_pr.approval_policy` | Which fork PRs need approval before workflows run? | `first_time_contributors_new_to_github`, `first_time_contributors`, `all_external_contributors` |
| `github.dependencies.bot` | Which tool should update dependencies? Prose-only: compare as `best-practices.md` says. | `renovate`, `dependabot`, `none` |


## Packages

Prose-only: compare `.gitattributes` with it as `best-practices.md`'s Composer section says.

| Key | Question | Options (recommended first) |
|---|---|---|
| `any.package.export_ignore` | Which paths should every release package leave out (`export-ignore`), when the project has them? Each project adds its own, such as large screenshots. | `["/.cspell-project-words.txt", "/.ddev", "/.deprecation-ignore.txt", "/.github", "/.gitlab-ci.yml", "/.travis.yml", "/.tugboat", "/docs/images", "/mkdocs.yml", "/phpcs.xml.dist", "/phpstan-baseline.neon", "/phpstan.neon", "/renovate.json"]`, or `[]`. Contributor docs such as `AGENTS.md` stay in. |


## Local setup

Prose-only.

| Key | Question | Options (recommended first) |
|---|---|---|
| `any.checkout.directory` | Where should checkouts go? | A pattern such as `~/code/drupal-<name>`. Unset: ask, suggesting a name like the neighboring checkouts. |
| `any.ddev.addons` | Which extra DDEV add-ons should every checkout get? | A list, e.g. `["ddev/ddev-xhgui"]`, or `[]`. |
| `any.agents.commit_agents_md` | Commit a new `AGENTS.md` for every contributor, or keep it untracked? | `commit`, `untracked`, `ask` |
