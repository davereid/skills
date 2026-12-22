# Claude PR Skills

[![Packagist Version](https://img.shields.io/packagist/v/davereid/skills)](https://packagist.org/packages/davereid/skills)
[![skills.sh](https://img.shields.io/badge/skills.sh-pr--skills-black)](https://skills.sh/davereid/skills)

Claude Code skills for working with pull requests.


## Skills

- [demo-recorder](skills/demo-recorder/SKILL.md): records narrated demo videos, screenshots, and looping animations of a Drupal site in DDEV, driven through the real UI, with title screens and callouts, on the host or in the container. It starts from Lullabot's [drupal-demo-recorder](https://github.com/Lullabot/lullabot-skills/tree/main/drupal-demo-recorder).
- [pr-fix](skills/pr-fix/README.md): diagnoses and fixes failing pull requests in DDEV projects, from bots such as Renovate and Dependabot or your own, works through open review feedback, and pushes only after you approve.
- [pr-triage](skills/pr-triage/README.md): lists the open PRs that need your attention, filtered by a profile of your skill set. It summarizes what changed since your last review, and offers to approve, comment or hand off to a full review. With `--mine`, it shows what your own PRs are waiting on.
- [thank-contributors](skills/thank-contributors/SKILL.md): after a merge, drafts a short comment on the issue that thanks the people who worked on it and says where the fix went and when it ships, linking the release milestone. With no argument, it checks every merge since the last release. It posts only the comments you approve.


## Installation

Each skill's README has its requirements, installation steps, usage and limits. In short:

With [`npx skills`](https://github.com/vercel-labs/skills), the recommended way: one command, short commands (`/pr-fix`, `/pr-triage`), and it also works with other agents it supports:

```
npx skills add https://github.com/davereid/skills
```

Other ways:

- With Composer, which also provides the `pr-fix` Taskfile tasks and CI workflow: `composer require --dev davereid/skills`
- As a Claude Code plugin: `/plugin marketplace add davereid/skills`, then `/plugin install pr-skills@davereid`. The commands are then `/pr-skills:pr-fix` and `/pr-skills:pr-triage`.


## AI disclosure

This project was built with Claude Code (Anthropic). Claude Code drafted the skills, the Taskfile, the CI workflow and this documentation from a brief written by the team and uploaded by me. I directed the implementation and design decisions, reviewed the output, and directed updates afterwards from the brief.
