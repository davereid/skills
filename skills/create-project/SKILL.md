---
name: create-project
description: "Start a new project: look for existing ones first, then set up its checkout."
---

# Create a project

Starts a new project before any code is written. It loads the conventions for that kind of project, looks for existing projects that already do the job and could be improved instead, then creates the repository with the files every new project needs and hands it to the setup skill.

Run it on the host, where the user keeps their checkouts. Each host's searches, naming rules and starting files are in `references/<host>.md`:

- [drupal.org](references/drupalorg.md): Drupal modules and themes published on drupal.org.

For another host, follow the user's conventions for it, and the same steps.

The user may have saved answers to some of these steps' questions in `~/.config/maintainer-skills/preferences.toml` (or under `$XDG_CONFIG_HOME`), a file other maintainer skills share, such as `setup-checkout`, which lists the keys in its `references/preferences.md`. The project has no remote yet, so only the user's own values apply. Read the file in step 1 if it exists, apply a value without asking and list it in the report, and ask as usual when a key is missing or `"ask"`. The keys these steps use:

- `any.checkout.directory` (step 4): where to create the repository, such as `~/code/drupal-<name>`.
- `any.agents.commit_agents_md` (step 5): commit `AGENTS.md`, or keep it untracked.
- The host's keys for starting files, which its reference file names.


## Steps

1. **Load the conventions for this kind of project.** Ask what the project does, in a sentence, what kind it is (such as a Drupal module, a theme, or a library), and where it will be hosted. A session started outside a checkout hasn't loaded the instructions that apply inside one, so find and read them before choosing a name, a branch, versions or files:
   - the user's instructions that describe this kind of project, and the files they import or point to for it, such as conventions for Drupal code, for drupal.org projects or for GitHub repositories. To find them, look at what an existing checkout of the same kind loads, such as its project-local notes file and its imports;
   - the host's reference file, and the skills the later steps hand over to, with their reference files.

   Read each file in full, not by searching it: a search for the words you expect misses rules worded differently. List the files you read for the user. If one changes on disk during the task, read it again before going on.
2. **Look for existing projects.** Search where the host's reference file says, and include the platform itself, which may already do the job. For each close match, say what it does and how (its own code, or built on a shared framework), its latest release and date, the platform versions it supports, how many people report using it, and its maintenance status. Read the code of the closest one or two: clone it into a temporary directory outside any checkout (`mktemp -d`), and delete it afterwards.

   Then recommend one of these, and why: use an existing project as it is, improve one with an issue or merge request there, or build a new one. If the user chooses to improve one, offer to draft the issue, following their conventions for that host, and stop here. If they build a new one, offer to draft an issue on the closest project that explains the difference, or proposes working together.
3. **Choose the name.** Prefer the words the project's users know, not developer terms. Check the name is free on the host, as its reference file says.
4. **Create the repository** where the user's instructions say to keep checkouts of this kind. Otherwise ask, suggesting a directory named like the checkouts next to it. Run `git init -b <branch>`, with the branch named as the host's reference file and the user's conventions say, and check it with `git branch --show-current`.
5. **Add the files every new project needs**: the ones the host's reference file lists, written to the conventions from step 1. Don't commit them: the user commits, or the publishing skill does.
6. **Set up the checkout** with the setup skill the host's reference file names. It sets up the local environment, the checks and the agent files, and reviews the project against best practices.
7. **Report** the directory and branch, the conventions read in step 1, the existing projects found and the decision, any issue drafted, the files added, and the setup's results, then what comes next, such as the publishing skill once the project's first code works.
