#!/usr/bin/env python3
"""Converts a drupal.org README.md to HTML for the project page.

Arranges the README's sections in drupal.org's project page template: the
introduction, then "Features", "Post-Installation", "Additional
Requirements", "Recommended modules/libraries", "Similar projects" and
"Community Documentation", with the template's heading IDs, and then other
sections such as Troubleshooting. Sections are matched to the template by
their headings:

  Features                                  features
  Configuration, Usage, Getting started     post-installation
  Requirements                              additional-requirements
  Recommended modules (or libraries)        recommended-libraries
  Similar projects (or modules)             similar-projects
  Documentation                             leave out (the sidebar's "View
                                            documentation" link has it)
  Troubleshooting, FAQ, Resources           end (kept as their own section)
  Table of contents, Maintainers            leave out
  Installation                              leave out if it only links to the
                                            standard steps, else
                                            post-installation

Any other section goes under Features as a subsection. Override a section
with --section="<heading>=<features|post-installation|additional-requirements|
recommended-libraries|similar-projects|community-documentation|end|omit>".

Leaves out the title, the "For a full description of the module" link to
the project page, and sentences and list items that link to the issue queue,
which the project page's sidebar links. In a Resources section, it also leaves
out the list items that link to the docs site (with --docs) or to a URL
given with --sidebar (repeatable: the project page's other sidebar links,
such as a demo video), and their sub-items. Sections left empty are left out. HTML comments in the README are left
out. Headings inside a section (###) become subsections (h4). Every heading gets an ID, like the
template's (module-project--<heading>), and in-page links go to them; links
to sections that are left out become plain text.

Relative links, such as docs/page.md, are made absolute with --base, the URL
of the project's files on its default branch, e.g.
https://git.drupalcode.org/project/<name>/-/blob/<branch>/

With --docs, the URL of the project's MkDocs site (e.g.
https://project.pages.drupalcode.org/<name>/), links to docs/<page>.md go to
the page's URL there instead. Link the docs pages where they fit in the rest
of the README, such as a setup step: the project page's sidebar links the
docs site.

Usage: python3 readme2html.py [--base=URL] [--docs=URL] [--sidebar=URL ...] [--section=...] README.md > README.html
"""

import html, re, sys
from urllib.parse import urljoin

# The project page template's sections, in order: key, heading, ID.
TEMPLATE = [
    ('features', 'Features', 'module-project--features'),
    ('post-installation', 'Post-Installation', 'module-project--post-installation'),
    ('additional-requirements', 'Additional Requirements', 'module-project--additional-requirements'),
    ('recommended-libraries', 'Recommended modules/libraries', 'module-project--recommended-libraries'),
    ('similar-projects', 'Similar projects', 'module-project--similar-projects'),
    ('community-documentation', 'Community Documentation', 'module-project--community-documentation'),
]
KEYS = [t[0] for t in TEMPLATE] + ['end', 'omit']
NAMES = [
    (r'features?', 'features'),
    (r'configur.*|usage|getting started|post-installation', 'post-installation'),
    (r'(additional )?requirements', 'additional-requirements'),
    (r'recommended (modules|libraries).*', 'recommended-libraries'),
    (r'similar (projects|modules)', 'similar-projects'),
    (r'(developer )?documentation', 'omit'),
    (r'community documentation', 'community-documentation'),
    (r'troubleshooting.*|faq|frequently asked questions|resources', 'end'),
    (r'table of contents|maintainers', 'omit'),
]

base = docs = None
overrides = {}
sidebar = []
relative = []
# The project page's heading IDs, keyed by the README heading's anchor.
anchors = {}

def slug(title):
    """Gets a heading's anchor, the way GitHub and GitLab make them."""
    t = re.sub(r'[`*_\[\]]|\]\([^)]*\)', '', title.strip().lower())
    return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', t))

def heading(tag, title, id_=None):
    id_ = id_ or anchors.get(slug(title)) or 'module-project--' + slug(title)
    return f'\n<{tag} id="{id_}">{inline(title)}</{tag}>'

def href(url):
    # Leave absolute URLs, site-absolute paths and mail links alone.
    if re.match(r'[a-z][a-z0-9+.-]*:|/', url, re.I):
        return url
    m = re.match(r'docs/(.+?)\.md(#.*)?$', url)
    if docs and m:
        # MkDocs serves docs/<page>.md at <page>/, and docs/index.md at the root.
        page = re.sub(r'(^|/)index$', r'\1', m.group(1))
        return docs + (page + '/' if page and not page.endswith('/') else page) + (m.group(2) or '')
    if base:
        return urljoin(base, url)
    relative.append(url)
    return url

