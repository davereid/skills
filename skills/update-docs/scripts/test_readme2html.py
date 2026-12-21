#!/usr/bin/env python3
"""Checks readme2html.py. Run: python3 test_readme2html.py"""

import os, subprocess, sys, tempfile

README = """# Example

Example adds *one* thing, and **another**, like `a*b*c` and _this_.

Submit bug reports in the [issue queue](https://www.drupal.org/project/issues/example). The [docs](docs/setup.md) have more.

- Read the [handbook](https://handbook.example.com/) for more.
- Report bugs in the [issue queue](https://www.drupal.org/project/issues/example).


## Table of contents

- Requirements


## Requirements

This module requires no modules outside Drupal core.


## Installation

Install as you would normally install a contributed Drupal module. For further information, see [Installing Drupal Modules](https://www.drupal.org/docs/extending-drupal/installing-drupal-modules).


## Configuration

1. Go to [the settings](#formatters) and [requirements](#requirements), not the [maintainers](#maintainers), then see [the docs](docs/setup.md).
   - On one host.
   - On another.
1. Save.


## Formatters

### Link

```
## not a heading
```


## Setting up the server

Owner patterns like owner/* and other/* work.


## Troubleshooting

- Check the logs.


## Documentation

The [developer documentation](https://docs.example.com/x) has more.


## Resources

- [Issue queue](https://www.drupal.org/project/issues/example)
- [Work items](https://git.drupalcode.org/project/example/-/work_items)
- [GitLab issues](https://git.drupalcode.org/project/example/-/issues)
- [Documentation](https://docs.example.com/x/):
  - [Setup](docs/setup.md)
- [Demo video](https://video.example.com/)
- [Demo site](https://demo.example.com/)


## FAQ

<!-- Nothing yet. -->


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
         '--sidebar=https://demo.example.com', '--section=Setting up the server=post-installation', path],
        capture_output=True, text=True, check=True,
    ).stdout

def order(*parts):
    positions = [out.index(p) for p in parts]
    assert positions == sorted(positions), f'Out of order: {parts}\n{out}'

assert 'Example adds <em>one</em> thing, and <strong>another</strong>, like <code>a*b*c</code> and <em>this</em>.' in out, out
assert 'owner/* and other/*' in out, out
assert 'issue queue' not in out and '<p>The <a href="https://docs.example.com/x/setup/">docs</a> have more.</p>' in out, out
assert '<p>Read the <a href="https://handbook.example.com/">handbook</a> for more.</p>' in out, out
assert '<h3 id="module-project--features">Features</h3>' in out
assert '<h4 id="module-project--formatters">Formatters</h4>' in out and '<h4 id="module-project--link">Link</h4>' in out, out
assert '## not a heading' in out
assert 'Install as you would normally' not in out
assert 'Table of contents' not in out and 'Someone' not in out
assert ('Go to <a href="#module-project--formatters">the settings</a> and '
        '<a href="#module-project--additional-requirements">requirements</a>, not the maintainers, '
        'then see <a href="https://docs.example.com/x/setup/">the docs</a>.') in out, out
assert '<h4 id="module-project--setting-up-the-server">Setting up the server</h4>' in out
assert '<h4>Configuration</h4>' not in out
assert 'ocumentation' not in out and 'Setup' not in out and 'FAQ' not in out, out
assert 'git.drupalcode.org/project/example' not in out, out
assert '<h3 id="module-project--resources">Resources</h3>\n<ul>\n  <li><a href="https://video.example.com/">Demo video</a></li>\n</ul>' in out, out
assert ('docs</a>.\n  <ul>\n    <li>On one host.</li>\n    <li>On another.</li>\n  </ul></li>\n'
        '  <li>Save.</li>\n</ol>') in out, out
order('Example adds', '<h3 id="module-project--features"', '<h3 id="module-project--post-installation"', 'Go to <a',
      'Setting up the server', '<h3 id="module-project--additional-requirements"',
      '<h3 id="module-project--troubleshooting">Troubleshooting</h3>')
print('OK')
