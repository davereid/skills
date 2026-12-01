#!/usr/bin/env python3
"""Checks readme2html.py. Run: python3 test_readme2html.py"""

import os, subprocess, sys, tempfile

README = """# Example

Example adds *one* thing, and **another**, like `a*b*c` and _this_.


## Table of contents

- Requirements


## Requirements

This module requires no modules outside Drupal core.


## Installation

Install as you would normally install a contributed Drupal module. For further information, see [Installing Drupal Modules](https://www.drupal.org/docs/extending-drupal/installing-drupal-modules).


## Configuration

1. Go to [the settings](#formatters), then see [the docs](docs/setup.md).


## Formatters

### Link

```
## not a heading
```


## Setting up the server

Owner patterns like owner/* and other/* work.


## Troubleshooting

- Check the logs.


## Maintainers

- Someone
"""

script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'readme2html.py')
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'README.md')
    with open(path, 'w') as f:
        f.write(README)
    out = subprocess.run(
        [sys.executable, '-I', script, '--base=https://example.com/b/', '--docs=https://docs.example.com/x',
         '--section=Setting up the server=post-installation', path],
        capture_output=True, text=True, check=True,
    ).stdout

def order(*parts):
    positions = [out.index(p) for p in parts]
    assert positions == sorted(positions), f'Out of order: {parts}\n{out}'

assert 'Example adds <em>one</em> thing, and <strong>another</strong>, like <code>a*b*c</code> and <em>this</em>.' in out, out
assert 'owner/* and other/*' in out, out
assert '<h3 id="module-project--features">Features</h3>' in out
assert '<h4>Formatters</h4>' in out and '<h4>Link</h4>' in out
assert '## not a heading' in out
assert 'Install as you would normally' not in out
assert 'Table of contents' not in out and 'Someone' not in out
assert 'Go to the settings, then see <a href="https://docs.example.com/x/setup/">the docs</a>.' in out, out
assert '<h4>Setting up the server</h4>' in out
assert '<h4>Configuration</h4>' not in out
order('Example adds', 'module-project--features', 'module-project--post-installation', 'Go to the settings',
      'Setting up the server', 'module-project--additional-requirements', 'module-project--community-documentation',
      '<h3>Troubleshooting</h3>')
print('OK')
