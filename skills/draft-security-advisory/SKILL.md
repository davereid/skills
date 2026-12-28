---
name: draft-security-advisory
description: Draft a drupal.org security advisory (SA) from a private security issue.
---

# Draft a security advisory

Turns a private security issue on drupal.org's GitLab into text for each field of drupal.org's **Create Security advisory** form, for a maintainer of the affected project to paste. The Drupal Security Team reviews the draft, corrects it, and publishes it.

Arguments: the private issue's URL (`https://git.drupalcode.org/security/<nid>-<project>-security/-/work_items/1`).

This skill only drafts the advisory. For deciding whether something is a vulnerability, developing the fix privately, and releasing it, follow the [Security Team's procedures](https://www.drupal.org/drupal-security-team/security-team-procedures) and drupalbot's instructions in the issue, which win over this skill.

## Keep it private

- Put drafts in a private directory outside every repository. Never put them, or anything that describes the vulnerability, in a public issue, merge request, commit message, chat, or paste service.
- Use only generic terms in web searches: never the project's name together with the vulnerability.

## 1. Read the issue and the fix

- The issue, all of its comments, and its merge requests, with their diffs: `glab api --hostname git.drupalcode.org "projects/security%2F<nid>-<project>-security/issues/1"`, then `/issues/1/notes` and `/merge_requests?state=all`.
- drupalbot's comment with the draft link, which it posts once the issue has its "advisory needed" label. If it isn't there, ask before adding the label. The link looks like `https://www.drupal.org/node/add/sa?field_project=<project>&issue=<issue URL>`.
- The supported branches and their latest releases, and which of them have the vulnerable code (compare the file at each tag). Note any branch that isn't affected.
- The current guidance: [Drafting a security advisory](https://www.drupal.org/drupal-security-team/drafting-a-security-advisory) and [Security risk levels defined](https://www.drupal.org/drupal-security-team/security-risk-levels-defined). If they differ from this skill, follow them and say so.

**Each vulnerability needs its own advisory.** When the issue or its fix covers more than one (separate code with separate causes, such as two submodules), write a draft for each, and suggest asking the Security Team in the issue if it's unclear.

Stop if exploiting it needs a permission marked `restrict access: true`, or only affects releases without security coverage (dev, alpha, beta, or RC): those don't get advisories. Tell the user, and let the Security Team confirm in the private issue.

## 2. Score the risk

Choose a value for each metric and give the reason for each, from the issue's evidence:

| Metric | Values and points |
|---|---|
| AC, access complexity | `None` 4: the user visits a page. `Basic` 2: they follow a specific path. `Complex` 1: many steps or dependencies. |
| A, authentication | `None` 4: anonymous users. `User` 2: commonly assigned permissions. `Admin` 1: broad permissions that aren't marked `restrict access`. |
| CI, confidentiality impact | `All` 5: all non-public data. `Some` 3: certain non-public data. `None` 0. |
| II, integrity impact | `All` 5: all data can be changed or deleted. `Some` 3: some data. `None` 0. |
| E, exploit | `Exploit` 4: exploit code in the wild. `Proof` 2: a publicly disclosed proof of concept. `Theoretical` 1: nothing public. |
| TD, target distribution | `All` 3: every configuration. `Default` 2: default or common configurations. `Uncommon` 1: only uncommon ones. |

- Steps to reproduce in the private issue are still `E:Theoretical`.
- By convention, cross-site scripting is `CI:Some/II:Some`, and remote code execution is `CI:All/II:All`.

Add the points with a script, never by hand:

```bash
python3 - 'AC:Basic/A:None/CI:Some/II:None/E:Theoretical/TD:Uncommon' <<'PY'
import sys
points = {
    'AC': {'None': 4, 'Basic': 2, 'Complex': 1},
    'A': {'None': 4, 'User': 2, 'Admin': 1},
    'CI': {'All': 5, 'Some': 3, 'None': 0},
    'II': {'All': 5, 'Some': 3, 'None': 0},
    'E': {'Exploit': 4, 'Proof': 2, 'Theoretical': 1},
    'TD': {'All': 3, 'Default': 2, 'Uncommon': 1},
}
risk = dict(part.split(':') for part in sys.argv[1].split('/'))
assert list(risk) == list(points), 'Use all six metrics, in order.'
score = sum(points[metric][value] for metric, value in risk.items())
levels = [(4, 'Not critical'), (9, 'Less critical'), (14, 'Moderately critical'), (19, 'Critical'), (25, 'Highly critical')]
print(f'{score}/25', next(name for top, name in levels if score <= top))
PY
```

When two values are both defensible, say which you chose, and what the other would change the score to.

## 3. Compare with published advisories

Read recent advisories for the same type of vulnerability, for their wording and how they were scored. They're public:

```bash
curl -sS -A 'Mozilla/5.0' 'https://www.drupal.org/api-d7/node.json?type=sa&limit=60&sort=nid&direction=DESC'
```

Each has `field_sa_type`, `field_sa_criticality`, `field_sa_description`, and `field_sa_solution`. Skip those with `field_is_psa` set to `1`.

## 4. Write each field

The form takes drupal.org's Filtered HTML, not Markdown.

- **Project:** filled in by drupalbot's link.
- **Security risk:** the six values from step 2, set with the form's risk calculator.
- **Vulnerability:** the type only, in the words published advisories use: "Access bypass", "Information disclosure", "Cross-site scripting".
- **Description:** two or three short paragraphs that a site owner who isn't a developer can follow:
  1. "This module enables you to …": what the project, or the affected submodule, does.
  2. "The module doesn't sufficiently …": the vulnerability at a high level.
  3. "This vulnerability is mitigated by the fact that …": only what's true and helps owners judge their risk, such as a submodule that must be installed, a configuration, or a permission. Leave it out if nothing mitigates it.

  Leave out class, method, and field names, request paths, payloads, and steps: nobody should be able to work out the exploit from it.
- **Solution:** "Install the latest version:" and a list with one item per supported branch, highest version first, each linking its release: `<li>If you use Example 2.0.x, upgrade to <a href="/project/example/releases/2.0.6">Example 2.0.6</a>.</li>`. Say so when a supported branch isn't affected. Then add any steps besides updating, and a workaround if one was tested. Mark versions that aren't released yet as expected.
- **Reported By user names:** the reporter, and anyone who reported it separately.
- **Fixed By user names:** everyone who worked on the fix, including people who reviewed or tested the merge request.
- **Coordinated By user names:** Security Team members who guided the issue. Check them against the [team's member list](https://www.drupal.org/drupal-security-team/security-team-members).

The user name fields take drupal.org usernames, which can differ from GitLab ones: flag each one you couldn't confirm. The **Update** button under each field writes the formatted credit, so don't draft that. Leave the affected versions, CVE, and publishing options to the Security Team.

## 5. Check the draft

- Every claim matches the issue, the code, or a test. Mark anything unverified.
- Only one vulnerability, and every supported branch is covered.
- The description doesn't give the exploit away.
- The mitigation doesn't understate the risk.

## 6. Hand it over

Show the draft link, then each field under its form label in the form's order, with the HTML in code blocks and the reason for each risk value. List what the user needs to confirm.

The user submits the form: never submit it for them. Suggest saving before filling in the user name fields, as the guidance recommends, and then posting the draft's link in the private issue. Post that comment only if the user approves its text.

The advisory stays unpublished until the Security Team releases it. Nothing goes to the public project before they give the date.
