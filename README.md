# Claude PR Skills

[![Packagist Version](https://img.shields.io/packagist/v/davereid/skills)](https://packagist.org/packages/davereid/skills)
[![skills.sh](https://img.shields.io/badge/skills.sh-pr--skills-black)](https://skills.sh/davereid/skills)

Claude Code skills for working with pull requests.


## Skills

- [capture-session](skills/capture-session/README.md): at the end of a session, proposes where its corrections, preferences, decisions and unfinished work belong (your instructions, local notes, backlog, PRs, issues or skills), finds notes it made outdated, offers to clean up the changes, branches and worktrees it left in your checkouts, and writes only what you approve.
- [pr-fix](skills/pr-fix/README.md): diagnoses and fixes failing pull requests in DDEV projects, from bots such as Renovate and Dependabot or your own, works through open review feedback, and pushes only after you approve.
- [project-backlog](skills/project-backlog/README.md): moves a checkout's local backlog notes into remaining tasks on your PRs and merge requests, existing issues or new ones, in projects you maintain, after you approve the plan.
- [project-triage](skills/project-triage/README.md): lists the open PRs and issues that need your attention, on GitHub, GitLab and drupal.org: everything from others in repositories you own, administer or collaborate on directly, and elsewhere the PRs that match a profile of your skill set and the issues assigned to you. It summarizes what changed since your last review or comment, and offers to approve, comment or hand off to a full review. With `--mine`, it shows what your own PRs are waiting on.
- [thank-contributors](skills/thank-contributors/SKILL.md): after a merge, drafts a short comment on the issue that thanks the people who worked on it and says where the fix went and when it ships, linking the release milestone. With no argument, it checks every merge since the last release. It posts only the comments you approve.


## Installation

Each skill's README has its requirements, installation steps, usage and limits. In short:

With [`npx skills`](https://github.com/vercel-labs/skills), the recommended way: one command, short commands (`/pr-fix`, `/project-triage`), and it also works with other agents it supports:

```
npx skills add https://github.com/davereid/skills
```

Other ways:

- With Composer, which also provides the `pr-fix` Taskfile tasks and CI workflow: `composer require --dev davereid/skills`
- As a Claude Code plugin: `/plugin marketplace add davereid/skills`, then `/plugin install pr-skills@davereid`. The commands are then `/pr-skills:pr-fix` and `/pr-skills:project-triage`.


## AI disclosure

This project was built with Claude Code (Anthropic). Claude Code drafted the skills, the Taskfile, the CI workflow and this documentation from a brief written by the team and uploaded by me. I directed the implementation and design decisions, reviewed the output, and directed updates afterwards from the brief.
