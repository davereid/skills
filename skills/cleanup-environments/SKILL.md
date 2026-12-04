---
name: cleanup-environments
description: Stop idle DDEV projects and remove stale Git worktrees after safety checks.
---

# Clean up environments

Frees up the machine when too many local environments pile up: stops DDEV projects that aren't in use, and removes Git worktrees (and their DDEV projects) whose work is finished or saved elsewhere. Nothing is stopped, removed or deleted until you approve it, and a worktree is only offered for removal when no work would be lost.

Arguments: optional. An age, such as `1h` or `3d`, for how long a worktree must have gone unchanged to count as idle (default `1d`), and directories to search for worktrees, besides the current repository's.

A sign it's needed: Docker fails to start a project with "all predefined address pools have been fully subnetted", which means too many projects are running.

## 1. List the environments

- **DDEV projects:** `ddev list`, with each project's status and directory.
- **Worktrees:** `git worktree list` in each repository you know of, and in the directories given as arguments, read the `gitdir:` line of every `.git` file one level down: a worktree's `.git` is a file that names its repository. This finds worktrees of repositories you didn't know about, such as one nested inside another project, which `git worktree list` in the main checkouts misses.
- For each worktree, note its repository, branch (or detached commit), the DDEV project whose directory it is, and when it last changed: the newest modification time of its tracked and untracked files, ignoring dependency and build folders (`vendor/`, `web/`, `node_modules/`, `.ddev/`).

## 2. Check each worktree

Check whether removing it would lose anything:

- **Uncommitted changes:** `git status --porcelain`. Untracked files that only the local setup created (`.ddev/`, `vendor/`, `web/`, scaffold files) don't count; anything else does.
- **Commits not on any remote:** `git rev-list --count HEAD --not --remotes`. A branch can be on another remote than `origin`, such as an issue fork, so check against every remote, after fetching them.
- **Its pull or merge request:** if its branch has one, whether it's open, merged or closed.
- **In use:** changed within the idle age, or a running DDEV project with recent activity. Ask before touching one that another session may be using.

Sort them into:

- **Safe to remove:** no uncommitted changes, no commits missing from a remote, and idle; or its branch has merged.
- **Keep:** anything with unsaved work or in use. Say what it holds (e.g. "2 commits not on any remote", "changes to `src/Foo.php`").

A commit that isn't on a remote may still be saved under another name, for example after a squash or rebase. To check, compare its changes with the remote branch it was rebased into (`git range-diff`, or look for the same methods and files). Only call it safe once you've shown that, and say how.

For DDEV projects that aren't worktrees, check their directory for code that exists nowhere else (such as a prototype module in `web/modules/custom/`) before offering to delete them; offer to stop them instead.

## 3. Propose

Show three tables:

1. Worktrees to remove, each with why it's safe, and its DDEV project.
2. Worktrees to keep, each with what it holds.
3. Running DDEV projects to stop (stopping keeps the database), and projects that aren't worktrees to delete, if any are safe to.

Ask which to apply.

## 4. Apply

Build each command's list from the approved items, naming each one; never reuse the list that was checked, which includes the ones to keep.

1. Delete each removed worktree's DDEV project first, while its directory still exists: `ddev delete -Oy <project>…` (`-O` skips the snapshot).
2. Remove each worktree: `git -C <repository> worktree remove <path>`. Add `--force` only when the check in step 2 showed its untracked files are all setup files.
3. Stop the approved projects: `ddev stop <project>…`.
4. Check the result with `ddev list` and `git worktree list`. Leave branches alone: removing a worktree keeps its branch, and deleting a branch is a separate decision.

## 5. Report

List what was stopped, removed and deleted, what was kept and why, and branches that are now safe to delete (merged, or saved on a remote), for you to decide on.
