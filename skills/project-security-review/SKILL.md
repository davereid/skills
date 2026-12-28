---
name: project-security-review
description: Private security review of a project you maintain, saved for repeat runs.
---

# Project security review

Tries to break a project you maintain, such as a Drupal module: finds ways a user can do more than their permissions allow, or an attacker can harm a site. It attacks only a local development site, and writes the findings to a private file that starts with the brief for the next run, so the review can be repeated after the code changes.

Arguments (optional): the project's checkout, and a focus, such as "access" or "since the last review". Default: the current directory, everything.

Never post findings anywhere public: no issues, comments, commit messages, merge requests, or chat in public channels. Report a vulnerability in a release that has security coverage through the project's private security process, such as the [Drupal Security Team](https://www.drupal.org/drupal-security-team/security-team-procedures)'s, and let the maintainer decide what to do with one in a development-only release.

## Where the report goes

- In a Git checkout: `docs/internal/security-review.md`. Make sure `/docs/internal/` is in the checkout's `.git/info/exclude` (add it if not) before writing, and check with `git check-ignore` that the file is ignored.
- Without a checkout, or if the user prefers: a notes directory outside every repository. Ask where.

If the report exists, read its "Instructions for repeating this review" section first: it holds the project's own brief (files to read, attackers, site setup, known traps), which wins over the defaults below. Keep it, and update it with anything this run learned.

## 1. Scope and threat model

Read the project's `AGENTS.md` or contributing docs, its architecture decisions, and the code that decides access: permissions, routes and their access checks, entity access handlers, forms, queue workers and cron, Views or list plugins, CLI commands, importers, hooks, JavaScript, and templates. Read the dependencies' code it relies on for access, too.

List the attackers, from least to most trusted. For a Drupal module, at least:

- anonymous users;
- authenticated users with none of the project's permissions;
- users with some of its permissions but not access to the content or action involved;
- users whose access changes after they acted (role removed, account blocked or cancelled, content moved to a state they can't use), when the project does work later on their behalf.

## 2. Set up the test site

- Use only the checkout's local development site, such as its DDEV project. Never attack a shared, staging, or production site.
- Before starting, note what's there (the highest user, content, and project entity IDs) and name everything you create with a prefix, such as `sectest_` or "SECTEST", so it can all be removed.
- Don't run cron or the project's own run commands while the site holds someone else's due work: it would run. On Drupal, Automated Cron also runs on web requests: save `system.cron_last`, set it to now while testing, and restore it at the end.
- Access results are often cached for the length of a process: test each "access changed" case in a fresh process.
- Keep scripts and test probes outside the checkout (a temporary directory, or the container's `/tmp`). On Drupal, a kernel-test probe in the project's test namespace can extend its test base classes and runs without touching the site's tables.
- Don't change tracked files, and don't commit.

## 3. Attack

Try at least these, and anything else the code suggests:

- Access bypass on every route and on each entity: view, create, update, delete, the lists, Views, and JSON:API or REST when enabled.
- Every other way out of the project's data (serializers, GraphQL, Views handlers, tokens, optional submodules): compare its access checks with the rendered page's.
- Writes through JSON:API or REST as well as forms: whatever only the form enforces, such as text formats, allowed values, and allowed references.
- JavaScript that puts stored values into the page (`innerHTML`), and stored arrays that reach a render array.
- Privilege escalation through work that runs later as another user: role changes, publishing, workflow transitions.
- Insecure direct object references: IDs, entity types, languages, and bundles in requests or stored fields.
- Getting changes through that a safeguard should stop.
- Cross-site scripting in labels, user names, messages, and list or Views output.
- Cross-site request forgery on state-changing routes, SQL injection, and open redirects (such as through `destination`).
- Cache poisoning, or information disclosure through cacheability metadata.
- Race conditions in queueing, locking, and claiming work.
- Denial of service through mass input.
- Tampering with or unsafe deserialization of stored configuration.

Prove each finding on the site or with a probe where you can. Say when a finding comes from reading the code only.

## 4. Rate

- Use the project's risk scale. For Drupal, the [security risk levels](https://www.drupal.org/drupal-security-team/security-risk-levels-defined): add the six scores (AC, A, CI, II, E, TD) with a script, not by hand. 0 to 4 is Not critical, 5 to 9 Less critical, 10 to 14 Moderately critical, 15 to 19 Critical, and 20 to 25 Highly critical.
- Anything that needs a permission marked `restrict access: true` (or the project's equivalent for trusted users) isn't a vulnerability. List it under "Hardening (restricted permissions)" as something to fix.

## 5. Write the report

1. "## Instructions for repeating this review": the brief for the next run, written for the project: scope, attackers, what to read, how to use the site safely, the rating rules, and traps this run hit.
2. The commit reviewed (`git rev-parse --short HEAD`, and the branch) and the date.
3. Findings, most severe first. For each: title, severity and its six scores, the permissions the attacker needs, steps to reproduce, file and line, the proof (or "not reproduced, from code reading"), and a suggested fix.
4. "Hardening (restricted permissions)".
5. Behavior to confirm: things that look intended but could surprise a site owner.
6. What was tried and held up, briefly, so the next run knows what's covered.
7. What wasn't checked.

Write plainly, with bullets instead of sentences listing three or more items, and no em dashes.

## 6. Clean up and report back

Remove everything you created on the site (users, roles, content, project entities, configuration, log rows, sessions) and restore any state you changed. List anything left.

Then give the user a short summary: the count of findings by severity, one line for each finding above Not critical, and the report's path.
