# GitLab

Host details for `project-triage` on GitLab (gitlab.com or self-managed), using the `glab` CLI and its `glab api` command for the REST API (`/api/v4`). For drupal.org's GitLab, also read `drupalorg.md`, which changes some of this.

GitLab calls PRs merge requests (MRs) and numbers them per project (`iid`). In API paths, `:id` is the project path URL-encoded (`group%2Fsub%2Fproject`) or its numeric ID.

## Who and where

- Repo: the full project path from the remote URL, which can include subgroups (`group/sub/project`); drop a trailing `.git`. Pass `-R https://<host>/<path>` to `glab` commands and `--hostname <host>` to `glab api`, so commands don't depend on the working directory.
- `ME=$(glab api --hostname <host> user | jq -r .username)`; keep its `id` too.
- If `glab` isn't logged in to the host (`glab auth status --hostname <host>` fails), say so and suggest `glab auth login --hostname <host>`. If the remote's host differs from the API host (an SSH alias), `glab` inside the checkout needs `glab config set api_host <api host> --host <remote host>`.
- Teams: GitLab has no team review requests; reviewers are always users. The user's groups (for CODEOWNERS): `glab api --hostname <host> "groups?min_access_level=10&per_page=100" | jq -r '.[].full_path'`.

## Ownership

A project is owned when any of these is true:

