#!/usr/bin/env python3
"""Checks check_screenshots.py. Run: python3 test_check_screenshots.py"""

import os, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_screenshots.py')


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def write(root, path, text):
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    with open(os.path.join(root, path), 'w') as f:
        f.write(text)


def check(root):
    result = subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True)
    return result.returncode, result.stdout


with tempfile.TemporaryDirectory() as root:
    run('git', 'init', '-q', cwd=root)
    run('git', 'config', 'user.email', 'test@example.com', cwd=root)
    run('git', 'config', 'user.name', 'Test', cwd=root)
    run('git', 'config', 'commit.gpgsign', 'false', cwd=root)
    write(root, 'src/Form.php', 'one')
    write(root, 'docs/images/form.png', 'png')
    write(root, 'docs/images/screenshots.toml', '["form.png"]\nsources = ["src/Form.php"]\n["gone.png"]\nsources = ["src"]\n')
    run('git', 'add', '.', cwd=root)
    run('git', 'commit', '-qm', 'Add the form', cwd=root)

    code, out = check(root)
    assert code == 1 and out.strip() == 'gone.png: missing', out

    write(root, 'docs/images/screenshots.toml', '["form.png"]\nsources = ["src/Form.php"]\n')
    write(root, 'docs/images/extra.png', 'png')
    code, out = check(root)
    assert code == 1 and out.strip() == 'extra.png: not in docs/images/screenshots.toml', out

    os.remove(os.path.join(root, 'docs/images/extra.png'))
    code, out = check(root)
    assert code == 0 and out == '', out

    write(root, 'src/Form.php', 'two')
    code, out = check(root)
    assert code == 1 and 'form.png: sources have uncommitted changes' in out, out

    run('git', 'commit', '-qam', 'Change the form', cwd=root)
    code, out = check(root)
    assert code == 1 and 'form.png: sources changed since:' in out and 'Change the form' in out, out

    write(root, 'docs/images/form.png', 'new png')
    run('git', 'commit', '-qam', 'Retake the screenshot', cwd=root)
    code, out = check(root)
    assert code == 0, out

    # A variant shares its entry's sources and is listed by its own name.
    write(root, 'docs/images/screenshots.toml', '["form.png"]\nsources = ["src/Form.php"]\nvariants = { dark = "Dark mode." }\n')
    code, out = check(root)
    assert code == 1 and out.strip() == 'form-dark.png: missing', out

    write(root, 'docs/images/form-dark.png', 'png')
    run('git', 'add', '.', cwd=root)
    run('git', 'commit', '-qm', 'Add the dark screenshot', cwd=root)
    code, out = check(root)
    assert code == 0 and out == '', out

    write(root, 'src/Form.php', 'three')
    code, out = check(root)
    assert code == 1 and 'form.png: sources' in out and 'form-dark.png: sources' in out, out

print('OK')
