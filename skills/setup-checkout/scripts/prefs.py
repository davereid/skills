#!/usr/bin/env python3
"""Read and write the user's maintainer preferences.

Usage:
  scripts/prefs.py [--project <id>] get <provider>.<section>[.<key>]   prints the JSON value, or "unset"
  scripts/prefs.py [--project <id>] set <provider>.<section>.<key> <json value or "ask">
  scripts/prefs.py show                                                  prints the whole file

A project's id is its repository's host and path, as in its remote URL:
`github.com/<owner>/<repo>` or `git.drupalcode.org/project/<name>`. Its values,
under `projects.<id>`, override the user's for that project only, e.g. to turn
something off (`any.adr.enabled false`) for one module.

The file is `$XDG_CONFIG_HOME/maintainer-skills/preferences.json` (default
`~/.config/maintainer-skills/preferences.json`), shared by every skill that
reads it. It's grouped by provider (`any`, `github`, `gitlab`, `drupalorg`),
then by section; keys inside a section are the provider's own API or CI names.
A value of "ask" means the skill asks every time. `references/preferences.md`
lists the keys, their questions and recommended values.

Audit scripts import `section()`, which overlays the user's values on the
script's own defaults.
"""
import json
import os
import sys
from pathlib import Path

ASK = "ask"


def path():
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "maintainer-skills" / "preferences.json"


def load():
    """Return the user's preferences, {} if there's no file; exit on invalid JSON."""
    p = path()
    try:
        return json.loads(p.read_text())
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        sys.exit(f"{p}: invalid JSON: {e}")


def section(provider, name, defaults, prefs=None, project=None):
    """Return defaults overlaid with the user's provider.name values, then the project's.

    "ask" keeps the value underneath: the agent asks before running the script.
    Keys the defaults don't have are reported and ignored.
    """
    prefs = load() if prefs is None else prefs
    layers = [prefs, prefs.get("projects", {}).get(project, {})] if project else [prefs]
    merged = dict(defaults)
    for layer in layers:
        for key, value in layer.get(provider, {}).get(name, {}).items():
            if key not in defaults:
                print(f"warning: unknown preference {provider}.{name}.{key} ignored", file=sys.stderr)
            elif value != ASK:
                merged[key] = value
    return merged


def get(key, prefs, project=None):
    """Return the project's value for key if it has one, else the user's, else None."""
    for root in ([prefs.get("projects", {}).get(project, {})] if project else []) + [prefs]:
        value = root
        for part in key.split("."):
            if not isinstance(value, dict) or part not in value:
                value = None
                break
            value = value[part]
        if value is not None:
            return value
    return None


def set_value(key, value, project=None):
    parts = key.split(".")
    if len(parts) != 3 or not all(parts):
        sys.exit(f"key must be <provider>.<section>.<key>, got {key!r}")
    prefs = load()
    root = prefs.setdefault("projects", {}).setdefault(project, {}) if project else prefs
    root.setdefault(parts[0], {}).setdefault(parts[1], {})[parts[2]] = value
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    # Write then rename, so a failed write never leaves a half-written file.
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(prefs, indent=2, sort_keys=True) + "\n")
    tmp.replace(p)


def main(args):
    project = None
    if args[:1] == ["--project"] and len(args) > 1:
        project, args = args[1], args[2:]
    if args[:1] == ["show"] and len(args) == 1:
        print(json.dumps(load(), indent=2, sort_keys=True))
    elif args[:1] == ["get"] and len(args) == 2:
        value = get(args[1], load(), project)
        print("unset" if value is None else json.dumps(value))
    elif args[:1] == ["set"] and len(args) == 3:
        try:
            value = json.loads(args[2])
        except json.JSONDecodeError:
            value = args[2]  # a bare string such as ask or America/Chicago
        set_value(args[1], value, project)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