1. It's in the user's personal namespace: `glab api --hostname <host> "projects/:id"` has `namespace.kind` `user` and `namespace.path` `$ME`.
2. The user's access level is Maintainer (40) or Owner (50): the higher of `permissions.project_access.access_level` and `permissions.group_access.access_level` in the same response.
3. The user is a direct member of the project with any role, not through a group: `glab api --hostname <host> "projects/:id/members/<user id>"` succeeds (the `members/all` endpoint would include inherited members; don't use it). A 404 means not a direct member.

## How GitLab maps to the skill's terms

- **Draft:** `draft` is true.
- **Requested reviewers:** `reviewers`. Each reviewer's state comes from `projects/:id/merge_requests/<iid>/reviewers` (`state`: `unreviewed`, `reviewed`, `requested_changes`, `approved`, `unapproved`).
- **The user's latest review:** their latest note on the MR, including the system notes GitLab adds when they approve, unapprove or request changes (`projects/:id/merge_requests/<iid>/notes?sort=desc&per_page=100`, `author.username` = `$ME`). Its state: the reviewer `state` above if the user is a reviewer; otherwise approved if they're in `approved_by` (`projects/:id/merge_requests/<iid>/approvals`), else commented.
- **Reviewed commit:** the `head_commit_sha` of the newest MR version created before that note (`projects/:id/merge_requests/<iid>/versions`, newest first). A diff note's `position.head_sha` gives it directly.
- **Re-requested:** the user's reviewer state is `unreviewed` again although they have a review.
- **Head commit:** `sha`. **Base:** `target_branch`. **Last updated:** `updated_at`.
- **Bot author:** a username like `project_<n>_bot…` or `group_<n>_bot…` (access-token bots), or one that names a bot (`renovate-bot`, `dependabot`). The user API's `bot` field confirms it.

## Fetching MRs

```bash
glab api --hostname <host> "projects/:id/merge_requests?state=opened&per_page=100&order_by=updated_at"
```

Changed files and +/- per MR: `projects/:id/merge_requests/<iid>/diffs?per_page=100` (each entry has `new_path`; count `+`/`-` lines in `diff`).

## Fetching issues

```bash
glab api --hostname <host> "projects/:id/issues?state=opened&per_page=100&order_by=updated_at"
```

In a project the user doesn't own, add `&assignee_username=$ME`. With `--mine`, use `&author_username=$ME` instead. If the project has issues turned off (`issues_enabled` false in the project), say so and skip issues.

Comments: `projects/:id/issues/<iid>/notes?sort=asc&per_page=100`; drop system notes (`system` true). Linked MRs: `projects/:id/issues/<iid>/related_merge_requests` and `.../closed_by`.

## Searching every project (`--all`)

- MRs requesting the user's review: `merge_requests?scope=all&state=opened&reviewer_username=$ME&per_page=100`. MRs they approved: `merge_requests?scope=all&state=opened&approved_by_usernames[]=$ME`. With `--mine`: `merge_requests?scope=all&state=opened&author_username=$ME`.
- Items the user commented on recently (to find MRs and issues they reviewed without being a reviewer): `events?action=commented&after=<date 90 days ago>&per_page=100`, then each note's `noteable_type` and `noteable_iid` with the event's `project_id`. Say the window is 90 days.
- Assigned issues: `issues?scope=assigned_to_me&state=opened&per_page=100`. With `--mine --issues`: `issues?scope=created_by_me&state=opened`.
- Owned projects: `projects?min_access_level=40&archived=false&per_page=100` and `users/<user id>/projects?archived=false&per_page=100`, then fetch each one's open MRs and issues as above. Say how many projects that is, and ask first if it's more than about 20.
- shortcut: projects where the user is a direct member below Maintainer aren't listed; say so, and suggest triaging those one at a time.

## Searching upstream

`glab api --hostname <host> "projects/:id/issues?state=all&per_page=30&search=<url-encoded words>"` (searches titles and descriptions). Public projects can also be read without a login: `curl -sS -G "https://<host>/api/v4/projects/:id/issues" --data-urlencode state=all --data-urlencode "search=<words>"`.

## Profile suggestions

MRs the user reviewed or authored: `merge_requests?scope=all&reviewer_username=$ME&per_page=100` and `author_username=$ME`, then their files.

## CODEOWNERS

`CODEOWNERS`, `docs/CODEOWNERS` or `.gitlab/CODEOWNERS` (the first found wins), read at the MR's target branch: `glab api --hostname <host> "projects/:id/repository/files/<url-encoded path>/raw?ref=<target_branch>"`. GitLab's file can have `[Section]` headers: the last matching pattern wins within each section, and every section applies. Owners can be `@user` or `@group/subgroup`.

## An MR the user reviewed

- Compare: `projects/:id/repository/compare?from=<reviewedSha>&to=<headSha>&straight=true`. The MR's own commits: `projects/:id/merge_requests/<iid>/commits`.
- CI: see "Reading CI results".
- Comments and reviews since the user's review: the MR's notes (above), and the user's own diff notes in `projects/:id/merge_requests/<iid>/discussions?per_page=100`.

## An MR the user hasn't reviewed

`glab mr view <iid> -R <repo> -F json` (description, author, labels), its diffs and commits. File at the head: `projects/:id/repository/files/<path>/raw?ref=<sha>`.

## Check out a PR

`git fetch origin merge-requests/<iid>/head` (works for MRs from forks, including drupal.org issue forks, when `origin` is the target project), then use `FETCH_HEAD` or the MR's `sha`.

## Unresolved threads

`projects/:id/merge_requests/<iid>/discussions?per_page=100`: count discussions whose notes are `resolvable` and not `resolved`. A diff note is outdated when its `position.head_sha` differs from the MR's head and the lines changed (the MR's diff view shows it as such). Resolve one: `glab api --hostname <host> -X PUT "projects/:id/merge_requests/<iid>/discussions/<discussion id>?resolved=true"`.

Your own MRs: `projects/:id/merge_requests?state=opened&author_username=$ME&per_page=100`, with `detailed_merge_status` and the reviewer states.

Your recently merged MRs: `projects/:id/merge_requests?state=merged&author_username=$ME&updated_after=<date 30 days ago>&per_page=100` (GitLab has no `merged_after` filter, so keep those whose `merged_at` is within the window). With `--all`: `merge_requests?scope=all&state=merged&author_username=$ME&updated_after=<date>&per_page=100`. Tick a task off with `glab mr update <iid> -R <repo> --description-file <file>`, after reading the live description.

Recently merged MRs, by anyone: the same request without `author_username`. Recently closed issues: `projects/:id/issues?state=closed&updated_after=<date 30 days ago>&per_page=100`, keeping those whose `closed_at` is within the window. Tick an issue's task off with `glab issue update <iid> -R <repo> --description <text>`, after reading the live description.

## Out-of-date branch

