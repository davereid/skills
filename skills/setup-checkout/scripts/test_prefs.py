#!/usr/bin/env python3
"""Checks prefs.py. Run: python3 test_prefs.py"""

import io, json, os, sys, tempfile
from contextlib import redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prefs

with tempfile.TemporaryDirectory() as d:
    os.environ["XDG_CONFIG_HOME"] = d
    defaults = {"merge_trains_enabled": False, "x": 1}

    # No file: defaults, and get reports unset.
    assert prefs.load() == {}
    assert prefs.section("gitlab", "project", defaults) == defaults
    assert prefs.get("gitlab.project.x", {}) is None

    # set creates the file; JSON values are parsed, bare strings kept.
    prefs.main(["set", "gitlab.project.merge_trains_enabled", "true"])
    prefs.main(["set", "gitlab.project.x", "ask"])
    prefs.main(["set", "any.maintainer.timezone", "America/Chicago"])
    saved = json.loads(prefs.path().read_text())
    assert saved["gitlab"]["project"] == {"merge_trains_enabled": True, "x": "ask"}
    assert saved["any"]["maintainer"]["timezone"] == "America/Chicago"

    # Overlay: user value wins, "ask" keeps the default, unknown keys warn and are ignored.
    prefs.main(["set", "gitlab.project.typo", "1"])
    err = io.StringIO()
    with redirect_stderr(err):
        merged = prefs.section("gitlab", "project", defaults)
    assert merged == {"merge_trains_enabled": True, "x": 1}, merged
    assert "gitlab.project.typo" in err.getvalue()

    # A project's values override the user's for that project only; get falls back to the user's.
    pid = "git.drupalcode.org/project/example"
    prefs.main(["--project", pid, "set", "gitlab.project.x", "2"])
    with redirect_stderr(io.StringIO()):
        assert prefs.section("gitlab", "project", defaults, project=pid)["x"] == 2
        assert prefs.section("gitlab", "project", defaults)["x"] == 1
        assert prefs.section("gitlab", "project", defaults, project="other")["x"] == 1
    p = prefs.load()
    assert prefs.get("gitlab.project.x", p, pid) == 2
    assert prefs.get("gitlab.project.merge_trains_enabled", p, pid) is True
    assert prefs.get("gitlab.project.x", p) == "ask"

    # Bad keys and invalid JSON stop instead of guessing.
    for bad in (["set", "gitlab.project", "1"], ["set", "a..b", "1"]):
        try:
            prefs.main(bad)
            raise AssertionError(f"{bad} should fail")
        except SystemExit:
            pass
    prefs.path().write_text("{not json")
    try:
        prefs.load()
        raise AssertionError("invalid JSON should fail")
    except SystemExit:
        pass

print("ok")
