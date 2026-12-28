#!/usr/bin/env python3
"""Checks prefs.py. Run: python3 test_prefs.py (Python 3.11 or later)"""

import io, os, sys, tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prefs

with tempfile.TemporaryDirectory() as d:
    os.environ["XDG_CONFIG_HOME"] = d
    defaults = {"merge_trains_enabled": False, "x": 1}

    # No file: defaults, and get reports unset.
    assert prefs.load() == {}
    assert prefs.section("gitlab", "project", defaults) == defaults
    out = io.StringIO()
    with redirect_stdout(out):
        prefs.main(["get", "gitlab.project.x"])
    assert out.getvalue() == "unset\n"

    prefs.path().parent.mkdir(parents=True)
    prefs.path().write_text("""
# Comments are fine: the file is edited by hand.
[gitlab.project]
merge_trains_enabled = true
x = "ask"
typo = 1

[any.maintainer]
timezone = "America/Chicago"

[projects."git.drupalcode.org/project/example".gitlab.project]
x = 2
""")

    # Overlay: user value wins, "ask" keeps the default, unknown keys warn and are ignored.
    err = io.StringIO()
    with redirect_stderr(err):
        assert prefs.section("gitlab", "project", defaults) == {"merge_trains_enabled": True, "x": 1}
        # A project's values override the user's for that project only.
        pid = "git.drupalcode.org/project/example"
        assert prefs.section("gitlab", "project", defaults, project=pid)["x"] == 2
        assert prefs.section("gitlab", "project", defaults, project="other")["x"] == 1
    assert "gitlab.project.typo" in err.getvalue()

    # get: the project's value, else the user's.
    p = prefs.load()
    assert prefs.get("gitlab.project.x", p, pid) == 2
    assert prefs.get("gitlab.project.merge_trains_enabled", p, pid) is True
    assert prefs.get("gitlab.project.x", p) == "ask"
    assert prefs.get("any.maintainer.timezone", p) == "America/Chicago"

    # Invalid TOML stops instead of guessing.
    prefs.path().write_text("[not toml")
    try:
        prefs.load()
        raise AssertionError("invalid TOML should fail")
    except SystemExit:
        pass

print("ok")