`projects/:id/merge_requests/<iid>?include_diverged_commits_count=true`: `diverged_commits_count` is how many commits the target branch has that the MR's branch doesn't, and `has_conflicts` is true when it conflicts. `detailed_merge_status` `need_rebase` means the project requires an up-to-date branch.

## Actions

- `pr-fix` supports GitHub only: don't offer **Fix it** for GitLab or drupal.org merge requests until its `SKILL.md` lists them. Offer to update the branch locally instead (merge the base in, or rebase as the user's force-push instructions allow), asking before the push (2026-11-21: offered for analytics !10, and `pr-fix` stopped).
- Approve: `glab mr approve <iid> -R <repo>`, then the comment as a note.
- Withdraw an approval: `glab mr revoke <iid> -R <repo>`.
- Re-request review: not verified through the API. Give the user the MR's link to use its **Re-request review** button.
- Request changes: post the blocking comment as a note. Setting GitLab's "Requested changes" reviewer state through the API isn't verified: tell the user to submit the review with **Request changes** in the MR's UI if they want that state.
- Comment on an MR: `glab mr note create <iid> -R <repo> --resolvable=false -m "<text>"`. Without `--resolvable=false` it starts a thread that blocks merging when the project requires all threads resolved; `glab mr note <iid> -m` is deprecated (2026-11-18).
- Inline comment on the diff: take `base_commit_sha`, `start_commit_sha` and `head_commit_sha` from the newest entry in `projects/:id/merge_requests/<iid>/versions`, then write the request as JSON to a temporary file, `{"body": "<text>", "position": {"position_type": "text", "base_sha": "<base>", "start_sha": "<start>", "head_sha": "<head>", "old_path": "<path>", "new_path": "<path>", "new_line": <line>}}` (`old_line` instead for a removed line; build it with `jq -n --arg`), and post it with `glab api --hostname <host> -X POST "projects/:id/merge_requests/<iid>/discussions" --input <file> -H 'Content-Type: application/json'`. Current `glab` refuses `-f "position[...]=…"` fields ("a field name containing a bracket is not supported in a JSON request body", 2026-11-18). Post one per point, then the general points as a note. Not verified: check the note shows on the diff line afterwards, and if it doesn't, post it as a note naming the file and line.
- Comment on an issue: `glab issue note <iid> -R <repo> -m "<text>"`
- Close an issue: `glab issue close <iid> -R <repo>` after the comment.
- Close as duplicate: end the comment with the quick action `/duplicate #<kept>` on its own line, which closes the issue and marks it as a duplicate on both.
- Link related issues: `glab api --hostname <host> -X POST "projects/:id/issues/<iid>/links" -f target_project_id=<project id> -f target_issue_iid=<other iid> -f link_type=relates_to`.
- Edit an MR's description: `glab mr update <iid> -R <repo> --description-file <file>`, after all edits to the file have succeeded.
- Retarget: `glab mr update <iid> -R <repo> --target-branch <branch>`. Before retargeting, compare the number of commits in `projects/:id/repository/compare?from=<branch>&to=<sha>` (its `commits` array) with the MR's own (`projects/:id/merge_requests/<iid>/commits`): when the compare has more, the branch started from another branch.
- Pending workflow runs: MRs from forks don't start a pipeline in the parent project until a member runs one (the MR's **Pipelines** tab, **Run pipeline**). If the MR has no pipeline for its head (`glab api --hostname <host> "projects/:id/merge_requests/<iid>/pipelines"`), tell the user and give them that link; starting one through the API isn't verified.
- Retitle a PR: `glab mr update <iid> -R <repo> --title "<title>"`. A title check job in a merge request pipeline doesn't re-run on a title edit: say a new pipeline is needed.
- Update branch: GitLab has no button that merges the target branch in. Its **Rebase** button (below) is the update, and it rewrites the MR's commits like a force-push.
- Merge: check `detailed_merge_status` is `mergeable` (in `projects/:id/merge_requests/<iid>`). When the project's `merge_method` is `ff` (fast-forward only), also check `diverged_commits_count` is 0 (`?include_diverged_commits_count=true`): a branch behind its target needs **Rebase** (below) first, even when `detailed_merge_status` says `mergeable`, or the merge fails with `405 Method Not Allowed` (2026-11-18, embed !29). The rebase starts a new pipeline: wait for it before merging. Then `glab mr merge <iid> -R <repo> --yes --sha <sha>` (the full 40-character `sha`: a short one fails with `409 SHA does not match HEAD of source branch`, 2026-11-18, embed !34; GitLab also refuses if new commits landed), adding `--squash` when the project's `squash_option` is `always` or `default_on` (or the user picks it) and `--squash-message`/`--message` for the commit message. `--auto-merge` is on by default, so a running pipeline makes it merge later, once the pipeline passes: say so, or pass `--auto-merge=false` if the user wants it merged now or not at all. For drupal.org, use `drupalorg.md`'s "Merge" instead.
- Rebase: `glab api --hostname <host> -X PUT "projects/:id/merge_requests/<iid>/rebase"`, then check `merge_requests/<iid>?include_rebase_in_progress=true` until `rebase_in_progress` is false and `merge_error` is null. Needs push access to the source branch; GitLab refuses it when `has_conflicts` is true.

