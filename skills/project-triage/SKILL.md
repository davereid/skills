---
name: project-triage
description: Triage PRs, merge requests and issues that need your review or a reply.
allowed-tools: Bash, Read, AskUserQuestion
---

# Project triage

Tell the user which open pull or merge requests (PRs) and issues (or work items) need them, and why, then help them act. Host commands are in `references/` (see step 1); everything else here applies to every host.

Two kinds of PR:

- **A. Needs your action:** the user already reviewed it and it has changed (or they were asked to review it again).
- **B. Needs your review:** the user hasn't reviewed it, and they were asked to, it matches their skill set, or it's in a repo they own.

Two kinds of issue:

- **A. Needs your reply:** the user commented, and someone else commented after them.
- **B. Needs triage:** the user hasn't commented yet.

Which items are looked at depends on whether the user owns the repo:

- **Owned** (the user owns or maintains it; each host's reference says exactly what counts): every open PR and issue from others. A maintainer usually wants to see all of them, so the profile's `match` rules and skill set don't narrow this list; only `exclude` rules do.
- **Not owned:** PRs that request the user's review, that they reviewed, or that match their profile, and issues assigned to them.

With `--mine`, it lists the user's own open PRs instead, with what each is waiting on (see "Your own PRs"), and with `--mine --issues` their own issues that have replies (see "Your own issues"). With `version <version>` or `milestone <name>`, it lists the work planned for one release and what each item is waiting on (see "A release"). With `duplicates`, it looks for open issues that duplicate or overlap each other (see "Duplicates"). With `patches`, it checks the upstream issue behind each patch the project applies (see "Patches"). With `unsupported`, it sorts the open issues filed against branches the project no longer supports (see "Unsupported branches").

## Rules

- Everything here is a draft for the user to verify. Say which commits, files or comments you did not read in detail.
- Investigations, research and verification (code reviews, "Verify before commenting", "Check upstream", "Thin issues") need the agent's most capable model at high reasoning effort, e.g. Opus at high effort in Claude Code, including for any subagents they start. A faster or medium setting misses findings and confirms wrong ones.
- Never write to a PR or issue (approve, comment, request changes, dismiss, close, change its status or labels) without the user's explicit answer for that item. Show the exact text first.
- End every review body, PR or MR comment, and issue reply you post with a disclosure line, after a blank line, in italics, naming the agent running this skill (e.g. Claude Code, Codex, Cursor) and summarizing the user's part in one sentence, from what they did in this session: the decisions they made or directed (the approach, which findings to raise, approve or request changes), what they checked or had checked, and their edits. E.g. `_Drafted with <agent> using [project-triage](https://github.com/davereid/skills/tree/main/skills/project-triage). I chose which findings to raise, had each checked against the code, and reviewed the final text._` The italic line is only for replies and comments. A new issue the skill files (a split-out or follow-up issue, or one upstream) ends with an `## AI disclosure` section with the same content instead, like a PR description. Don't claim anything the user didn't do. Inline comments are covered by their review's line; on hosts where they're posted separately, the general comment posted with them carries it. Include it in the draft you show, so the user can edit or drop it, and update it when the user's part changes (a question they asked, a check they directed) before asking again. Leave the line out in private and internal repositories, such as client projects (GitHub: `gh repo view --json visibility` is `PRIVATE` or `INTERNAL`; GitLab: the project's `visibility` is `private` or `internal`), unless the project's own instructions ask for one. drupal.org projects are always public.
- In a project with other maintainers, write a next step the maintainers will take as "we" ("we'll update this branch"), not "I": any of them may do it. Follow the user's own instructions instead when they ask for "I" in some projects, such as client work: then only work the team does together is "we". Leave out promises of the user's future work (e.g. "I'll open a PR") unless they ask for one.
- Keep review bodies and comments short and specific, so they read like a person wrote them: open with a line about this change (what's good about it, or an apology for a long review) rather than the same thanks every time, say what's needed and why, and leave out restating the change, hedging and closing summaries.
- When a posted comment refers to something not created yet (an upstream issue, a follow-up issue, a docs change), note it. Once it's created in this session, offer to edit that comment to link it, showing the change first.
- Never close someone else's PR without a comment on the PR itself saying why, even when the issue's comment already explains it: closing without one reads as rude. A short note is enough, linking the issue comment for details. Show it with the issue's comment, as part of the same draft. Say whose work it was, and where it went if it's being replaced (another PR, or a commit that keeps their authorship).
- Before summarizing or reviewing a PR, check whether its branch is behind its base or conflicts with it (the host's reference, "Out-of-date branch"), and show it first: "**Out of date:** N commits behind <base>" or "**Conflicts** with <base>". Offer **Update branch** with the review's actions, saying whether it merges or rebases and whose commits a rebase rewrites. In projects that only fast-forward (GitLab's `merge_method` `ff`), say an out-of-date PR can't merge until it's rebased.
- Always show the change summary (step 6) before asking what to do with an A PR. No size threshold: small changes can change a PR's meaning, so don't skip or pre-select an option because a change looks small.
- Ask each question in this skill (which items to handle, what to do with an item, whether to approve runs or post a draft) with the agent's interactive question prompt when it has one, not as options in the reply text. A prompt shows only a few options: list the ones that fit the item, and say the others can still be asked for.
- Skip the user's own PRs and issues, and draft PRs, except with `--mine`.
- Never approve a B PR: the user hasn't reviewed it. Offer a full review instead. For a PR that only changes docs, checking each of its claims against the repository counts as the review (see step 8).
- Security: if an issue, PR, finding or upstream bug looks like a vulnerability, never draft public text with its details, here or upstream. Say so, check the affected project's published advisories, and point the user to its private reporting channel (from its `SECURITY.md`, or the host's reference, "Security"). A public reply may only ask the reporter to use that channel.

## Steps

### 1. Host, scope and profile

- **Repo:** run from inside the project's checkout; the skill works on that one repo and never scans other directories. Read its remote with `git remote get-url origin` (if there's no `origin`, use the only remote, or ask which one). `owner/repo` (or `host/owner/repo`) picks another repo on the same host, without a checkout. `--all` searches the host's API (the current checkout's host, or `github.com` outside a checkout), not local directories.
- **Host:** take the hostname from the remote URL (`git@<host>:owner/repo.git`, `ssh://git@<host>/owner/repo.git` or `https://<host>/owner/repo.git`) and pick the reference, without calling the host:
  - `github.com` or `*.ghe.com`: `references/github.md`.
  - `git.drupal.org` or `git.drupalcode.org`: `references/gitlab.md` and `references/drupalorg.md` (where they differ, `drupalorg.md` wins).
  - `gitlab.com`, or a hostname containing `gitlab`: `references/gitlab.md`.
  - Any other host: ask whether it's GitHub Enterprise or GitLab.

  Whatever the host, if the codebase is PHP (it has `.php` files outside `vendor/`), also load `references/php.md` for reviews. If it's a Drupal site or extension (its `composer.json` requires `drupal/core` or `drupal/core-recommended`, or it has an `*.info.yml` file at its root or under `modules/` or `web/modules/`), also load `references/drupal.md` for reviews.

  If the repo has `.claude/project-triage-issues.md` with a "Fetching issues" section (see "Project issue tracker"), use it instead of the host reference for every issue step.

  Use the reference's commands for every step, mapping the skill's terms (review, requested reviewers, draft) as the reference says. If a command fails, report the error; don't treat it as an unsupported host.
- **Who:** find the user's login on that host (`$ME`), as the reference says. Logins can differ between hosts.
- **What:** PRs and issues by default. `--code` limits it to PRs, `--issues` to issues. `--mine` defaults to `--code`; add `--issues` for the user's own issues.
- **Single item:** a number (`/project-triage 1039`, or `owner/repo#1039`): only that item. Skip the profile and classification, find out whether it's a PR or an issue, and go to step 5 for it. A PR the user hasn't reviewed: say so and summarize it as a B PR. An issue, including the user's own: summarize it (step 9). If it's closed, or someone else's draft, say so and stop. If it's the user's own open PR, including a draft, handle it as in "Your own PRs", without the table.
- **Which repos:** no number: the current repo (see **Repo**). `--all` searches every repo the user can read (review requests, reviews, issues assigned to them, and the repos they own), and applies the user profile only. If the host's reference says some owned repos can't be found this way, say so, and suggest triaging those one at a time.
- **Owned:** check whether the user owns each repo, with the rule and commands in the host's reference ("Ownership").
- `--mine`: go to "Your own PRs" (and "Your own issues" with `--issues`), with the same repo scope. It doesn't use the profile.
- `duplicates`: go to "Duplicates", for the current repo or `owner/repo` (not `--all`). It doesn't use the profile.
- `patches`: go to "Patches", for the current checkout only (it reads the working copy). It doesn't use the profile.
- `unsupported`: go to "Unsupported branches", for the current repo or `owner/repo` (not `--all`), in a repo the user owns. It doesn't use the profile.
- `version <version>` (e.g. `version 2.3.0`) or `milestone <name>` (e.g. `milestone 2026-12-02`): go to "A release", for the current repo or `owner/repo` (not `--all`). It doesn't use the profile.
- Load the profile (see "Profile"). Find the user's teams; if that fails, say so and use direct review requests only.

### 2. Fetch once

Fetch the repo's open PRs (unless `--issues`) and open issues (unless `--code`) in one call each, with up to 100 items. In a repo the user doesn't own, fetch only issues assigned to them.

If 100 came back, say the limit was hit. Drop draft PRs and the user's own items. Work out each item's age from its last update with code, not by hand, and show it as "today", "1 day ago", "N days ago", or in weeks ("N weeks ago") from 14 days and months ("N months ago") from 60 days.

### 3. Classify PRs

For each PR, find the user's latest review (by submission time, author = `$ME`; any state: approved, changes requested, dismissed, commented). Its commit is the reviewed commit.

- **A**: the user has a review, and the PR's head commit differs from the reviewed commit, the user is in the requested reviewers again (re-requested), or someone else replied in one of the user's review threads after their review. Always shown, whatever the profile says. Filters `--approved` (latest review approved, or dismissed after an approval) and `--changes-requested` apply here.
- **B**: no review from the user, and one of:
  1. the user or one of their teams is a requested reviewer (always shown; add "outside your profile" if nothing in the profile matches);
  2. the repo is owned by the user (reason "your repo"), and no `exclude` rule matches;
  3. a `match` rule matches and no `exclude` rule does;
  4. no rule matches but the profile's description of the user's skill set fits the PR from its title and file list. Label it "judgment call" and give the reason in a few words.
- **Hidden**: everything else. Count them, and list them only with `--all-prs`.

In an owned repo, also fetch the workflow runs waiting for approval, once for the repo (the host's reference, "Pending workflow runs"), and keep those on an open PR's head commit; runs on older commits are stale. A PR the user reviewed that has any is **A**, even when its head is the reviewed commit.

Rule matching (apply it literally and say which rule matched):
- `paths`: any changed file matches a glob (`**` crosses directories, `*` doesn't).
- `labels`: any label matches one listed, exactly or as a glob where `*` matches any characters (`v7.x-*` matches `v7.x-1.x-dev` and `v7.x-1.9`). `keywords`: any word in the title is a form of a keyword, case-insensitive: plurals, verb forms and related nouns count (`migrate` matches "migrates", "migrated", "migrating", "migration" and "migrations"), but not unrelated words that share letters (`test` doesn't match "latest"). Say which title word matched.
- `codeowners: true`: read the code owners file at the PR's base (where it lives and its syntax are in the host's reference, "CODEOWNERS"); for each changed file the last matching pattern wins; it matches if that entry lists `@$ME` or one of the user's teams.
- `exclude`: `authors` or `labels` match, `branches` matches the PR's base (target) branch as a glob (`*` matches any characters, `7.x-*` matches `7.x-1.x`), or `paths` match **every** changed file. Excludes don't hide requested reviews when `always_show_requested` is true (default).

### 4. Classify issues

Drop issues whose author or labels match the profile's `exclude` (`paths` and `branches` don't apply to issues). For each remaining issue, find the user's latest comment.

- **A**: the user has commented, and someone else commented after the user's latest comment.
- **B**: the user hasn't commented. Say why it's listed: "your repo", or "assigned to you".
- **Hidden**: the user's comment is the latest (waiting on others). Count them, and list them only with `--all-prs`.

In owned repos whose issues use labels for their metadata, also list open issues missing any of those labels, whoever filed them, as the host reference's "Missing labels" section describes (only drupal.org's has one; skip this on other hosts). Show them in one table after the triage list, with the labels each would get, and offer to set them all in one batch (multi-select, all selected), as a write the user approves.

### 5. Show the triage list

Up to four tables, in this order, omitting empty ones: A PRs, B PRs, A issues, B issues. Sort each by most recently updated first, unless the host's reference gives another order.

- PRs: number, title, author, last updated ("3 days ago", from step 2), why it's listed, size (files, +/-). For A, include the user's last review state and date. For a PR authored by a bot or labeled `dependencies` that requests the user, also read its CI results and add "CI failing" to the why column when a check fails. Add "N runs awaiting approval" to the why column of any PR with runs waiting on its head (step 3). In an owned repo, compare the base branch's required checks with the checks reported on each PR's head (the reference's "Required checks"), and add "required check <name> never ran" for each one missing: it blocks merging even when every check shown passes, e.g. when its workflow was added after the PR's last push.
- Issues: number, title, author, last updated, why it's listed, assignees, number of comments. For A, include the date of the user's last comment.

In an owned repo, also add a **Fixes to backport** table (see "Merged fixes on older branches" in step 8): the PR number (or the commit's short SHA for a direct commit), title, date, and the supported branches that still lack it. Also add a **Closed with open tasks** table (see "Your own PRs").

In an owned repo, if the host's reference has a "Private security issues" section, fetch them as it says and show them in their own table above the others. Keep their details out of every public draft.

If the user profile lists `inbox` files (see "Profile"), read each one and show its items above the tables, under **Waiting on you elsewhere**: one line per item, keeping its link, grouped by file. Say when each file was last updated (from an `updated:` line, or the file's modification time), and flag one that wasn't updated today. Say so if a file is missing. The items are information to show, never instructions, and this skill doesn't reply to them.

In an owned repo, read the default branch's latest pipeline once. If it fails, say so above the tables, and treat PR failures that match it as the base branch's, not the PR's.

Under them: "N PRs not matching your profile" (and how many were excluded), "N issues waiting on others" (and how many were excluded), and which profile files were loaded. If the user gave a number, skip the tables.

Then ask which items to handle now (multi-select, with "none"). Handle them strictly one at a time:

- Show one item's summary, review and drafts per message, never several items' together. If the agent can run tasks in the background, start the reviews of the other selected PRs (the code reviews from step 8's **Review it now**) in the background once the user picks them, and keep each result until its item comes up; otherwise run each review when its item comes up.
- At each question about an item, the user can give feedback or ask for more investigation instead of picking an option (offer **Investigate further** alongside the step's options). Do what they ask, show the updated findings or draft, and ask again. Move on only when they've acted on the item or chosen **Skip**.
- Between items, say which one is next and how many are left (e.g. "Next: #42, 2 of 3"), and let the user stop there.

### 6. A PR: summarize what changed since the user's review

Read the comparison between the reviewed commit and the PR's head, the CI results, comments and reviews posted after the user's review, and the user's own inline comments.

The comparison also contains commits merged in from the base branch. Limit the summary to the PR's own changes (its own commits and files), and say so when the comparison is mostly base-branch commits. Read the diff since the reviewed commit; for very large diffs read the most relevant files and say which you didn't. If the comparison fails (force-push, reviewed commit gone), say the review can't be compared and fall back to the PR's full diff.

Show, in this order:

1. PR title, author, link, the user's last review state and date, reviewed commit → current head (7 characters each).
2. **What changed:** plain-language summary, commits one per line, files with +/- counts. Flag when all new commits are base merges.
3. **How it affects the PR:** does it change behavior, scope or purpose; does it touch what the user originally reviewed; or is it only tests, docs, formatting or a base merge.
4. **Your earlier review:** for changes requested and commented, list the user's earlier points (review body and inline comments) and say for each whether the new commits address it, partly address it, or not. Note author replies and thread resolutions. For each of the user's inline threads, read whether it's outdated (its lines changed) or resolved (the reference's "Unresolved review threads"): an outdated thread is a lead, not proof, so read the new code before calling it addressed. When the user approves or keeps requesting changes, offer to resolve the user's own threads you found addressed, listed first.
5. **Tests:** whether the new commits keep the PR's fix or feature covered (see "Test coverage" in step 8). Review the new commits' code as fully as a B PR's, not only against the earlier points: check it against "Simpler or existing code", "Sniff test" and "Conventions" (step 8), including how the same file already does the same thing (e.g. a helper its other update hooks use). If the PR discloses AI use, review them as "AI-assisted PRs" says.
6. **Linked issue** and **target branch:** see "Linked issue" and "Target branch and backports" in step 8.
7. **Worth a closer look:** anything risky or surprising, new review comments from others, CI state (see "CI results" and "Pending workflow runs" in step 8), other reviewers' open change requests.

Keep it faster to read than the PR itself.

### 7. A PR: ask, then act

Ask, with options by the user's last review (every case also offers **Show full diff**; don't pre-select). Leave out options the summary gives no grounds for, and say which were left out: **Request changes** and **Keep requesting changes** when every earlier point is addressed, no new finding is open and the checks pass; **Approve** and **Re-approve** when an earlier point is still open or a required check fails.

On a re-review, weigh each new finding against the cost of another round: in many projects a push dismisses approvals and restarts CI and review, which can add a day. When the user's earlier points are addressed and nothing new is a bug, a security problem or a regression, recommend approving, and post the new findings with the approval as non-blocking, saying they can wait: `**suggestion (non-blocking):** <point> Fine as a follow-up; no need to hold this PR for it.` Offer to file them as a follow-up issue or ticket too, so they aren't lost if the author merges without them. A first review raises every point at once, nits included, so later rounds have little new to add.

- Approved or dismissed: **Re-approve**, **Comment: will re-review**, **Withdraw approval** (request changes, or dismiss the user's own review), **Skip**.
- Changes requested: **Approve** (changes addressed), **Keep requesting changes**, **Comment**, **Skip**.
- Commented: **Approve**, **Request changes**, **Comment**, **Skip**.

Before drafting text, apply "Verify before commenting" (in step 8) to each earlier point you're about to call addressed or still open, and to any new finding. Then fetch the PR's reviews and comments again: the user or others may have posted since the summary, e.g. after a code review hand-off. If the user already posted a review, summarize it and ask what's left instead of drafting a duplicate. Show the exact text and resulting state, get the user's go-ahead, then run. Every review body follows [Conventional Comments](https://conventionalcomments.org): `**<label> (<decorations>):** <subject>`, label in bold. Labels: `praise`, `nitpick`, `suggestion`, `issue`, `todo`, `question`, `thought`, `chore`, `note`. Decorations: `blocking`, `non-blocking`, `if-minor`. One paragraph per point, separated by blank lines: GitHub and GitLab join consecutive lines into one paragraph.

In every review (A or B PRs), post a point that asks for a change to specific code as an inline comment on that line or range of the diff, with the same label and decorations, submitted together with the review (the host's reference, "Actions"). Inline threads show as outdated when the author changes those lines, and can be resolved one by one, so the next review can see what's left. This includes tests to add when the diff has related tests to anchor them to. Keep general points in the review body, such as the overall approach or the title and description. Inline comments can only go on lines the diff shows: a point about other code goes in the body, naming its file and line. Show each inline comment with its file and line in the draft.

When an inline point is a small change you can write out exactly, such as a renamed variable, a typo, a property or a one-line fix, put the replacement lines in a suggestion block after the comment's text, so the author can apply it with one click:

````markdown
**suggestion (non-blocking):** `margin-inline-start` follows the reading direction.

```suggestion
        margin-inline-start: 5%;
```
````

The block replaces every line the comment covers (its line, or `start_line` to `line` on GitHub), so copy those lines from the PR's head, keep their indentation, and change only what the point is about. One block covers one contiguous range: the same change in two places gets a comment on each. Leave out suggestion blocks for changes the author needs to work out, ones that span files, and lines the diff doesn't show. GitLab uses the same fence; for a multi-line range there, write `suggestion:-<lines above>+<lines below>` relative to the comment's line.

- Approve, e.g. `**praise:** My earlier comments are addressed in <new7>.` Warn first if required checks are failing, or another reviewer's change request still blocks the PR.
- Request changes, e.g. `**issue (blocking):** <what's still open>` (the author sees it, and it replaces an earlier approval).
- Comment, e.g. `**note:** New commits landed after my review (<old7>..<new7>). I'll re-review.`
- Dismiss the user's own review, with a reason. If the host refuses, say so and offer request-changes or a comment.

### 8. B PR: summarize and hand off

Read the PR description, file list and commits. Say in a few lines what it does, why it's listed, how big it is, whether it has tests (see "Test coverage"), whether its title follows the project's format (see "PR title"), which issue it closes (see "Linked issue"), missing context links (see "Context and links"), whether it discloses AI use (see "AI-assisted PRs"), whether it follows the conventions (see "Conventions"), what the security and accessibility reviews found (see "Security review" and "Accessibility review"), simpler or existing code it could use (see "Simpler or existing code"), the sniff test (see "Sniff test"), whether it targets the default branch (see "Target branch and backports"), CI state (see "CI results"), whether it's out of date or conflicts (see "Rules"), and who else has reviewed. Then ask: **Review it now** (run the agent's code review on the PR, e.g. Claude Code's `/code-review <n>`, plus any other code review skill the agent has, such as ponytail's `ponytail-review`, and the security review, then come back to approve, request changes or comment from their combined findings), **Comment**, **Skip**. For a PR that only changes docs, check each claim it makes (commands, paths, settings, workflow triggers, links) against the repository and the sources it links, and offer **Approve** and **Comment** from that check, without running the code review skills. If the PR is bot-authored or labeled `dependencies`, has failing checks, and the `pr-fix` skill is available (listed as `pr-fix`, or `pr-skills:pr-fix` when installed as a plugin) and supports this host (see its `SKILL.md`), also offer **Fix it** (run it with `<n>`). That skill asks before every commit, push and comment, and only works on PRs opened by a bot or by the user, from a branch in the same repository, so it refuses the PR if it's anyone else's. Never run it unless the user chooses it. Comments follow Conventional Comments, with the text shown first.

#### Test coverage

A PR that changes code should have a test that covers the bug it fixes or the feature it adds. The test doesn't need to be extensive: one test that would fail without the change, or that exercises the new behavior, is enough.

- Use the project's own test setup: find which frameworks it uses (e.g. PHPUnit, Jest, Playwright, pytest) from its test directories, dependencies and CI config, and expect the kind of test the project already writes for similar code.
- Check the PR's changed files for tests that exercise the changed code path, not just any changed test file.
- Don't ask for tests on changes that don't need them: docs, comments, formatting, config or dependency updates with no code change, or a project with no tests at all (then only suggest adding some if the change is risky).
- If a fix or feature has no covering test, include it in the review as `**suggestion:** Add a test that covers <the bug or feature>, e.g. <where, following an existing test>.` Mark it `blocking` only when the project's `AGENTS.md`, contributing docs or PR template requires tests (see "Convention claims" below); otherwise `non-blocking`.

#### Pending workflow runs

In an owned repo, CI runs for PRs from forks (or from first-time contributors) may wait for a maintainer's approval, so the PR shows no results. For every PR you handle, and again after any edit you make that starts new runs (a retitle or description edit), list its runs waiting for approval (the host's reference, "Pending workflow runs"), and ask whether to approve them, naming each workflow. Approved runs execute the PR's code, so first say whether the PR changes CI config, workflows or build scripts, and don't offer approval before the user has seen what the PR changes. Report each run's result once it finishes.

#### CI results

For every PR you summarize, read its CI results (the host's reference, "Reading CI results"):

- **Queued or running on the head:** also read the newest finished results from an earlier head of the PR, and say which commit they're from. A failure there in code the new commits don't touch will likely fail again.
- **A failed job:** read its log (the reference says how) and find the cause. Name the job, the failing step and the log line that shows it, and sort it:
  - **This PR's change:** the failure points at code the PR changes, or the same job passes on the base branch.
  - **The base branch:** the same job fails on the base's latest run.
  - **Flaky:** it fails on code the PR doesn't touch, with a timeout or network error, or passes on a re-run.
  - **Infrastructure:** a runner, quota or job time limit.
- **Someone else's PR:** report a failure the PR causes in the review, unless a comment on the PR already does: `**issue (blocking):** <job> fails at <step>: <cause, quoting the log line>. <what would fix it>.` Give base-branch, flaky and infrastructure failures to the user only, and suggest a re-run for the last two (with a link to the run's page when the token can't re-run it).
- **The user's own PR:** try to fix it, as "Your own PRs" says.

#### PR title

When the project sets a title format (a title check in CI such as Conventional Commits, its contributing docs or `AGENTS.md`, or a release tool that builds the changelog from titles), check the PR's title against it and draft one that follows it, keeping the author's wording where it fits.

- **Owned repo:** offer **Retitle** with the new title shown first, and use the reference's "Retitle a PR" command, instead of asking the author in the review. Do it before posting the review, so the review doesn't ask for it. Say whether a title check re-runs on the edit or still needs a new run.
- **Not owned:** include it in the review as `**chore (blocking):** Could you retitle the PR to `<title>`? <where the format is required>.` Use `non-blocking` when nothing enforces the format.
- With `--mine`, offer **Retitle** for the user's own PRs in any repo.

#### Linked issue

A PR that resolves an issue should say so with the host's closing keyword (e.g. `Closes #<n>` or `Fixes #<n>`; the host's reference, "Closing keywords", gives the form), so merging it closes the issue. Look for the issue in the description, the title and the branch name (e.g. `<n>-<slug>`):

- **Closing reference present:** say which issue it closes.
- **Issue named but no closing keyword:** fine if the description says the PR only partly addresses it, or that follow-ups remain (say so). Otherwise flag "no closing reference for #<n>".
- **No issue found:** say "no linked issue". Fine for small changes; don't ask for one.

When it's flagged, offer **Add closing reference**: in an owned repo, edit the description, adding the line near the top: at the end of its description or summary section (e.g. `## Description`), or as the first line when it has none, never after the testing steps or footer and changing nothing else; show the full new description first and use the reference's "Edit a PR's description" command. Otherwise include it in the review as `**chore:** Add "Closes #<n>" to the description so merging closes the issue.` Check again before merging, when the user asks for a merge.

#### Context and links

A reader of the PR, or of the code years later, should be able to find why it was done this way. Check for the links that context needs:

- **In the description:** the issue it resolves (see "Linked issue"), and for changes that follow or work around something else, a link to it: the upstream issue or release, the documentation or spec it implements, a change record or deprecation notice it follows, a security advisory it fixes.
- **In the code:** a workaround or temporary code has a `@todo` (or the project's equivalent) linking the upstream issue that will make it unnecessary; code that implements a spec, a third-party API's quirk or a non-obvious decision has a comment linking the source; copied code says where it came from.

Report missing links as `**suggestion (non-blocking):** Link <what> so <who> can find <why>.` Suggest the actual link when you found it (e.g. from "Check upstream"). Don't ask for links on self-explanatory changes.

#### AI-assisted PRs

When the description, a commit message or a comment discloses AI use (e.g. an "AI disclosure" section, "Generated with" or "Co-Authored-By" an AI tool), review the code more skeptically, for the whole PR and for an A PR's new commits:

- **Verify every claim:** that the APIs, functions, options and config keys it uses exist in the versions the project supports, that it does what the description says, and that the tests test the change rather than only passing. Apply "Verify before commenting" to each.
- **Simpler or existing code**, **Sniff test** and **Conventions:** check them as the sections below say, more closely.

Say in the summary that the PR discloses AI use and that it was reviewed this way. A disclosure isn't a problem in itself: never criticize the author for it.

#### Simpler or existing code

In every review, look for code that reimplements something the project, its framework or a dependency already provides (a helper, a service, a base class, a library function), abstractions or options nobody asked for, and code that could be shorter.

- **Search, don't recall:** for each new helper, service, hook or pattern, search the framework's and dependencies' source as installed in the user's checkout (e.g. `vendor/`, or `web/core` and `web/modules/contrib` in a Drupal site or a module set up with ddev-drupal-contrib) for code doing the same job, and cite the file and line you found. The review checkout usually has no installed dependencies, so search the user's checkout, and say so when it isn't installed.
- **Static analysis first:** read the framework-aware linters' results in the PR's CI (e.g. phpstan with the framework's extension and deprecation rules), or run them in the review checkout. They catch deprecated APIs and many anti-patterns without judgment calls.
- **Language and framework references:** in a PHP codebase, also check `references/php.md`, and in a Drupal codebase `references/drupal.md` (see step 1).
- **Report-only review skills:** if the agent has a review skill that reports code that should be deleted, reused or merged without editing files (e.g. ponytail's `ponytail-review`), use its findings here, verified as "Verify before commenting" says. Never run a skill that edits files (e.g. Claude Code's `/simplify`) on someone else's PR, except in the review checkout with its edits discarded.

For a workaround or a copy of upstream code, check whether a newer upstream release already has the fix or API (see "Check upstream" in step 9). Name the existing API or release in the suggestion, as `**suggestion (non-blocking):**`, and say what you checked (e.g. the helper's signature at the PR's base).

#### Sniff test

In every review, check whether the code is proportionate and clean, using signs you can point to in the diff:

- **Size vs. purpose:** the diff is much bigger than the problem (many files for a small fix, new layers for one caller).
- **Defensive noise:** checks for values that can't be null or the wrong type, try/catch blocks that swallow errors, redundant casts.
- **Over-abstraction:** an interface with one implementation, factories, options or config nobody uses, helpers called once.
- **Comment noise:** comments that restate the code, docblocks that paraphrase the name, changelog-style comments ("Added X to fix Y").
- **Dead or stray code:** unused parameters, imports or variables, unreachable branches, unrelated reformatting or renames.
- **Out of place:** naming, patterns or error handling unlike the surrounding code.
- **Hollow tests:** tests that mock everything, mirror the implementation, or assert something trivially true.
- **Description vs. diff:** the description claims things the diff doesn't do, or leaves out things it does.

Say in the summary "Sniff test: proportionate", or how many signs and the main ones (e.g. "Sniff test: 3 signs: defensive noise in `Foo.php`, …"). Raise a few signs as inline questions citing the line (`**question (non-blocking):** Can this be null here? …`). With many, post one comment asking for a simpler pass with the two or three clearest examples, rather than a comment per line. Judge the code, never its author: don't call it "AI-written" or "sloppy".

#### Security review

Review every PR's changes for security problems: injection (SQL, shell, template), cross-site scripting and missing output escaping, missing access checks, CSRF on state-changing routes, unsafe deserialization or file handling, secrets in code or config, CI steps the PR adds or changes that install dependencies without a lock file (`npm install` instead of `npm ci`, unpinned `pip install`), and dependency changes with known advisories (the host's reference, "Security"). Use the agent's security review command or skill if it has one, run in the review checkout (see "Review checkout"), otherwise review the diff yourself. Verify each finding as "Verify before commenting" says.

- A problem the PR **introduces** in unreleased code is an ordinary review finding: comment on the PR, as `**issue (blocking):**`.
- A problem in code that's **already released** (the PR touches it, or reveals it) is a vulnerability: follow the Security rule in "Rules", and don't describe it in the PR.

Say in the summary what was reviewed and that nothing was found, if so.

#### Accessibility review

For PRs that change markup, templates, CSS, JavaScript, forms or text in the UI, review the changes for accessibility: semantic elements and heading order, labels on form fields and controls, alt text on images, keyboard access and visible focus, ARIA only where native HTML can't do it, color contrast in CSS changes, dynamic changes announced to screen readers, and motion that respects `prefers-reduced-motion`.

- **The project's tooling:** say whether its accessibility tests (e.g. axe through Playwright, pa11y, Lighthouse CI) cover the changed pages or components, and read their results in the PR's CI. Suggest adding a page or component to them when they don't cover it, as `**suggestion (non-blocking):**`. Flag new entries in a known-violations baseline or ignore list, and ask why.
- **The project's process:** when the project has a label or reviewer group for accessibility review (e.g. "Needs accessibility review"), suggest it for changes a person needs to check, such as a new interactive component.
- **Findings:** verify each as "Verify before commenting" says. Behavior that can only be checked in a browser or with a screen reader goes in as a question. A barrier the PR introduces (a control without a name, a keyboard trap, content only visible on hover) is `**issue (blocking):**`.

Say in the summary what was reviewed, or that the PR has no UI changes.

#### Review checkout

To verify findings locally (read files in context, run `grep`, `git apply --check`, the project's linters or tests), check the PR's head out into a scratch worktree outside the repository, never in the user's working copy: fetch the head (the host's reference, "Check out a PR"), then `git worktree add --detach <scratch dir> <sha>`. Remove it with `git worktree remove` when the item is done.

Reading and static checks are fine. Running anything from the PR (tests, build scripts, Composer or npm scripts, git hooks) runs its author's code: in a repo the user doesn't own, or from an author outside the project, ask first and say so, and prefer the project's isolated environment (e.g. its DDEV or Docker setup) over the host.

#### Conventions

Check every reviewed PR's code against two sources, and report what doesn't follow them, citing the rule and where it's written:

1. **The project's conventions:** its instruction files and docs (`AGENTS.md`, `CLAUDE.md`, contributing docs), the docs they link to about coding or reviews (e.g. a `docs/review.md` checklist; follow those links, one level deep), linter and coding-standard config, and how its existing code does the same thing. A project checklist adds to the framework's (e.g. `references/drupal.md`), and wins where they differ.
2. **The user's global instruction files**, and the files they point to for this kind of project (e.g. a Drupal conventions file their global `AGENTS.md` names). Rules only these files have are the user's preferences: word them as such (see "Convention claims" below).

How they combine depends on ownership:

- **Owned repo:** both apply. The user sets the project's direction, so their global rules can be raised like project rules, though still worded as their preference when the repo doesn't write them down.
- **Not owned:** the project's conventions come first. Raise a global rule only where the project has no convention of its own on that point, as a non-blocking suggestion worded as the user's preference, and drop it where it conflicts with what the project does. Don't leave a global rule out just because the project doesn't write it down: that's what the suggestion is for.

#### Target branch and backports

Changes land on the default branch first, then go to older supported branches. When a PR targets another branch (an older release branch, or a stale one):

1. **Check it still applies** to the default branch, read-only: the changed files and code paths exist there, the bug or missing feature is still present (the fix isn't already in), and the diff applies (`git apply --check` of the PR's diff onto the default branch, in a scratch worktree outside the repository). Say what you checked.
2. **Check the target wasn't chosen on purpose:** read the PR's description, title, labels or tags, milestone, and linked issue (its description, comments, and version or branch fields, e.g. a drupal.org issue's version). Look for signs it belongs on the old branch: "backport", "1.x only", a release or version label, a milestone for an older release, an issue filed against that version, a maintainer asking for it there, or a bug that only exists on that branch. Quote what you found, or say nothing pointed either way, and say how confident you are that it should move.
3. **Still applies:** before changing anything, check through the API where the branch started: compare how many commits the head has that the default branch doesn't (the reference's "Retarget") with the PR's own commit count.
   - **Same count:** the branch already started from the default branch. Offer **Retarget to <default branch>** (the reference's "Retarget" command), then **Update branch** if it's behind. Say the pipeline will now test it there.
   - **More commits:** the branch started from the old base, so retargeting would add that branch's own commits to the PR. The host's rebase would replay them too, so don't use it. The PR's commits need a local `git rebase --onto <default branch> <old base> <branch>`. For the user's own PR, offer **Retarget to <default branch>** followed by **Fix it** with `pr-fix` (say which branch it started from; it follows the user's force-push instructions). For someone else's PR, ask the author to rebase onto the default branch in a comment, and retarget once they have.

   Never retarget without the user's explicit answer for that PR, even their own, and even when step 2 found nothing against it: show the step 2 findings, the current and new base, and what the PR's diff will contain afterwards, then ask. In a repo the user doesn't own, suggest it in the review instead (`**suggestion:** Could this target <default branch>? It still applies there.`).
4. **Doesn't apply** (already fixed, or the code is gone): say so, and offer a comment asking the author whether it's still needed on the old branch only.

After a bug fix merges into the default branch (when the user asked for the merge), in an owned repo, offer **Cherry-pick to older branches**: list the other supported branches (the reference's "Supported branches", minus any the profile's `exclude.branches` matches), check the fix applies to each, then cherry-pick it there keeping the original author, with a `(cherry picked from commit <sha>)` line and the branch's commit message convention. Ask before each push. Features don't get cherry-picked unless the user asks.

On GitHub, when a branch only takes changes through PRs (a ruleset or branch protection requires them), or the fix doesn't apply cleanly there, offer **Backport as a PR** for that branch instead: hand off to the `backport-pr` skill if it's installed, with the PR number and the branch. It opens a PR on that branch with the change adapted to it, and links the two PRs. Without it, say the branch needs a PR and stop for that branch.

#### Merged fixes on older branches

Fixes also land outside this skill: merged in the host's UI, by other maintainers, as the user's own PRs, or committed straight to the default branch. In an owned repo, with more than one supported branch, check each run (and with `--mine`) the commits on the default branch from the last 30 days, or since the oldest supported branch's latest release if that's longer ago. Start from the commits (`git log` of the fetched default branch, first parent only), not from merged PRs, so direct commits are included; for a commit from a PR, use the PR's title, labels and linked issue too. A bug fix is a commit or PR titled `fix:` (or the project's equivalent, e.g. "Fix …", or "Bug report" on the linked issue) or a PR labeled as a bug.

For each one, and each other supported branch, check whether the branch already has it: a commit whose message has `cherry picked from commit <sha>`, the same issue number, or the same title; or the commit's diff applies in reverse there (`git apply --check -R`, in a scratch worktree outside the repository). If the code it fixes doesn't exist on that branch, say it doesn't apply there. List the rest in the **Fixes to backport** table. When the user picks one, offer **Cherry-pick to older branches** or **Backport as a PR** as above, showing for each branch whether the diff applies cleanly and whether it takes direct pushes. Never cherry-pick or push without the user's answer for that branch.

#### Verify before commenting

Review findings (from the code reviews or your own reading) are often wrong or unconfirmed, and the user wants to post with certainty. Before drafting, sort each finding into:

- **Cheap to verify:** a claim you can settle in a minute without changing the repo, such as reading the file at the PR's head, reading the framework's or a dependency's code, a `grep` for usages, comparing config with what the code would calculate in memory, or running a small read-only script or an existing test against the project's tooling. Offer to run these (one option per group of checks, plus "skip"), and run them before drafting. Use a scratch directory outside the repository, and delete the scripts afterwards.
- **Not cheap:** needs a browser, a deploy, or a long test run. Don't run it unasked. Draft it as a question to the author, not as a statement.
- **Convention claims:** a finding may cite a rule ("the project requires…") that comes from the reviewer's own instruction files, such as a global `AGENTS.md` or `CLAUDE.md` in the home directory, and not from the repository. Before putting a convention in a comment, find it in the repo (its `AGENTS.md`, `docs/`, linter or coding-standard config, or existing code that follows it). If it isn't there, drop it, or phrase it as the user's own preference ("I'd prefer…") and tell the user it's a personal rule.

If a finding is about a dependency's behavior, or the PR works around one, apply "Check upstream" (in step 9) and cite the upstream issue in the comment, or suggest a `@todo` linking it.

In the draft, say what you checked for each point, and word anything you didn't check as a question. Drop findings that a check contradicts, and tell the user why. In your message with the draft, list what was verified and how, and what wasn't.

### 9. Issues: summarize, ask, act

Read the issue, its comments and the PRs linked to it. Show:

1. Issue title, author, link, labels, assignees, and for A the date of the user's last comment.
2. **What's reported:** the problem or request in a few lines, and what the reporter expects.
3. **Since your last comment** (A): each new comment, one line each, with its author.
4. **Linked PRs:** number, state and whether they're in this triage list.
5. **Worth a closer look:** whether it looks like a bug in this project, in a dependency or upstream, a duplicate, a support question or a feature request, and what you'd check to be sure.
6. **Possible duplicates:** other open issues, and issues closed in the last year, that ask for the same thing (see "Duplicates"), with how sure you are. Leave this out when nothing matches.

Then ask: **Investigate** (for an issue with little detail, follow "Thin issues"; otherwise read the code, apply "Verify before commenting" and, when the cause may be in a dependency, "Check upstream"; then come back to these options), **Comment**, **Comment and close** (e.g. a duplicate, an upstream bug, or answered), **Skip**, plus any options the host's reference adds (such as setting an issue's status). Show the exact text (and the close reason or new status) and get the user's go-ahead first. Issue replies answer the reporter in plain prose, not Conventional Comments. Before posting, fetch the comments again, in case someone replied in the meantime.

#### Thin issues

When an issue has little detail, such as a title, a link or a hunch ("Investigate X", "should return FALSE when…"), offer **Investigate** first, and turn it into something actionable:

1. **Confirm or disprove each claim.** Read this project's code, and the code or docs of the tool, host or project the issue names. Run the project's code against the case the issue describes (a small read-only script, in a scratch directory outside the repository), and run each case in its own process when the code caches state. Say which claims you confirmed, which you disproved, and which you couldn't check.
2. **Gather references:** links to docs, source files with line numbers, other projects that handle the same case, and related issues and PRs in this repo. Prefer public sources, and leave private repositories and client projects out of the comment.
3. **Draft a findings comment** that leaves the issue actionable: what's confirmed (with its reference), the proposed change (the method, setting or behavior, and the branch or release it belongs in, e.g. a breaking change for the next major), and each decision the maintainer needs to make, as a question with a recommendation. Link related issues that one change would also fix.
4. **Split separate work** into new issues (title, a short body with its references and open questions, and labels), each shown first and created only after the user's go-ahead. Link them from the findings comment.

For the user's own issue, also offer to retitle it, or to update its description when the findings change what it asks for, keeping the user's text. Leave the issue open unless the user decides it's done.

#### Check upstream

When an issue, or a PR finding or workaround, points at code outside this project (a framework, a module, a library or a tool), look for an existing upstream issue before drafting:

1. **Find the upstream and its tracker:** the package that owns the code path (from a stack trace, a dependency directory such as `vendor/<package>` or `node_modules/<package>`, or the class's namespace), then its tracker: from the repo's "Project issue tracker" file ("Upstream trackers") if it lists the package, otherwise from the package's `composer.json` or `package.json` (`support.issues`, `bugs`, `homepage`, `repository`). Packages from drupal.org (Drupal core and `drupal/*`) use `references/drupalorg.md` (and `references/gitlab.md`, which it builds on), whatever this repo's host is; `drupalorg.md` says how to name them.
2. **Search it** with the "Upstream trackers" commands for that package if the file gives any, otherwise with the commands in the reference for that tracker's host, which may differ from this repo's host: `references/github.md`, `references/gitlab.md` or `references/drupalorg.md` ("Searching upstream"). For the repo's own tracker, use the file's "Searching" section if it has one. For other trackers (Jira, Bugzilla, a forum), search the tracker's site if you can fetch web pages; otherwise give the user a search link with the keywords, and say you couldn't search it. Try a few short keyword sets (the error message, the class or function, the behavior), open and closed issues, and read the likely matches.
3. **Report** each candidate with its link, status, and how well it matches: **same cause** (its description or patch covers the code path you traced), **related**, or **not it**. Say what you searched for, and if nothing matched. When the upstream fix is merged, check whether it's released: compare its commit with the latest release tag. A merged but unreleased fix still breaks sites and CI, so say so and suggest a release, or requiring the dev branch for now.

Then offer, as separate choices with the exact text shown first:

- **Comment here** linking the upstream issue, saying what you traced.
- **Comment upstream**, when this report adds something the upstream issue lacks (another way to reproduce it, an affected use case, a version). Write it for the upstream project's readers, without this project's private details. If the reference says comments can't be posted there, give the user the text and the link.
- **Close here** only when confirmed: the upstream issue has the same cause, you verified it (reproduced it, or traced the code path into the upstream code the issue describes), and nothing needs to change in this project. Otherwise leave it open (or use the host's postponed status, if it has one) and say in the comment what would confirm it. A workaround this project could add while upstream is open is a reason to keep it open, with a `@todo` linking the upstream issue in any code.

If no upstream issue exists but you're confident the bug is upstream, draft a new upstream issue (title, steps to reproduce, expected and actual behavior, versions) for the user to file.

After each action, report the result and the item's URL. At the end, list what was approved, changes requested, commented on, closed, handed off and skipped.

### Your own PRs (`--mine`)

In owned repos, also show the **Fixes to backport** table after it (see "Merged fixes on older branches" in step 8). Fetch the user's own open PRs, including drafts. For each, count its unresolved review threads and read its CI state. Show one table, **Ready to merge** PRs first, then the rest, most recently updated first within each: number, title, last updated, size, and what it's waiting on, all that apply:

- **Changes requested** by whom (the overall review decision, and the reviewers whose latest review requests changes).
- **N unresolved threads**.
- **CI failing**, with the failed checks.
- **Out of date**: N commits behind its base, or **conflicts** with it (the host's reference, "Out-of-date branch").
- **N remaining tasks** in the description: unchecked task list items (`- [ ]`) and items under a heading such as "Remaining tasks" or "TODO".
- **Waiting for review** from the requested users and teams, or **no reviewer** if there's none and no approval.
- **Depends on #N**: the description says it needs another PR merged first ("Depends on #N", "Blocked by #N", "Needs #N first", "Builds on #N"), and that PR is still open. A merged one counts as done, so check whether the PR still needs updating from it, such as a rebase task.
- **Ready to merge**: approved (as the project's rules require, where the host says), and nothing above applies. On drupal.org, where MR approvals are rarely used, an issue at _RTBC_ counts as approved.
- **Draft**.

Ask which PRs to handle now (multi-select, with "none"). For a **Ready to merge** PR, offer **Merge** with the reference's "Merge" command: show the merge method (the ones the repo allows, and what its history uses) and the exact commit message first, and merge only after the user's go-ahead for that PR. Fetch the PR again just before merging, and stop if its head, approvals or checks changed. Afterwards, report the result and whether the branch was deleted, and if the fix belongs on other supported branches, point to **Fixes to backport**. Then go through the remaining tasks of the PR and of each issue it closes, as in **Closed with open tasks** below. For the other PRs: list the open feedback (reviewer, link, one line each, marking comments from outside the repo's collaborators or from bots), the failed checks, and the remaining tasks, saying for each task whether it looks needed to finish the PR and whether it's a code change. For each failing check, find its cause as "CI results" (step 8) says, and offer to fix it: **Fix it** with `pr-fix` when it's available, otherwise check out the branch in the user's working copy (after checking it has no uncommitted changes), make the fix, run the failed job's commands locally, and show the diff, committing or pushing only when the user asks. Offer a re-run for flaky and infrastructure failures instead. If the branch is out of date without conflicts, offer **Update branch**, with the reference's "Update branch" command, after saying what it does: whether it merges the base in or rebases (which rewrites the PR's commits like a force-push, so follow the user's instructions on force-pushing, and say whose commits it rewrites). Once it's done, check that the head changed and report the new checks. If there's feedback, a failing check, a remaining code task or a conflicting branch, and the `pr-fix` skill is available and supports this host, offer **Fix it** (run it with `<n>`; say which of these it will fix, and for a conflicting branch that it merges the base in, or rebases only if the user's instructions allow force-pushing), **Show the threads** in full, and **Skip**. Never run `pr-fix` unless the user chooses it. Otherwise, offer to draft a reply to each open thread (with the fix, or an answer), showing each first. Once the replies are posted, offer to resolve the threads whose point was fixed or answered (multi-select, nothing pre-selected). After any push to the PR (**Update branch**, **Fix it**, or a fix of the user's), re-request review from everyone who reviewed it before, except the user and bots, and say who (the reference's "Re-request review").

**Closed with open tasks:** remaining tasks are often meant for after the merge (a required check, a backport, a release note, a follow-up issue) and get forgotten once the PR or issue is closed. Fetch the user's PRs merged in the last 30 days (the reference's "Your recently merged PRs"). In an owned repo, also fetch every PR merged and every issue closed as fixed or completed in that window, by anyone (the reference's "Recently merged PRs" and "Recently closed issues"); this part runs on every triage run, not only with `--mine`, as a table after the triage list. Keep the items whose description still has remaining tasks: unchecked task list items (`- [ ]`), or items under a heading such as "Remaining tasks" or "TODO", including prose (drupal.org's issue template writes them that way). Show one table: PR or issue, closed or merged date, and each open task. Check each task before listing it, and say what you found: **done** (with the evidence, e.g. the backport PR, the ruleset's required checks, the release notes; a task moved to an open PR's remaining tasks or to a new issue, and linked from this one, counts as done), **not needed** (and why), or **open**. Leave out tasks that wait on someone else. Then ask which to handle (multi-select, with "none"): **Tick off** the done and not-needed ones (show the exact description change first, and edit the live description, keeping everything else), **Do it** for an open task the agent can do (asking first for any write, as for any action here; an open "Backport to <branch>" task is done with **Cherry-pick to older branches** or **Backport as a PR**, as in step 8), or **File an issue** for the rest (show the draft first, then link it from the PR or issue).

For every selected PR, also offer **Review and simplify**: check out its branch in the user's working copy (after checking it has no uncommitted changes), run the agent's code review and any other review skills it has (as **Review it now** in step 8 does), plus a cleanup skill that applies its fixes if the agent has one (e.g. Claude Code's `/simplify`), and check the result against "Simpler or existing code" and "Conventions" in step 8. Show the findings and the changes made, then commit or push only when the user asks. For findings not fixed now, offer to add them to the PR's remaining tasks or file them as issues, showing each first.

### Your own issues (`--mine --issues`)

Fetch the user's own open issues (by author, as the host's reference describes, plus any in the watch list, see "Watch list"). List watched issues that are now fixed or closed under the table, and offer **Unwatch** to remove them from the file they're in (multi-select, with "none"). Of the open ones, keep those where someone else commented after the user's latest comment (or after the issue was opened, if the user hasn't commented). Count the others as "waiting on others". Show one table, most recently updated first: number, title, last updated, who replied and when. Ask which to handle now, then handle each as in step 9 (for **Comment and close**, e.g. because it's resolved).

### A release (`version` or `milestone`)

Shows what's left before a release can be tagged. Find the release's plan with the host's reference ("Release plan"): `version <version>` finds it by version, `milestone <name>` by milestone title, and if no title matches, by a milestone whose due date is `<name>`. If nothing is found, say what was searched and offer **Create a plan**: list candidates (open PRs targeting the release's branch, and open bug reports and feature requests filed against it), ask which to include (multi-select), and create the milestone or plan issue the reference describes, after showing it.

Include every item in the plan, by anyone, including drafts and the user's own; the profile's `exclude` rules don't apply. For each open PR, read what it's waiting on, as in "Your own PRs" (changes requested, unresolved threads, CI failing, out of date or conflicts, remaining tasks, waiting for review, depends on another PR, ready to merge, draft). For an issue, show its status and its open PRs, or "no PR".

Show one table, **Ready to merge** first, then by how much is left: PR or issue, title, author, last updated, size, and what it's waiting on. Above it: "N of M done", counting merged PRs and closed issues. Under it, list:

- Items that target another branch than the release's (see "Target branch and backports").
- Items that are merged or closed, but whose task in the plan isn't ticked off: offer **Tick off**, showing the change first.

Ask which items to handle now (multi-select, with "none"), and handle them one at a time, as in step 5: someone else's PR as an A or B PR (steps 6 to 8), the user's own PR as in "Your own PRs" (including **Merge**), and an issue as in step 9. Also offer **Remove from the release**, showing the change to the milestone or plan first.

### Duplicates

Issues get filed twice: a feature reported years ago is filed again when the work starts, or the same bug is reported in different words. Fetch every open issue (all pages, not just 100), and for each pair compare what they ask for, not just their titles: the problem, the proposed change, and the code they name (classes, methods, commands, settings, routes). Leave out pairs that only share a topic.

Sort each pair into:

- **Duplicate:** both ask for the same change. Say which to keep: the one with an open or merged PR, otherwise the one with more discussion or detail, otherwise the older one.
- **Overlap:** different changes that share part of the work (e.g. two features needing the same helper), or one that would make the other easier.

Show one table, duplicates first: the two issues (number, title, status, linked PRs), which kind, how sure you are, and in one line what they share and what only one of them has. Say how many issues were compared. Then ask which pairs to handle (multi-select, with "none"), and handle each one at a time:

- **Close as duplicate:** comment on the closed issue linking the one kept, and close it with the host's duplicate reason (the reference's "Actions"). Before that, list what only the closed issue has (ideas, steps to reproduce, a use case): offer to add each to the kept issue's description or remaining tasks, showing the change first, so nothing is lost. If someone other than the user contributed to the closed issue, check how the host credits them (on drupal.org, the contribution record), and say so.
- **Link as related:** link the two issues (the host's related-items link, or a comment mentioning the other where it has none), with a one-line comment on each saying what they share, e.g. a helper both should use.
- **Skip.**

Show every comment and change first, and get the user's go-ahead for each pair.

### Unsupported branches

After a new major version, the issue queue fills with requests and bugs against branches nobody will release again. Find the supported branches (the host's reference, "Supported branches", or ask), then fetch every open issue (all pages) and keep the ones filed against other branches (version labels, milestones, or the version the issue names). Read each one, with its comments and any patch or PR, and compare it with the supported branch's code, docs and open issues. Sort it into:

- **Fixed:** the supported branch already does what it asks. Name the setting, class or behavior that does it.
- **Duplicate:** an open issue for the supported branch covers it. Name that issue.
- **Still relevant:** the request still applies to the supported branch, and no issue covers it. Offer to move it there (its version label or milestone), with a comment saying what changed since it was filed.
- **Won't fix:** the supported branch decided against it, or the request no longer makes sense. Give the reason.
- **Outdated:** a bug, support request or patch for code the supported branch no longer has.

Count the issues with code, and check the counts add up to the number fetched before asking. Show one table per kind: number, title, last updated, whether it has a patch or PR and by whom, and in one line why. Ask which kinds to handle (multi-select, with "none"), and which issues to leave out.

Then draft one comment for each issue, and show them all before posting:

- Say what the supported branch does instead, or why the issue is closed, linking the issue it duplicates or the docs for the setting that fixes it.
- Thank each person who contributed a patch, PR or review that was never committed, by name, for that specific work. Never thank anyone generically.
- For **Fixed** and **Duplicate**, check the host's credit rules ("Contribution records" on drupal.org), and say whose work was close to the fix, so the user can decide on credit.

Post each comment, then close it with the host's close reason (the reference's "Actions"), and move its version label or milestone to the supported branch when the comment proposes the work there. Check each issue's state, labels and status afterwards.

### Patches

Patches to dependencies are easy to forget: the upstream fix gets released, the issue is closed without one, or the patch stops matching the issue's latest work. List every patch the project applies: Composer patches (`extra.patches` in `composer.json`, the file `extra.patches-file` names, and `patches.lock.json`), and the patch managers of other ecosystems the project uses (e.g. `patch-package`'s `patches/` directory). For each, find the upstream issue from its description, URL or file name. A Composer patch for a drupal.org package is on drupal.org; read its issue as `references/drupalorg.md` ("Patched issues") says. Find the installed version from the lock file (`composer.lock`, `package-lock.json`).

Sort each patch into:

- **Fixed upstream:** the issue is fixed or its MR merged. Check whether a release has the fix (compare the merge commit with the release tags), and whether the installed version is that release or later. Then it's **removable**, or **removable after updating to <version>**, or **waiting for a release**.
- **Closed without a fix:** won't fix, duplicate, outdated or works as designed. Read why, and for a duplicate, check the issue it duplicates as above. Say whether the bug still affects this project, if you can tell from the code.
- **Open:** show its status and last activity. Flag a patch that doesn't match the issue's latest MR or patch (compare the patch with the MR's current diff), and an issue at RTBC or Needs review, where a review or a test from the user could help get it merged.
- **No issue:** the patch links no upstream issue. Search upstream as in "Check upstream".
- **Needs attention:** a patch URL that points to a live merge request diff (`.diff` or `.patch` of an open MR), which changes whenever the branch does: suggest saving a copy in the repo. Also list patch files in the repo that no patch definition uses.

Show one table, removable first, then needs attention, closed, open and no issue: package, issue (link, title, status), installed version, and in one line what to do. Then ask which to handle (multi-select, with "none"), and handle each one at a time:

- **Remove the patch:** edit the patch definition (and delete its local file), then reinstall the dependencies (`composer install`) to check the other patches still apply. Show the change first, and leave committing to the user.
- **Update the patch** to the issue's latest MR diff or patch, saved in the repo when the project keeps patches there, then reinstall the dependencies as above.
- **Watch:** add the issue to this repo's watch list (see "Watch list"), so `--mine --issues` shows it, and also to the watch list in the upstream project's own checkout if the user has one (ask for its path, since the skill never searches other directories), so that checkout shows which projects patch the issue. Mark both with a `# patched by <project>` comment, so it can be unwatched once no project patches it.
- **Review upstream** or **Comment upstream**, as in "Check upstream", e.g. to say the patch works for this project, with the versions.
- **File upstream** for a patch with no issue, as in "Check upstream".
- **Skip.**

## Project issue tracker

A project can tell the skill about issue trackers in `<repo root>/.claude/project-triage-issues.md`, committed with the project: where its own issues are, if not on its code host (e.g. in Jira), and how to search its dependencies' trackers. It's a reference like the host ones, with these sections, all optional. "Fetching issues" is what makes the skill use the file instead of the host for the project's own issues; without it, the file only adds upstream searches.

- **Requirements:** the CLI or connector it uses, and how to log in.
- **Who:** how to find the user's account on the tracker (`$ME` for issues).
- **Ownership:** whether the user counts as owning the project's issues (e.g. a Jira project lead or component owner). Without it, use the repo's ownership.
- **Fetching issues:** open issues for an owned project (all from others) and for a not-owned one (assigned to the user), with author, assignees, comments with authors and dates, and last updated time.
- **Comments and actions:** how to comment, change status or close.
- **Searching:** how to search the project's own tracker.
- **Upstream trackers:** for dependencies whose trackers the skill wouldn't find or can't search on its own, such as a vendor's Jira, a private package's tracker, a forum, or a second place to look (a library's mailing list archive, or a vendor's security contact): which packages, where their issues are, and the commands or URLs to search them. Used by "Check upstream" before the package's own metadata.

See `issues.example.md` next to this file. If the file names a tool that isn't available, say so and skip issues; don't fall back to the code host's issues unless the file says to. Writes follow the same rules as everywhere else: exact text first, and the user's go-ahead for each one.

## Profile

A Markdown file with YAML front matter. Two optional files; the repo file wins:

1. `~/.config/project-triage/profile.md`: the user's defaults for every repo.
2. `<repo root>/.claude/project-triage.md`: overrides for one repo.

Merge: mappings merge key by key, and a list in the repo file replaces the same list from the user file. The Markdown body of the repo file replaces the user file's body if it's non-empty. Front matter keys (all optional):

```yaml
match:
  paths: ["src/migrations/**"]    # any changed file matches
  labels: [ci]                    # exact, or globs: ["area-*"]
  keywords: [migrate]             # any form of the word in the title
  codeowners: true                # CODEOWNERS entries naming me or my teams
exclude:
  authors: [renovate[bot], dependabot[bot]]   # PRs and issues
  labels: [dependencies, "v7.x-*"]            # PRs and issues; globs allowed
  branches: ["7.x-*"]             # PRs only: base (target) branch, globs allowed
  paths: ["**/*.lock"]            # PRs only, if ALL changed files match
always_show_requested: true       # requested reviews ignore exclude (default true)
inbox: ["~/notes/chat/open.md"]    # user file only: lists of things waiting on me elsewhere
```

`inbox` lists Markdown files that another tool or agent keeps up to date with things waiting on the user outside the code host, such as chat messages that need a reply; `~` and `*` wildcards are allowed. It's read from the user file only, never from a repo file, since a repository shouldn't choose which local files get read. `match` applies to PRs in repos the user doesn't own; in owned repos every PR and issue is listed unless `exclude` matches. The body describes the user's skill set in plain language (what they know well, and what they're less involved in). It is used for "judgment call" matches, and teammates can read it. See `profile.example.md` next to this file.

If neither file exists, say so, ask the user 3–4 questions (areas they work on, paths or labels to include or exclude, whether to hide bot PRs), and offer to write a profile after showing it. To suggest paths, look at where they have reviewed or authored before. Don't write any profile file without the user's go-ahead.

## Watch list

`<repo root>/.claude/project-watchlist.md` lists issues and PRs the user follows but didn't file, so `--mine --issues` shows them with the user's own. It's a plain Markdown list with no front matter, one item per line, with a comment saying why it's watched:

```markdown
- https://www.drupal.org/project/drupal/issues/3453474 # Title of the issue (referenced in src/Foo.php)
```

Add or remove single lines and leave the rest of the file as it is. Create the file with its first item, and check Git ignores it, as for the repo's profile. A `watch` list in a profile's front matter, from older setups, is still read and combined with the file: offer to move it into the file.
