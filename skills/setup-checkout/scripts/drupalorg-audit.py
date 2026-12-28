#!/usr/bin/env python3
"""Check drupal.org projects' GitLab settings against a standard.

Usage: scripts/drupalorg-audit.py [project ...]

With no arguments, checks every drupal.org project where the logged-in user is
a Maintainer on git.drupalcode.org. Needs `glab` logged in to that host.
Only reads: drupal.org refuses settings changes through the API, so each
deviation is printed with the settings page to change it in.

The standard:
- Unresolved threads block merging ("All threads must be resolved"; SETTINGS).
- Merge trains are off (SETTINGS): a contrib project rarely has merges queued
  at once, and a train reruns the whole pipeline before each merge.
- Merge request titles must be Conventional Commits (SETTINGS), since the
  title becomes the merge commit's first line.
- Each protected branch (the default and the release branches) has an active
  pipeline schedule, so it's tested weekly even without commits, between late
  Sunday and early Monday, before the work week. A missing one is printed with
  a suggested time in that window, spread by project and branch (`cron()`).
- The default branch is protected.
- No `CODEOWNERS` at the root of the default or protected branches: only
  maintainers can merge, so the merge is the review. Code owner approval may
  stay on, since it does nothing without one.
- A project with a `.gitlab-ci.yml` has a masked, hidden, unprotected `COMPOSER_AUTH`
  CI/CD variable, so `composer` jobs don't share GitHub's anonymous rate limit.
  Only the variable's settings are read, never its value.

These are defaults: the user's preferences file overrides them (`prefs.py`,
sections gitlab.project, gitlab.approvals, gitlab.schedule, gitlab.codeowners
and drupalorg.ci).
"""
import fnmatch
import json
import subprocess
import sys
import zlib
from urllib.parse import quote

from types import SimpleNamespace

from prefs import section

HOST = "git.drupalcode.org"


