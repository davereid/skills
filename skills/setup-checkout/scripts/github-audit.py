#!/usr/bin/env python3
"""Check GitHub repositories against a standard set of settings and rulesets.

Usage: scripts/github-audit.py owner/repo [owner/repo ...]

Needs `gh` logged in to github.com, with admin access to each repository.
Only reads; prints one line per deviation, or "consistent".

The standard, as `standard()` below encodes it:
- Squash merges only, titled and described from the PR; branches deleted after
  merge; Wiki and Projects off.
- Actions pinned to full commit SHAs; a read-only default token that can open
  and approve PRs; approval required only for first-time contributors who
  are new to GitHub (public repositories only), which is safe while workflows
  run fork PRs without secrets or write access.
- A ruleset named `main` on the default branch and every `<N>.x` branch:
  no deletion or force pushes, a squash-merged PR for every change (code
  owner approval and resolved threads required; stale approvals aren't
  dismissed and the last push needs no separate approval; only repository
  admins may bypass, and only when merging a PR, so a sole code owner can
  merge their own PRs), and no required checks.
- `.github/CODEOWNERS` on the default branch, naming the logged-in user
  (GitHub reads it before a root file, which a GitLab mirror can keep).
- With a `renovate.json` on the default branch: it extends `:semanticCommits`
  (Conventional Commit titles); Dependabot alerts on (Renovate
  reads them) and Dependabot security updates off (they'd duplicate Renovate's).
- Required checks only in rulesets named `ci` or `ci-<branch>`, with no bypass
  list, so a bypassed review still needs passing jobs: from GitHub Actions,
  without requiring branches to be up to date (auto-merge never updates a
  branch, and personal accounts have no merge queue), and including
  "Conventional Commits" on every checked branch. No classic branch protection.
- Every checked branch has the title check workflow (TITLE_CHECK; by default
  `.github/workflows/pr-title.yml`) with a job named
  "Conventional Commits" and no filters on `pull_request`.

These are defaults: the user's preferences file overrides them (`prefs.py`,
github.* sections named below).
"""
import base64
import json
import re
import subprocess
import sys

from types import SimpleNamespace

from prefs import section

# Repository admins (role 5) may bypass, but only when merging a PR, never by pushing.
ADMIN_BYPASS = {"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request"}
ACTIONS_APP = 15368
MAJOR_BRANCH = re.compile(r"^\d+\.x$")


def standard(repo):
    """Return the settings to check: the defaults, with the user's preferences for this repository."""
    def pref(name, defaults):
        return section("github", name, defaults, project=f"github.com/{repo}")

    codeowners = pref("codeowners", {"enabled": True})
    return SimpleNamespace(
        REPO_SETTINGS=pref("repo", {
            "allow_squash_merge": True,
            "allow_merge_commit": False,
            "allow_rebase_merge": False,
            "squash_merge_commit_title": "PR_TITLE",
            "squash_merge_commit_message": "PR_BODY",
            "delete_branch_on_merge": True,
            "has_wiki": False,
            "has_projects": False,
        }),
        ACTIONS=pref("actions", {"enabled": True, "sha_pinning_required": True}),
        WORKFLOW=pref("workflow", {"default_workflow_permissions": "read", "can_approve_pull_request_reviews": True}),
        FORK_APPROVAL=pref("fork_pr", {"approval_policy": "first_time_contributors_new_to_github"})["approval_policy"],
        # The workflow that checks PR titles are Conventional Commits, and its job (the required check's name).
        TITLE_CHECK=pref("title_check", {"enabled": True, "workflow": "pr-title.yml", "job": "Conventional Commits"}),
        MAIN_RULESET=pref("ruleset_main", {"admin_bypass": True}),
        REQUIRED_CHECKS=pref("required_checks", {"strict_required_status_checks_policy": False}),
        CODEOWNERS=codeowners,
        # Not `*.x`, which also matches release-please's `release-please--branches--1.x`.
        RELEASE_BRANCHES=pref("release_branches", {"enabled": True, "pattern": "[0-9]*.x"}),
        PR_PARAMS=pref("ruleset_pull_request", {
            "required_approving_review_count": 1,
            "dismiss_stale_reviews_on_push": False,
            # Code owner review needs a CODEOWNERS file, so it follows that preference unless set.
            "require_code_owner_review": codeowners["enabled"],
            "require_last_push_approval": False,
            "required_review_thread_resolution": True,
            "allowed_merge_methods": ["squash"],
        }),
    )


