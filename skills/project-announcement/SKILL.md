---
name: project-announcement
description: Draft an outline and blog post announcing a project, checked against its code.
---

# Project announcement

Drafts an outline and a first-draft blog post announcing a project, such as a new Drupal module or a major release, for its maintainer to rewrite in their own words. Every claim is checked against the code and docs, what's still open is named as coming, and the draft starts with the brief for the next run, so it can be redone after more changes land.

Arguments (optional): the project's checkout, the publication and its voice (such as a company blog), and the audience. Ask for the publication and audience when they aren't given and there's no earlier draft.

## Where the draft goes

- In a Git checkout: `docs/internal/blog-post.md`. Make sure `/docs/internal/` is in the checkout's `.git/info/exclude` (add it if not) before writing, and check with `git check-ignore` that the file is ignored.
- Without a checkout, or if the user prefers: a notes directory outside every repository. Ask where.

If the draft exists, read its "Instructions for redrafting this post" section first: it holds the project's brief (publication, audience, voice, focus), which wins over the defaults below. Keep it, and update its commit line.

## 1. Learn what exists

- Read the README, every doc, the architecture decisions, and the changelog at the default or release branch, and note the commit (`git log -1 --format='%h %s' origin/<branch>`).
- Read the open issues and the next milestone. Anything open is "coming", never "available". Docs can lag the code and issue queue, so confirm each feature in the code before claiming it.
- Don't use private notes, such as other files in `docs/internal/`: the post is public.

## 2. Learn the voice

Read a few recent posts from the publication to pick up its voice, structure, and headings. Follow its style guide if it has one. Never overstate the author's or organization's expertise.

## 3. Outline, then draft

1. "## Instructions for redrafting this post": the brief for the next run: the commit covered, what to read, the audience and what they care about, the voice, and the rules below.
2. An outline: a proposed title and the section headings, each with a line on its point.
3. The draft, written for the audience's problems first and the features second: open with a tension from their work, show what the project does about it, name what's coming, and end with a low-pressure call to action.

Rules:

- Say what the project does that alternatives don't, without criticizing them or naming their weaknesses.
- Mark each place that needs a screenshot, a link, or a fact the maintainer should confirm as `[TODO: ...]`. When the project has a local site to show, offer to take the screenshots, from the real UI with realistic made-up content, and save public ones where the project keeps doc images.
- No client names or details. No em dashes, the Oxford comma, no corrective contrasts ("It's not X, it's Y"), no hype words, and bullets instead of sentences listing three or more items.
- Run the finished draft through a humanizer pass if one is available.
- End with a note that the draft was AI-written, so the maintainer should rewrite it or disclose that when publishing, as their organization's policy requires.
- Write only the draft. Don't post anything.

## 4. Report back

Give the user the proposed title, the outline's headings, and the TODOs that need them, with the draft's path.
