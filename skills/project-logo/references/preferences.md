# Preferences

The choices `project-logo` makes, which the user can set once instead of answering every time, such as a color scheme shared by all their projects' logos. Answers are saved in `~/.config/maintainer-skills/preferences.toml` (or under `$XDG_CONFIG_HOME`), a file other maintainer skills share:

- `scripts/prefs.py --project <id> get any.branding` prints the project's values if it has them, the user's otherwise, or `unset`. The project's id is its repository's host and path, from `git remote get-url origin` (`github.com/<owner>/<repo>`, `git.drupalcode.org/project/<name>`). `scripts/prefs.py path` prints the file's path. Reading it needs Python 3.11 or later.
- To save an answer, edit the file, keeping its comments, and create it if it doesn't exist: `background = "#553c9a"` under `[any.branding]` for all projects, or under `[projects."<id>".any.branding]` for this project only. Then run `scripts/prefs.py show` to check it still parses.


## How to ask

- **A value:** use it without asking, and say so when showing the first board ("From your preferences: purple background, white symbol, yellow accents"), so it can be changed.
- **`ask`:** ask every time, with the recommended option first. Don't save the answer.
- **`unset`:** draw the first round with the recommended options, then offer to save what the user picked for all projects or for this project only.

A project with a brand of its own, such as a client's, keeps its colors: offer a per-project override instead of applying the user's.


## Keys

| Key | Question | Options (recommended first) |
|---|---|---|
| `any.branding.background` | The background color of every logo. | Unset: a color chosen per idea. A hex color, such as `"#553c9a"`. |
| `any.branding.symbol` | The main color of the symbol. | Unset: chosen per idea. A hex color, such as `"#ffffff"`. |
| `any.branding.accent` | One color for accents in the symbol. | Unset: chosen per idea. A hex color, such as `"#f2b632"`. |
| `any.logo.first_round_ideas` | How many ideas to draw in the first round (step 2). | `3`, or another number from 2 to 9 |

Check each color pair has enough contrast to read at 32 px (a contrast ratio of 3:1 or more, computed with code) before using or saving it.