def inline(t):
    codes = []
    def keep(m):
        codes.append('<code>' + html.escape(m.group(1), quote=False) + '</code>')
        return '\x00%d\x00' % (len(codes) - 1)
    t = re.sub(r'`([^`]+)`', keep, t)
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(#([^)]+)\)',
               lambda m: f'<a href="#{anchors[m.group(2)]}">{m.group(1)}</a>' if m.group(2) in anchors else m.group(1), t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{href(m.group(2))}">{m.group(1)}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])', r'<em>\1</em>', t)
    t = re.sub(r'(?<![\w])_(.+?)_(?![\w])', r'<em>\1</em>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], t)

item = re.compile(r'(- |\d+\. )')
# A Markdown link to a project's issue queue: drupal.org's, or GitLab's issues
# or work items for projects that moved to them.
ISSUES = re.compile(r'\]\(https://(www\.drupal\.org/project/issues/|git\.drupalcode\.org/project/[^/)]+/-/(issues|work_items))[^)]*\)')

def render(lines):
    """Renders Markdown lines, without ## headings, to HTML lines."""
    out, i, in_list = [], 0, ''
    # Whether an item of the current or next list was left out, and where the
    # current list starts in out.
    skipped, start = False, 0
    def close_list():
        nonlocal in_list, skipped
        if in_list:
            items = out[start + 1:]
            if skipped and len(items) == 1 and '\n' not in items[0] and start and out[start - 1].startswith('<p>'):
                # A list after a paragraph, left with one item, reads better as
                # a paragraph. Under a heading, such as Resources, it stays a list.
                out[start:] = ['<p>' + items[0][len('  <li>'):-len('</li>')] + '</p>']
            else:
                out.append(f'</{in_list}>')
            in_list = ''
        skipped = False
    while i < len(lines):
        l = lines[i]
        if l.startswith('<!--'):
            while '-->' not in lines[i]:
                i += 1
            i += 1; continue
        m = re.match(r'### (.*)', l)
        if m:
            close_list()
            out.append(heading('h4', m.group(1)))
            i += 1; continue
        fence = re.match(r'( *)```(\w*)', l)
        if fence:
            ind = len(fence.group(1)); lang = fence.group(2); code = []; i += 1
            while not re.match(r' *```', lines[i]):
                code.append(lines[i][ind:]); i += 1
            # Drupal.org's code filter escapes the contents of <?php ?> and <code>
            # blocks itself, and highlights <?php ?> blocks as PHP.
            if lang == 'php':
                pre = '<?php\n' + '\n'.join(code) + '\n?>'
            else:
                pre = '<code>' + '\n'.join(code) + '</code>'
            if ind and in_list and out[-1].endswith('</li>'):
                out[-1] = out[-1][:-5] + '\n' + pre + '</li>'
            else:
                close_list(); out.append(pre)
            i += 1; continue
        nested = re.compile(r' {2,}(- |\d+\. )')
        if in_list and out[-1].endswith('</li>') and nested.match(l):
            # Indented items go in a list inside the item before them.
            tag = 'ul' if nested.match(l).group(1) == '- ' else 'ol'
            items = []
            while i < len(lines) and nested.match(lines[i]):
                items.append('    <li>' + inline(lines[i][nested.match(lines[i]).end():]) + '</li>'); i += 1
            out[-1] = out[-1][:-5] + f'\n  <{tag}>\n' + '\n'.join(items) + f'\n  </{tag}></li>'
            continue
        m = item.match(l)
        if m:
            # The output is the project page, so leave out the link to it, and
            # to the issue queue, which the page's sidebar links.
            if l.startswith('- For a full description of the module') or ISSUES.search(l):
                skipped = True; i += 1; continue
            tag = 'ul' if m.group(1) == '- ' else 'ol'
            if in_list != tag:
                if in_list:
                    close_list()
                start = len(out); out.append(f'<{tag}>'); in_list = tag
            out.append('  <li>' + inline(l[m.end():]) + '</li>')
            i += 1; continue
        if l.strip() == '':
            if in_list and i + 1 < len(lines) and (item.match(lines[i+1]) or lines[i+1].startswith('    ')):
                i += 1; continue
            close_list(); i += 1; continue
        close_list()
        # Leave out sentences that link to the issue queue, which the project
        # page's sidebar links.
        l = ' '.join(s for s in re.split(r'(?<=[.!?])\s+', l) if not ISSUES.search(s))
        if l:
            out.append('<p>' + inline(l) + '</p>')
        i += 1
    close_list()
    return out

def place(title, body):
    """Gets the template section a README section goes in.

    Returns the section's key, and whether to keep the README's heading as a
    subsection: only a section named like its template section drops it.
    """
    if title.lower() in overrides:
        return overrides[title.lower()], True
    if title.lower() == 'installation':
        # Drupal.org shows how to install a project, so only keep what differs.
        text = [l for l in body if l.strip()]
        standard = len(text) == 1 and 'Install as you would normally' in text[0]
        return ('omit' if not text or standard else 'post-installation'), True
    for pattern, key in NAMES:
        if re.fullmatch(pattern, title, re.I):
            return key, False
    return 'features', True

if sys.argv[1:] in (['-h'], ['--help']):
    print(__doc__.strip()); sys.exit(0)
args = sys.argv[1:]
for a in [a for a in args if a.startswith(('--base=', '--docs=', '--section=', '--sidebar='))]:
    name, value = a[2:].split('=', 1)
    if name == 'sidebar':
        sidebar.append(value.rstrip('/'))
    elif name == 'section':
        section, _, key = value.rpartition('=')
        if key not in KEYS:
            sys.exit(f'Unknown section "{key}" in {a}: use one of {", ".join(KEYS)}.')
        overrides[section.lower()] = key
    elif name == 'base':
        base = value.rstrip('/') + '/'
    else:
        docs = value.rstrip('/') + '/'
    args.remove(a)
if len(args) != 1:
    sys.exit(__doc__.strip())

# Split the README into its introduction and ## sections, skipping code blocks.
intro, sections, current, fenced = [], [], None, False
for l in open(args[0]).read().split('\n'):
    if re.match(r' *```', l):
        fenced = not fenced
    if not fenced and l.startswith('# '):
        continue
    m = None if fenced else re.match(r'## (.*)', l)
    if m:
        current = (m.group(1).strip(), [])
        sections.append(current)
    elif current:
        current[1].append(l)
    else:
        intro.append(l)

parts = {key: [] for key in KEYS}
template_ids = {key: id_ for key, _, id_ in TEMPLATE}
def sidebar_link(l):
    """Whether a line links to the issue queue, docs site or another sidebar link."""
    if any(re.search(r'\]\(' + re.escape(url) + r'/?\)', l) for url in sidebar):
        return True
    return ISSUES.search(l) or (docs and re.search(r'\]\((' + re.escape(docs) + r'|docs/)', l))

for n, (title, body) in enumerate(sections):
    if title.lower() == 'resources':
        # Leave out the items the project page's sidebar links, with their
        # indented sub-items.
        kept, skip = [], False
        for l in body:
            if item.match(l):
                skip = bool(sidebar_link(l))
            elif not l.startswith(' ') or not l.strip():
                skip = False
            if not skip:
                kept.append(l)
        sections[n] = (title, kept)

for title, body in sections:
    key, keep_title = place(title, body)
    if key == 'omit':
        continue
    # A template section's own content comes before the subsections, and
    # links to it go to the template's heading.
    if keep_title or key == 'end':
        parts[key].append((title, body))
        anchors[slug(title)] = 'module-project--' + slug(title)
    else:
        parts[key].insert(0, (None, body))
        anchors[slug(title)] = template_ids[key]
    fenced = False
    for l in body:
        fenced = fenced != bool(re.match(r' *```', l))
        if not fenced and l.startswith('### '):
            anchors[slug(l[4:])] = 'module-project--' + slug(l[4:])
for title, _ in overrides.items():
    if not any(t.lower() == title for t, _ in sections):
        print(f'No "{title}" section in the README.', file=sys.stderr)

out = render(intro)
for key, label, id_ in TEMPLATE:
    html_lines = []
    for title, body in parts[key]:
        rendered = render(body)
        if title and rendered:
            html_lines.append(heading('h4', title))
        html_lines += rendered
    if html_lines:
        out.append(f'\n<h3 id="{id_}">{label}</h3>')
        out += html_lines
for title, body in parts['end']:
    html_lines = render(body)
    if html_lines:
        out.append(heading('h3', title))
        out += html_lines
print('\n'.join(out).strip())
if relative:
    print('Relative links left as they are, which break on drupal.org; pass --base: '
          + ', '.join(relative), file=sys.stderr)