## Release plan

A release is a milestone, in the project or one of its parent groups.

- Find it: `projects/:id/milestones?include_ancestors=true&per_page=100`, matching `title` (the version, or the milestone name), or `due_date` for a date.
- Items: `projects/:id/merge_requests?milestone=<title>&state=all&per_page=100` and `projects/:id/issues?milestone=<title>&state=all&per_page=100` (URL-encode the title).
- Create: `glab api --hostname <host> -X POST "projects/:id/milestones" -f title=<version>` (add `-f due_date=<date>` for a date), then set each item's milestone: `-X PUT "projects/:id/merge_requests/<iid>" -F milestone_id=<id>` (or `issues/<iid>`).
- Remove an item: the same `PUT` with `-F milestone_id=0`.

## Supported branches

The default branch (`default_branch` in `projects/:id`), plus release branches with recent releases (`projects/:id/releases` or tags), or named in the project's docs. Ask the user if it's unclear.

## Closing keywords

`Closes #<iid>` or `Fixes #<iid>` (a colon after the keyword is allowed) in the MR description closes the issue when the MR merges into the default branch, unless the project turned it off; a full issue URL also works. Merging into another branch doesn't close it.

## Security

- Private reporting: the project's `SECURITY.md`. Without one, a confidential issue (only project members can see it) is GitLab's usual channel: tell the user to create it with **This issue is confidential** checked, or `glab issue create -R <repo> --confidential`, after showing the text.
- If the reference for a GitLab-based host gives its own process (as `drupalorg.md` does), use that instead.

### Private security issues

Owned projects only. Security reports are usually confidential issues, which the normal issue fetch already returns to project members, with `confidential: true`. Not every confidential issue is a security report, so use the title, labels (e.g. `security`) and description to tell.

- In step 5, show confidential security issues in a **Private security issues** table first, above the others, and leave them out of the issue tables. Same columns as issues.
- Coordinated disclosure: never quote them or describe the vulnerability in public issues, MRs or commit messages. Before acting on a public issue or MR that touches the same code, say whether it could disclose the report.
- Fixes: an MR in the public project is visible to everyone, even when it links a confidential issue. Use GitLab's confidential merge request (from the issue's **Create confidential merge request**, which targets a private fork), or a branch in a private fork. Ask the user which.
- Comments on confidential issues stay confidential; comment as in "Actions".

## GitLab token permissions

- Read-only triage: a personal access token with `read_api` (plus `read_user`).
- Commenting, approving and closing: `api`.
- The user's role decides what they can do: approving needs a role the project's approval rules allow, and closing others' issues needs Reporter or higher.
- If a read call fails with a 401, 403 or 404 on a project the user can open, suggest checking the token's scopes before assuming the data doesn't exist.

## Reading CI results

The MR's `head_pipeline` (from `projects/:id/merge_requests/<iid>`) has `status`; `failed` is a failure. Failed jobs: `projects/:id/pipelines/<pipeline id>/jobs?scope[]=failed`. A job with `allow_failure` true doesn't block the MR: mention it, but don't call the MR failing for it. A job's log: `glab ci trace <job id> -R <repo>`.
