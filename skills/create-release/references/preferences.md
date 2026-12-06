# Preferences

The choices `create-release` makes, which the user can set once instead of answering every time. Answers are saved in `~/.config/maintainer-skills/preferences.toml` (or under `$XDG_CONFIG_HOME`), a file other maintainer skills share:

- `scripts/prefs.py --project <id> get drupalorg.release.first_tag` prints the project's value if it has one, the user's otherwise, or `unset`. The project's id is `git.drupalcode.org/project/<name>`. `scripts/prefs.py path` prints the file's path. Reading it needs Python 3.11 or later.
- To save an answer, edit the file, keeping its comments, and create it if it doesn't exist: `first_tag = "alpha1"` under `[drupalorg.release]` for all projects, or under `[projects."<id>".drupalorg.release]` for this project only. Then run `scripts/prefs.py show` to check it still parses.


## How to ask

- **A value:** use it without asking, and say so where the step happens ("From your preferences: skipping change records"), so it can be changed.
- **`ask`:** ask every time, with the recommended option first. Don't save the answer.
- **`unset`:** ask when the step comes up, with the recommended option first, then offer to save the answer for all projects or for this project only.

A preference only replaces a question or a step's default. It never skips a check that stops the release (a failed pipeline, breaking changes on the branch) or the confirmations before pushing and before writes on drupal.org.


## Keys

All under `drupalorg.release`.

| Key | Question | Options (recommended first) |
|---|---|---|
| `release_with_allowed_failures` | The pipeline passed, but jobs allowed to fail failed (step 3). Release anyway? | `ask`: decide from the failures each time. `true`, `false` (stop). |
| `first_tag` | The branch has no tag yet (step 4). Start with a pre-release or a stable release? | `ask`, `alpha1` (`<major>.0.0-alpha1`), `stable` (`<major>.0.0`) |
| `update_docs` | Run `update-docs` before tagging (step 5)? | `true`, `false` |
| `change_records` | Check the project's change records for drafts and missing ones (step 8)? | `true`, `false` |
| `notify_dependents` | Look for dependent projects to notify (step 9)? Releases that only fix bugs skip this either way. | `true`, `false`, `ask` |
| `milestones` | Move open items to the next release and close the release's milestone or plan issue (step 12)? Each change still asks first. | `true`, `false` |
