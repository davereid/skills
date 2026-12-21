---
name: internal-writeup
description: Write up research on a problem and the steps taken, for colleagues.
---

# Internal writeup

Turns the research behind a problem you ran into, and what you and others did about it, into a short post for colleagues, such as a company discussion forum or an internal blog. It reads like an engineer telling teammates what happened: the constraints, what changed, what broke and why, what the numbers say, what didn't work, and what's next. The draft starts with the brief for the next run, so it can be updated as the work continues.

Arguments (optional): the topic, where the post will go, and the sources to start from, such as pull requests, CI runs, issues, or notes. Ask for the destination and the audience when they aren't given and there's no earlier draft.

## Where the draft goes

A notes directory outside every repository, such as `~/notes/posts/<topic>.md`. Ask where if it isn't clear. Never put it in a project checkout.

If the draft exists, read its "Instructions for redrafting this post" section first: it holds the brief (audience, destination, voice, sources, what's settled), which wins over the defaults below. Keep it, and update it when the brief changes.

## 1. Gather the facts

- Read the sources in full: the pull requests and their descriptions, the commits, the CI runs and job logs, the issues, and the notes from the session. Note each item's state (open, merged, closed) and who did it.
- Look for related work from the last month or so, by you and by colleagues, in the project and upstream: merged and open pull requests, issues filed, and fixes sent to the tools involved. Credit people by name.
- Measure rather than estimate. Pull timings from the CI API or logs, and compute averages, totals, and percentage changes with a script, never by hand. Say which runs each number comes from, average across several runs when results vary, and say why a run is left out.
- Check each claim against its source before writing it. Mark anything you couldn't confirm as unconfirmed, or leave it out.

## 2. Outline, then draft

1. "## Instructions for redrafting this post": the title, the destination, the audience and what they care about, the voice, the sources and the commits or runs covered, and the rules below.
2. The draft, in sections like these, dropping any that have nothing to say:
   - **The problem and its constraints:** what was slow, broken, or expensive, and the limits you were working within, such as shared infrastructure, budgets, or someone else's policy.
   - **What changed:** one short subsection per change, each with a small code or config example taken from the real change, and why it helps.
   - **Problems found along the way**, such as flaky tests: for each, the symptom, the cause you found, and the fix. Keep an unsolved one labeled as unsolved, with what's been ruled out.
   - **Results so far:** a short table of before and after, with the percentage change and the runs behind it.
   - **Related work:** a few short paragraphs grouped by the problem each piece of work tackles, saying who did what and what it changed, rather than a list of pull requests.
   - **What didn't work, and what's next.**
   - **A closing line** with advice a colleague could use on their own project.
   - **Questions for readers:** two to four questions about their own projects that the post's conclusions depend on, such as whether they've hit the same problem, what they use instead, or what would make a proposal a bad fit. Ask what readers can answer from experience, not what the post should have researched.

Put the title in the draft's first heading. Make it say what readers get or are asked to weigh in on, in plain words, not the topic alone: "ADR proposal: Menu Link (Field) for content menu links, and why drafts lock up menus", not "Menu links and revisions". When the post proposes something, start with what kind of proposal it is.

## 3. Rules

- Write in the first person for your own work ("I moved the jobs…") and name colleagues for theirs. Use "we" only for work the team did together. Don't invent opinions, feelings, or experiences for the author.
- Link only what readers can open. Leave out links to private repositories, tickets, or dashboards, and their numbers: describe the work instead ("David's open PR reuses sessions"). Public upstream issues and pull requests keep their links.
- Client names and details are fine only when the destination is internal and the organization's policies allow it. Keep secrets, credentials, and personal data out.
- Make every sentence say something about the work. Leave out sentences that only point at the post itself or at work readers can't open, such as "see below", "here's what helped, with code", or "my PR has the changes in this post".
- Keep it short enough to read in one sitting: a few sentences per section, examples only where they teach something, and bullets for any sentence that would list three or more items.
- Use inline code only for names a reader would type or search for, such as a setting, an environment variable, or a function. Write everything else in plain words: "the main branch", not `main`; "two jobs at a time", not `max-parallel: 2`.
- No em dashes, the Oxford comma, no corrective contrasts ("It's not X, it's Y"), no hype words, and no announcing a point before making it.
- When the facts change, such as a fix that didn't hold or new results, update the draft and the brief rather than appending notes.
- Run the finished draft through a humanizer pass if one is available, keeping every fact, link, and disclosure.
- End with an AI disclosure line in italics, saying what the agent did and what the author did, following the organization's policy on AI-written content.

## 4. Report back

Give the draft's path, its title, the facts and figures to verify before posting (names, numbers, links, and anything marked unconfirmed), and any follow-up the draft promises, such as an upstream issue that doesn't exist yet.