def gh(path):
    """Return parsed JSON for a GET, or None on 404."""
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode:
        # 404: not set; "Upgrade": a private repo without GitHub Pro can't have it.
        if "404" in r.stdout + r.stderr or "Upgrade to GitHub Pro" in r.stderr:
            return None
        sys.exit(f"gh api {path} failed: {r.stderr.strip()}")
    # Some endpoints answer 204 with no body, e.g. vulnerability-alerts when enabled.
    return json.loads(r.stdout) if r.stdout.strip() else {}


def compare(prefix, actual, expected, out):
    for key, want in expected.items():
        if actual.get(key) != want:
            out.append(f"{prefix}{key} is {actual.get(key)!r}, expected {want!r}")


def audit(repo):
    s = standard(repo)
    out = []
    info = gh(f"repos/{repo}")
    default = info["default_branch"]
    compare("setting ", info, s.REPO_SETTINGS, out)
    compare("actions ", gh(f"repos/{repo}/actions/permissions"), s.ACTIONS, out)
    compare("workflow token ", gh(f"repos/{repo}/actions/permissions/workflow"), s.WORKFLOW, out)
    # Private repos have a different fork PR setting; this one applies to public repos only.
    fork = {} if info["private"] else gh(f"repos/{repo}/actions/permissions/fork-pr-contributor-approval") or {}
    if not info["private"] and fork.get("approval_policy") != s.FORK_APPROVAL:
        out.append(f"fork PR approval is {fork.get('approval_policy')!r}, expected {s.FORK_APPROVAL!r}")

    # Renovate opens security PRs from Dependabot alerts; Dependabot's own security PRs would duplicate them.
    renovate = gh(f"repos/{repo}/contents/renovate.json?ref={default}")
    if renovate:
        config = json.loads(base64.b64decode(renovate["content"]))
        # Without it, Renovate's titles fail the required "Conventional Commits" check.
        if ":semanticCommits" not in config.get("extends", []) and config.get("semanticCommits") != "enabled":
            out.append("renovate.json doesn't extend ':semanticCommits', so its PR titles fail the Conventional Commits check")
        if gh(f"repos/{repo}/vulnerability-alerts") is None:
            out.append("Dependabot alerts are off, so Renovate can't open security updates")
        if (gh(f"repos/{repo}/automated-security-fixes") or {}).get("enabled"):
            out.append(f"Dependabot security updates are on alongside Renovate: gh api -X DELETE repos/{repo}/automated-security-fixes")

    branches = [b["name"] for b in gh(f"repos/{repo}/branches?per_page=100")]
    majors = [b for b in branches if MAJOR_BRANCH.match(b)]
    release_ref = f"refs/heads/{s.RELEASE_BRANCHES['pattern']}"
    for b in [default] + majors:
        if gh(f"repos/{repo}/branches/{b}/protection") is not None:
            out.append(f"{b}: has classic branch protection")

    rulesets = {}
    for summary in gh(f"repos/{repo}/rulesets") or []:
        rs = gh(f"repos/{repo}/rulesets/{summary['id']}")
        rulesets[rs["name"]] = rs
        if rs["enforcement"] != "active":
            out.append(f"ruleset {rs['name']}: enforcement is {rs['enforcement']}")
        # Only `main` may let admins skip review (merging through a PR), so a sole code owner can merge their own PRs.
        # `release-branches` lets only admins create release branches, so its bypass is always.
        if rs["name"] == "main":
            allowed = [ADMIN_BYPASS] if s.MAIN_RULESET["admin_bypass"] else []
        elif rs["name"] == "release-branches" and s.RELEASE_BRANCHES["enabled"]:
            allowed = [{**ADMIN_BYPASS, "bypass_mode": "always"}]
        else:
            allowed = []
        bypass = [{k: a.get(k) for k in ADMIN_BYPASS} for a in rs.get("bypass_actors") or []]
        if bypass != allowed:
            out.append(f"ruleset {rs['name']}: bypass list is {bypass}, expected {allowed}")
        for rule in rs["rules"]:
            if rule["type"] == "required_status_checks":
                p = rule["parameters"]
                strict = bool(p.get("strict_required_status_checks_policy"))
                if strict != s.REQUIRED_CHECKS["strict_required_status_checks_policy"]:
                    out.append(f"ruleset {rs['name']}: strict_required_status_checks_policy is {strict}, expected {not strict}")
                for c in p["required_status_checks"]:
                    if c.get("integration_id") != ACTIONS_APP:
                        out.append(f"ruleset {rs['name']}: check {c['context']!r} isn't limited to GitHub Actions")

    main = rulesets.get("main")
    if not main:
        out.append("no 'main' ruleset")
    else:
        include = main["conditions"]["ref_name"]["include"]
        # Release branches are covered before the first one exists, so a new one needs no settings change.
        want_include = ["~DEFAULT_BRANCH"] + ([release_ref] if s.RELEASE_BRANCHES["enabled"] else [])
        if sorted(include) != sorted(want_include):
            out.append(f"ruleset main: applies to {include}, expected {want_include}")
        types = {r["type"]: r for r in main["rules"]}
        for t in ("deletion", "non_fast_forward", "pull_request"):
            if t not in types:
                out.append(f"ruleset main: missing rule {t}")
        if "pull_request" in types:
            compare("ruleset main pull_request ", types["pull_request"]["parameters"], s.PR_PARAMS, out)
        if "required_status_checks" in types:
            out.append("ruleset main: has required checks, which its bypass skips; move them to a ci ruleset")
        extra = set(types) - {"deletion", "non_fast_forward", "pull_request", "required_status_checks"}
        if extra:
            out.append(f"ruleset main: extra rules {sorted(extra)}")
    # Code owner review needs a CODEOWNERS file; GitHub reads `.github/` first.
    # With CODEOWNERS off, leave any existing file alone.
    if s.CODEOWNERS["enabled"]:
        me = gh("user")["login"]
        owners = gh(f"repos/{repo}/contents/.github/CODEOWNERS?ref={default}")
        if not owners:
            out.append(f"CODEOWNERS: no .github/CODEOWNERS on {default}")
        elif f"@{me}".lower() not in base64.b64decode(owners["content"]).decode().lower():
            out.append(f"CODEOWNERS: doesn't name @{me}")
    if s.RELEASE_BRANCHES["enabled"]:
        rb = rulesets.get("release-branches")
        if not rb:
            out.append(f"no 'release-branches' ruleset limiting who can create {release_ref}")
        else:
            if rb["conditions"]["ref_name"]["include"] != [release_ref]:
                out.append(f"ruleset release-branches: applies to {rb['conditions']['ref_name']['include']}, expected [{release_ref!r}]")
            if "creation" not in {r["type"] for r in rb["rules"]}:
                out.append("ruleset release-branches: missing rule creation")
    names = "main, ci, ci-<branch>" + (", release-branches" if s.RELEASE_BRANCHES["enabled"] else "")
    for name in rulesets:
        if name == "release-branches" and s.RELEASE_BRANCHES["enabled"]:
            continue
        if name != "main" and not (name == "ci" or name.startswith("ci-")):
            out.append(f"ruleset {name}: not a standard name ({names})")

    # Every required check must be reported by the branch it applies to.
    wf_file, job = s.TITLE_CHECK["workflow"], s.TITLE_CHECK["job"]
    for b in [default] + majors if s.TITLE_CHECK["enabled"] else []:
        rules = gh(f"repos/{repo}/rules/branches/{b}") or []
        required = {c["context"] for r in rules if r["type"] == "required_status_checks"
                    for c in r["parameters"]["required_status_checks"]}
        if job not in required:
            out.append(f"{b}: {job!r} isn't a required check")
        wf = gh(f"repos/{repo}/contents/.github/workflows/{wf_file}?ref={b}")
        if not wf:
            out.append(f"{b}: no .github/workflows/{wf_file}")
        else:
            text = base64.b64decode(wf["content"]).decode()
            if f"name: {job}" not in text:
                out.append(f"{b}: {wf_file} has no job named {job!r}")
            if re.search(r"pull_request:\s*\n\s+(paths|paths-ignore|branches|branches-ignore):", text):
                out.append(f"{b}: {wf_file} filters pull_request")
    return out


if __name__ == "__main__":
    for repo in sys.argv[1:]:
        problems = audit(repo)
        print(f"== {repo}: {'consistent' if not problems else f'{len(problems)} deviation(s)'}")
        for p in problems:
            print(f"  - {p}")