def standard(name):
    """Return the settings to check: the defaults, with the user's preferences for this project."""
    def pref(section_name, defaults):
        return section("gitlab", section_name, defaults, project=f"{HOST}/project/{name}")

    # Weekly schedules run in a window starting Sunday 22:00 (cron weekday 0), for 8 hours.
    # cron_timezone isn't checked here; the agent uses it when creating a schedule.
    schedule = pref("schedule", {"enabled": True, "window_start": [0, 22], "window_hours": 8, "cron_timezone": None})
    start, minutes = schedule["window_start"][1] * 60, schedule["window_hours"] * 60
    days = {str((schedule["window_start"][0] + m // (24 * 60)) % 7) for m in range(start, start + minutes, 60)}
    if "0" in days:
        days.add("7")  # cron accepts 7 for Sunday too
    return SimpleNamespace(
        SETTINGS=pref("project", {
            "only_allow_merge_if_all_discussions_are_resolved": True,
            "merge_trains_enabled": False,
            "merge_request_title_regex": r"^(feat|fix|docs|test|refactor|chore|ci|build|perf|revert)(\([^)]+\))?!?: .+",
            "merge_request_title_regex_description": 'Use a Conventional Commit title, e.g. "fix: #1234567 Prevent duplicate log messages"',
        }),
        APPROVALS=pref("approvals", {"merge_requests_author_approval": True}),
        SCHEDULE=schedule,
        SCHEDULE_DAYS=days,
        CODEOWNERS=pref("codeowners", {"enabled": False}),
        # The other drupalorg.ci keys are checked by hand, so they're listed only
        # to keep section() from warning about them.
        CI=section("drupalorg", "ci", {"composer_auth": True, "composer_auth_token_env": None, "cspell_dictionary": None, "test_other_versions": None},
                   project=f"{HOST}/project/{name}"),
    )


def cron(s, name, branch):
    """Return a weekly cron time in the window, stable for each project and branch.

    Spreading schedules out keeps them from all hitting drupal.org's runners at
    once, and a hash rather than random gives the same answer on every audit.
    """
    start = s.SCHEDULE["window_start"][1] * 60
    offset = start + zlib.crc32(f"{name}:{branch}".encode()) % (s.SCHEDULE["window_hours"] * 60)
    day = (s.SCHEDULE["window_start"][0] + offset // (24 * 60)) % 7
    return f"{offset % 60} {offset // 60 % 24} * * {day}"


def glab(path, paginate=False, missing_ok=False, raw=False):
    """Return parsed JSON (text if raw) for a GET, None on a 404 if missing_ok, else exit."""
    cmd = ["glab", "api", "--hostname", HOST, path]
    if paginate:
        cmd.insert(2, "--paginate")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        if missing_ok and "404" in r.stdout + r.stderr:
            return None
        sys.exit(f"glab api {path}: {r.stderr.strip()}")
    if raw:
        return r.stdout
    if not paginate:
        return json.loads(r.stdout)
    # --paginate prints one JSON array per page, one after another.
    pages, pos, dec = [], 0, json.JSONDecoder()
    while pos < len(r.stdout.rstrip()):
        page, pos = dec.raw_decode(r.stdout, pos)
        pages.append(page)
        while pos < len(r.stdout) and r.stdout[pos].isspace():
            pos += 1
    return pages


def projects(names):
    if names:
        return [glab("projects/" + quote(f"project/{n}", safe="")) for n in names]
    pages = glab("projects?membership=true&min_access_level=40&per_page=100&simple=false", paginate=True)
    return [p for page in pages for p in page if p["namespace"]["full_path"] == "project"]


def check(p):
    """Yield one line per deviation from the standard."""
    name, pid = p["path"], quote(f"project/{p['path']}", safe="")
    url = f"https://{HOST}/project/{name}/-/settings"
    std = standard(name)
    for key, want in std.SETTINGS.items():
        if key == "merge_request_title_regex_description" and not std.SETTINGS["merge_request_title_regex"]:
            continue  # no title format, so no description to check
        if key == "merge_request_title_regex" and not want and not p.get(key):
            continue  # "" in TOML (which has no null) and GitLab's null both mean no format
        if p.get(key) != want:
            yield f"{key} is {p.get(key)!r}, want {want!r}: {url}/merge_requests"
    approvals = glab(f"projects/{pid}/approvals")
    for key, want in std.APPROVALS.items():
        if approvals.get(key) != want:
            yield f"{key} is {approvals.get(key)!r}, want {want!r}: {url}/merge_requests"
    if not p.get("issues_enabled"):
        yield ("issues are in drupal.org's issue queue, not GitLab work items: request the move on"
               " https://git.drupalcode.org/project/drupalorg/-/work_items/3409678")

    branch = p["default_branch"]
    protected = {b["name"]: b for b in glab(f"projects/{pid}/protected_branches")}
    schedules_url = f"https://{HOST}/project/{name}/-/pipeline_schedules"
    scheduled = {}
    for page in glab(f"projects/{pid}/pipeline_schedules?per_page=100", paginate=True):
        for s in page:
            if s["active"]:
                scheduled[s["ref"].removeprefix("refs/heads/")] = s["cron"]
    for b in sorted({branch} | {n for n in protected if "*" not in n}) if std.SCHEDULE["enabled"] else []:
        if b not in scheduled:
            yield f"{b} has no active pipeline schedule, suggest '{cron(std, name, b)}': {schedules_url}"
        elif scheduled[b].split()[4] not in std.SCHEDULE_DAYS:
            yield f"{b}'s schedule '{scheduled[b]}' isn't in the weekly window, suggest '{cron(std, name, b)}': {schedules_url}"

    # GitLab protects branches through wildcard rules too, such as `*.x`.
    if not any(fnmatch.fnmatchcase(branch, rule) for rule in protected):
        yield f"default branch {branch} isn't protected: {url}/repository"
    # Code owner approval does nothing on a branch without CODEOWNERS.
    for b in sorted({branch} | {n for n in protected if "*" not in n}):
        found = glab(f"projects/{pid}/repository/files/CODEOWNERS/raw?ref={quote(b, safe='')}", missing_ok=True, raw=True) is not None
        if found and not std.CODEOWNERS["enabled"]:
            yield f"CODEOWNERS at the root of {b}: remove it in a merge request"
        elif not found and std.CODEOWNERS["enabled"]:
            yield f"no CODEOWNERS at the root of {b}: add one in a merge request"

    has_ci = glab(f"projects/{pid}/repository/files/.gitlab-ci.yml?ref={quote(branch, safe='')}", missing_ok=True) is not None
    if std.CI["composer_auth"] and has_ci:
        # Only the settings: never print or keep a variable's value.
        variables = {v["key"]: v for v in glab(f"projects/{pid}/variables?per_page=100")}
        auth = variables.get("COMPOSER_AUTH")
        if auth is None:
            yield f"no COMPOSER_AUTH variable for composer jobs' GitHub downloads: {url}/ci_cd"
        else:
            if not (auth.get("masked") and auth.get("hidden")):
                yield f"COMPOSER_AUTH isn't masked and hidden, so its token can be read back: {url}/ci_cd"
            if auth.get("protected"):
                yield f"COMPOSER_AUTH is protected, so merge request pipelines don't get it: {url}/ci_cd"


def main():
    found = 0
    for p in sorted(projects(sys.argv[1:]), key=lambda p: p["path"]):
        for line in check(p):
            found += 1
            print(f"{p['path']}: {line}")
    if not found:
        print("consistent")


if __name__ == "__main__":
    main()
