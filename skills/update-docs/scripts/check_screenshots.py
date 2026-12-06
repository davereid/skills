#!/usr/bin/env python3
"""Lists docs screenshots that are missing, unlisted or older than their code.

Reads docs/images/screenshots.toml from the project root (the current
directory, or the one given):

    ["index-layout-builder-form-actions-after.png"]
    url = "/node/1/layout"
    setup = "Claro as the default theme; layout_builder_form_actions on."
    sources = ["src/Hook/LayoutBuilderHooks.php"]
    variants = { "dark" = "Dark mode." }

Each variant is another image of the same screen, named with its suffix
(index-layout-builder-form-actions-after-dark.png), with the same sources.

A screenshot is out of date when a commit since its own last commit, or an
uncommitted change, touches one of its sources (paths or git pathspecs).
Exits 1 when any screenshot needs attention.

Usage: python3 check_screenshots.py [project root]
"""

import os, subprocess, sys, tomllib

IMAGES = os.path.join('docs', 'images')
MANIFEST = os.path.join(IMAGES, 'screenshots.toml')


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout.strip()


def problem(name, entry):
    image = os.path.join(IMAGES, name)
    sources = entry.get('sources') or []
    if not os.path.exists(image):
        return 'missing'
    if not sources:
        return 'no sources listed'
    if git('status', '--porcelain', '--', *sources):
        return 'sources have uncommitted changes'
    last = git('log', '-1', '--format=%H', '--', image)
    if not last:
        # Not committed yet: taken with the current code.
        return None
    newer = git('log', '--format=%h %s', f'{last}..HEAD', '--', *sources)
    return 'sources changed since: ' + '; '.join(newer.splitlines()) if newer else None


def main():
    if len(sys.argv) > 1:
        os.chdir(sys.argv[1])
    if not os.path.exists(MANIFEST):
        print(f'No {MANIFEST}: nothing to check.')
        return 0
    with open(MANIFEST, 'rb') as f:
        manifest = tomllib.load(f)
    images = {}
    for name, entry in manifest.items():
        images[name] = entry
        stem, ext = os.path.splitext(name)
        for suffix in entry.get('variants') or {}:
            images[f'{stem}-{suffix}{ext}'] = entry
    found = 0
    for name, entry in images.items():
        if message := problem(name, entry):
            print(f'{name}: {message}')
            found += 1
    listed = set(images)
    for name in sorted(os.listdir(IMAGES)):
        if name.endswith(('.png', '.jpg', '.gif', '.webp')) and name not in listed:
            print(f'{name}: not in {MANIFEST}')
            found += 1
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
