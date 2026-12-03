# Project types and secure defaults

**Status:** the six types, the traits and the defaults are accepted by the
maintainer. Rows marked **new**, and anything about how a rule is checked, are
still proposals (decision #42). Nothing here is checked by the audit yet.

The standards assume one kind of project. A library, a plugin and a running
service need different answers to the same question, so each project says what
it is, and gets defaults that are safe if nobody changes anything.

## How to declare

One line in `AGENTS.md`:

```text
Project type: service. Traits: has-state, own-ui, exposed.
```

A repository with several parts declares each by folder. **A project that
declares nothing is treated as a service**, the strictest ordinary case. If two
types fit, take the stricter rule for each question.

## How strong a rule is

| Strength | Meaning |
|---|---|
| **Required** | Departing needs a recorded exception that expires |
| **Default** | Follow it, or record why not |
| **Example** | A good way to do it. Choose freely |

The format of an exception is the next piece of work. Until then, use the
markers that exist and a decision entry.

## The six types

| Type | It is | Who is exposed if it goes wrong |
|---|---|---|
| **library** | code others install into their own project | everyone who depends on it |
| **plugin** | code that runs inside a host application (a Home Assistant integration) | users of the host, with the host's access |
| **service** | something you deploy and leave running, a web app included | its users, its data, its network |
| **tool** | something a person runs when needed, for you or your team | whoever runs it, with their credentials |
| **fork** | someone else's project, kept to carry a change | you, plus whoever relies on your copy |
| **archived** | no longer developed (deprecated, replaced or abandoned) | anyone still running it |

A command-line program you publish for others is a **library** for what it
publishes. "Internal" lowers the documentation burden, never the security one:
a tool often runs with the most powerful credentials you have.

## What is core and what is opinion

conformIT's focus is **uniformity in** credits, documentation quality,
security, vulnerability fixes, disclosure of LLM use, transparency of decisions
and changes, good housekeeping, and **being able to audit all of that
automatically**. Those are Required, or Defaults with a check.

Design and development preferences are **soft**: the versioning scheme, the
layout of a README, diagram and colour style, branch conventions beyond `main`.
They are Defaults or Examples, and the audit never fails a project over them.
The same goes for a project's own licence: conformIT asks that it be stated and
true, not which one it is.

## The floor, for every type

All **Required**:

- No secret in the repository. One that gets in is rotated, not just deleted.
- Known malware is handled at once, as in
  [update-policy.md](update-policy.md).
- CI tokens start read-only, and scanners get no secrets.
- A licence that is true. A fork keeps its upstream's.
- The repository says what it is and whether it is maintained.

## Pinning: what you publish and what you run

These are different questions. **What you publish** is the set of versions you
let other people's installs use. **What you run** is what your own build, tests
and deployments use.

| Type | What you publish | What you build, test and run |
|---|---|---|
| library | **Compatible ranges**, not exact pins. State the oldest version you support. No lockfile imposed on users | Locked. CI **also** tests the newest versions the ranges allow, so you learn of a break before users do |
| plugin | What the host's packaging requires (some require exact pins; follow it). **State the host versions you tested** | Locked. Test against the oldest and newest supported host version |
| service | Nothing | Everything pinned and reproducible: lockfiles, images by digest, Actions by commit |
| tool | Ranges if others install it | Locked |
| fork | Upstream's choices | Upstream's, plus a lock where you deploy it |
| archived | Frozen | Frozen, and not run |

**Deliberately tracking latest** (a linter that should notice new rules, a
canary job) is allowed as a Default departure, never in anything deployed. It
needs a reason, a review date, and **a record of the version that actually
ran**, so a run can be explained afterwards.

A cooldown only makes a release **eligible**. An updater still has to propose
it and a person merge it. Versions pinned by hand and images cached on a
runner do not move by themselves.

## Updates and security deadlines

All types except archived use an updater with the cooldown in
[update-policy.md](update-policy.md). What a security deadline asks for
depends on who runs the code.

| Type | The deadline is met when |
|---|---|
| service | the fixed version is **running**, not merely merged |
| tool | the fixed version is merged and those who run it have it |
| library | if your range or bundle forces the vulnerable code on users, a **release** raises the floor or replaces it. A range that already allows the fix needs your lock updated and a note to users |
| plugin | a release is available to host users. Where the host controls the version, report it upstream and mitigate |
| fork | the fix is taken from upstream or applied, and deployed wherever you run it |
| archived | nothing can be promised. **Stop running it**, and say it is unsupported |

Critical vulnerabilities start at once; the table of days in the update policy
is the latest allowed. When there is no fix or nobody can act, record a
mitigation, or an accepted risk with an owner and an expiry date.

## Secure defaults by type

**R** required, **D** default, **-** does not apply. "Trait" rows apply when
the trait below does. Items marked **new** do not exist in the standards today.

| Parameter | library | plugin | service | tool | fork | archived |
|---|---|---|---|---|---|---|
| Start on `main` | R | R | R | R | upstream's | - |
| Tests run on every pull request (**new**) | R | R | R | D | upstream's | - |
| `main` blocks force pushes and deletion | R | R | R | R | upstream's | - |
| Checks must pass before merging to `main` (optional, off by default, decision #51) | - | - | - | - | - | - |
| Daily secret scan | R | R | R | D | R if run | - |
| Daily dependency scan | R | R | R | **R if it has dependencies**, else - | R if run | - |
| Lockfile for what you run | R | R | R | R | D | - |
| Images by digest, Actions by commit | R | R | R | D | D | - |
| Publish from CI with short-lived credentials where the registry allows (**new**) | R | D | - | D | D | - |
| A previous release stays installable | R | R | - | D | - | - |
| Roll back a failed change automatically (principle 12) | - | trait | R | trait | trait | - |
| Backup, with a restore actually tried (**new**) | - | trait | trait | trait | trait | keep the last one |
| Inward by default: no open ports, authentication on (security rule 5) | - | trait | R | trait | trait | - |

Decided by the maintainer: a tool with dependencies is scanned. Where a
requirement is optional, it is **enabled by default**: switching it off is the
recorded departure, not switching it on.

## Documentation by type

| File | library | plugin | service | tool | fork | archived |
|---|---|---|---|---|---|---|
| README | full | full, with tested host versions | full | short: what, run, risks | upstream's, plus a note on what differs | deprecation notice only |
| LICENSE | R | R | R | R | upstream's | R |
| AGENTS.md, STATE.md, decisions.md | R | R | R | D | one file covering the fork's own changes | - |
| CHANGELOG.md | R | R | R | D | your changes only | - |
| ownership.md | - | trait | R | trait | trait | - |
| security.md | D | trait | R | trait | - | - |
| How to report a vulnerability (**new**) | R | R | R if others use it | - | upstream's | say it is unsupported |
| architecture.md, credits.md | when there is something to say | same | same | same | - | - |

## Traits

A trait switches rules on, whatever the type.

| Trait | Means | Switches on |
|---|---|---|
| **own-ui** | the project draws its interface | all of [accessibility.md](accessibility.md) and [ui-copy.md](ui-copy.md) |
| **host-ui** | a host application draws it (Home Assistant forms, an embedded panel) | the words are yours; record each accessibility option as **offered, controlled by the host, or not applicable**. Anything you draw yourself is own-ui |
| **terminal-ui** | a command-line or text interface | meaning never in colour alone, respect `NO_COLOR`, usable when narrow. Browser viewport widths do not apply |
| **has-state** | keeps data or settings that matter | backup with a tried restore; before a data migration, a backup **and** a written way back |
| **exposed** | reachable by other machines | inward by default; each public exposure is a recorded decision |
| **sensitive** | handles secrets or personal data | security.md, and the data's retention |
| **wizard** | ships guided setup | ask before applying (principle 13). A step that must come first, such as creating a key, is an **announced stage with its own approval** |
| **auto-apply** | changes running configuration by itself | rollback with a health gate (principle 12) |
| **public** | the repository is public | the public-repository scans, with generic example values |

Private or public never changes the floor.

## Forks and archived projects

**Fork.** Its style, branch name and structure are upstream's; do not restyle
it. Record why it exists and what it changes, and when you last took
upstream's changes. Check upstream for security fixes on the same daily
rhythm. A fork that has stopped tracking upstream is no longer a fork: give it
the type it really is. Marking it exempt in its README turns off style and
branch checks only. The floor stays.

**Archived.** Archive it on the host, remove deploy credentials, turn off
scheduled jobs and publishing, and say in the README what replaces it. **If
something still runs it, it is not archived**: it is a service or tool you
are not maintaining, which is a risk to record with an owner.

## Choosing, quickly

1. Is it still developed? No: **archived**, if nothing runs it.
2. Is it mainly someone else's code you track? **fork**.
3. Does it run inside another application? **plugin**.
4. Do others install it into their own code or machine from a release?
   **library**.
5. Does it keep running after you walk away? **service**.
6. Otherwise: **tool**.

## Open questions for the maintainer

1. The **new** rows are explained in the next piece of work (tests on pull
   requests, tried restores, short-lived publishing
   credentials, a way to report vulnerabilities) and wait for a decision.
2. How often a restore must be tried. Every 90 days is suggested, as
   judgement.

## Not checked

The type of each existing project has not been assigned. No packaging rule of
any particular host was looked up. The audit does not read a declared type.
