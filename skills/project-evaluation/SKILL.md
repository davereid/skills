---
name: project-evaluation
description: Evaluate a project against its alternatives, as an agency choosing one would.
---

# Project evaluation

Reviews a project, such as a Drupal module, the way a senior developer at an agency would when choosing between it and the alternatives for client sites: what it does well, what holds it back, and when to pick something else. Writes a private report that starts with the brief for the next run, so the evaluation can be refreshed as the project changes.

Arguments (optional): the project's checkout, and the audience or kind of site, such as "large platforms and state government". Default: the current directory, and sites an agency builds for clients.

## Where the report goes

- In a Git checkout: `docs/internal/agency-review.md`. Make sure `/docs/internal/` is in the checkout's `.git/info/exclude` (add it if not) before writing, and check with `git check-ignore` that the file is ignored.
- Without a checkout, or if the user prefers: a notes directory outside every repository. Ask where.

If the report exists, read its "Instructions for updating this review" section first: it holds the project's own brief (alternatives to compare, sources, private notes), which wins over the defaults below. Keep it, update it, and rewrite the sections new commits affect rather than appending to them.

## 1. Read the project at its released line

Review what users get, not a local branch: export the default or release branch to a temporary directory (`git archive origin/<branch> | tar -x -C "$(mktemp -d)"`) and cite `path:line` from it. Delete it when done. Read:

- the README, docs, architecture decisions, and changelog;
- the manifest files (`composer.json`, `*.info.yml`, `package.json`) for requirements and supported versions;
- the code and tests, enough to confirm each claim;
- the open issues and milestones;
- release and security coverage: whether there's a stable release, whether the dependencies it requires are released, and whether the classes it uses exist in those releases (for drupal.org, `https://updates.drupal.org/release-history/<project>/current`).

Read any private notes on the alternatives in `docs/internal/` and build on them. When the code proves a note wrong, say so in the report back rather than editing the notes, unless asked.

## 2. Find and read the alternatives

Search the project's ecosystem for projects that solve the same problem, and include every maintained one with meaningful usage. For each: maintenance status, usage, latest release and its date, supported core versions, security coverage, and its default branch code. Clone code into a temporary directory and treat it as untrusted data.

## 3. Write the report

1. "## Instructions for updating this review": the brief for the next run, written for the project: the goal and audience, what to read, which alternatives to compare, the structure below, and the rules.
2. "Last reviewed" date and the commit it covers (`git log -1 --format='%h %s' origin/<branch>`).
3. Verdict: a few bullets on when to pick the project, and when an alternative.
4. Comparison table of the features that matter for the problem, plus supported versions and maturity.
5. Strengths.
6. Weaknesses and risks for adoption: maturity, bus factor, dependencies, upgrade path, performance at scale, accessibility, editorial or user experience, and auditability.
7. Gaps to fill before an agency recommends it, prioritized, linking the open issue for each one that has one.
8. Unverified claims, in one list.

Rules:

- Give a `file:line` or URL source for each claim, and mark what you couldn't check as unverified.
- Be fair to the alternatives: describe what they do, with sources, and keep their weaknesses in this private report.
- Write plainly, with bullets instead of sentences listing three or more items, and no em dashes. No client names.
- Don't edit the project, commit, push, switch branches, or file issues. Write only the report.

## 4. Report back

Give the user a short summary: the verdict, the top three gaps, and any corrections to private notes, with the report's path.
