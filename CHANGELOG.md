# Changelog

Versions: releases are dated, `YEAR.MONTH.NUMBER`, starting with `2026.12.1`.
The older tags `v1` to `v4` stay where they are. A release tag is never moved.
Each entry has a type, a link to the pull request, and the reason for the change.

This file starts at pull request 3, after `v4`. Earlier history is in the git
log, [docs/decisions.md](docs/decisions.md) and [docs/STATE.md](docs/STATE.md).

## Unreleased

### Changes

- **Added**: A rule that real values (keys, tokens, usernames, personal hostnames,
  addresses, anything from a private repository) are never written to a repository
  that is not private, checked before the write and not only after. It comes with
  a short instruction for `AGENTS.md`, a denylist scanner whose list is kept
  outside the repository, and a workflow template. Nothing fails an audit; the
  workflow warns until you supply the denylist.
  ([#38](https://github.com/almadon/conformIT/pull/38))

## [2026.12.3] - 2026-12-06

### Breaking changes

**Since 2026.12.1** (carried for about five releases)

- **Changed (breaking)**: With no `targets`, the reusable audit now audits the
  repository that calls it, not conformIT's own list. List `targets` if you
  relied on the old behaviour. ([#29](https://github.com/almadon/conformIT/pull/29))
- **Changed (breaking)**: A match against known malware is now critical and
  fails the run. Act on the finding; there is no switch to ignore it.
  ([#18](https://github.com/almadon/conformIT/pull/18))

A small release: one rule added to the update policy. Nothing new fails an
audit, and nothing newly breaks.

### What you need to do

1. Nothing is required. Move your pin to `@2026.12.3` to stay current.

### Changes

- **Docs**: A yanked release is now a second reason to take a version before the
  cooldown has passed, when every unyanked release is still inside the window.
  The exemption needs a recorded reason and a removal date, like a security fix.
  This came from flashDK, where cargo-deny failed on a yanked crate and the only
  good release was 4 days old. ([#37](https://github.com/almadon/conformIT/pull/37))

## [2026.12.2] - 2026-12-05

### Breaking changes

**Since 2026.12.1** (carried for about five releases)

- **Changed (breaking)**: With no `targets`, the reusable audit now audits the
  repository that calls it, not conformIT's own list. List `targets` if you
  relied on the old behaviour. ([#29](https://github.com/almadon/conformIT/pull/29))
- **Changed (breaking)**: A match against known malware is now critical and
  fails the run. Act on the finding; there is no switch to ignore it.
  ([#18](https://github.com/almadon/conformIT/pull/18))

This release adds default-branch protection and changelog checks, rules for
breaking changes and design practice, and three README frameworks. Nothing new
fails an audit, and nothing newly breaks: the two changes above arrived in
`2026.12.1`.

### What you need to do

1. Nothing is required. To get the new audit warnings in your own repository,
   move your pin to `@2026.12.2`.

### Changes

- **Docs**: conformIT's own README now follows its standard: a banner, separate
  status and LLM boxes, and the standard section order, which it had been failing
  its own audit on. ([#36](https://github.com/almadon/conformIT/pull/36))
- **Added**: Three README frameworks (Showcase, Field Guide, Reference Card) with
  templates, a recolourable banner and logo, and a guide. Project status and LLM
  use now each have their own admonition so neither is missed, replacing the
  single combined block. ([#35](https://github.com/almadon/conformIT/pull/35))
- **Docs**: Corrected the writing goal: documentation should ideally not sound
  like an LLM wrote it, where that is possible and appropriate. LLM use is still
  disclosed; this is about quality.
  ([#34](https://github.com/almadon/conformIT/pull/34))
- **Docs**: Added loosely held design practice: friendly prose that need not pass
  as human, interfaces that wear their project's own brand instead of a generic
  look, and READMEs that are good to look at and easy to scan. Nothing new fails
  an audit. ([#33](https://github.com/almadon/conformIT/pull/33))
- **Added**: Breaking changes must open the release notes, with notice a few
  releases before and about five after, because readers skip releases. The audit
  warns when a marked break is buried.
  ([#32](https://github.com/almadon/conformIT/pull/32))

- **Docs**: Settled four backfill questions the first trial raised: when to cite
  a pull request, versions that were never released, history inherited by forks,
  and correcting published release notes, so projects do not each guess.
  ([#31](https://github.com/almadon/conformIT/pull/31))

- **Added**: Default branches must block force pushes and deletion, so history
  others have pulled cannot be rewritten or removed by one command. Pull
  requests, approvals and checks stay optional, by the maintainer's choice. The
  audit warns when a public GitHub repository lacks either block.
  ([#30](https://github.com/almadon/conformIT/pull/30))

## [2026.12.1] - 2026-12-03

The first dated release, and the first since `v4`. conformIT now checks much
more than documentation: where your dependencies and workflows are exposed,
whether new releases wait before you adopt them, licences, and the basics of
usability. It can tell you when something needs you, and it is easier to set up
for your own repositories: one copied file audits the repository it is in.

conformIT comes with no warranty and is not a legal or security authority. Its
checks are automated and heuristic.

### What you need to do

1. **Move your pin** from `@v4` to `@2026.12.1`. After that, Dependabot can
   propose new releases; see `docs/adopting.md`.
2. **Expect new findings.** Most are warnings. Two things now fail loudly: a
   match against known malware is critical and fails the run, and a critical
   vulnerability gets its own urgent line.
3. **If you publish reports,** check that the secret named in your workflow
   matches one your repository can read. A mismatch now warns.
4. **If you left `targets` unset,** it now audits your own repository. Before,
   it audited conformIT's own list, which was wrong.
5. **Optional:** publish from a job with no scanner
   (`scripts/setup-report-encryption.sh`), and add notifications.

### Changes

- **Fixed**: The reusable audit is now usable by anyone. With no `targets` it
  audits the calling repository, private ones included, instead of conformIT's
  own list; a reporting repository is optional; and a smoke test runs that path on
  every pull request. Added a copy-one-file template, a Dependabot template and a
  guide to setting up and staying current.
  ([#29](https://github.com/almadon/conformIT/pull/29))
- **Security**: The dependency checks now fetch only `https` addresses, because a
  host name can come from the repository being scanned, and the audit's first
  checkout no longer leaves credentials on disk. Found by semgrep and zizmor
  running on conformIT itself.
  ([#29](https://github.com/almadon/conformIT/pull/29))
- **Fixed**: An audit with a misnamed reporting secret ran green and published
  nothing; it now warns loudly. The changelog check reads types from `### Added`
  style subheadings. Added guidance for backfilling changelogs and cutting
  releases, and `almadon/almadon.dev` to the audited repositories.
  ([#28](https://github.com/almadon/conformIT/pull/28))
- **Security**: The audit no longer needs the reporting token in the job that runs
  scanners. Reports are encrypted there and published by a separate job that runs
  no scanner, after the token shared a machine with downloaded tools. One command
  sets it up; until then the old path runs with a warning.
  ([#27](https://github.com/almadon/conformIT/pull/27))
- **Added**: Notifications through Apprise. The audit sends a short message,
  with counts and a link and no finding details, when it finds something
  critical, fails or stops, and a workflow can send one when a build fails. A
  target is one Apprise URI per line, with tags to route by severity, kept in an
  `APPRISE_CONFIG` secret. Chosen so that a person hears about a leak or a
  malicious package the day it is found. ([#26](https://github.com/almadon/conformIT/pull/26))
- **Added**: Permanent tests for the audit's checks, run on every pull request,
  after fixtures built during each change were being thrown away. They found a
  changelog check that counted "Fix bug" as a typed entry.
  ([#25](https://github.com/almadon/conformIT/pull/25))
- **Added**: The audit warns when a dependency's licence may conflict with the
  project's (unknown, source-available, AGPL or SSPL, GPL against a permissive
  project, or a newer version with stricter terms). A missing `LICENSE` stays a
  failure. Neither is legal advice. ([#24](https://github.com/almadon/conformIT/pull/24))
- **Docs**: State that conformIT gives no warranty and is not a legal or security
  authority, in the README and at the top of every audit report, so findings read
  as prompts rather than rulings. ([#23](https://github.com/almadon/conformIT/pull/23))
- **Docs**: Added a standard for changelogs and versioning, a template, and a
  check that entries have a type, a reference and a reason. Versioning is a soft
  preference, because the standard's focus is transparency of changes, not a
  naming scheme. ([#22](https://github.com/almadon/conformIT/pull/22))
- **Docs**: Defined six project types, the traits that switch rules on, and a
  secure default for each, because one set of rules did not fit a library, a
  plugin and a running service alike. ([#21](https://github.com/almadon/conformIT/pull/21))
- **Changed**: The audit now runs daily instead of weekly, because the update
  policy gives a critical, exploited vulnerability three days and a weekly scan
  cannot meet that. Added a guide to the GitHub security tools and Dependency
  Review and zizmor templates.
  ([#20](https://github.com/almadon/conformIT/pull/20))
- **Added**: The audit runs zizmor, which finds security problems in GitHub
  Actions workflows, after attacks in March 2026 on scanner Actions that rewrote
  version tags. CI installs a pinned, checksum-checked release.
  ([#19](https://github.com/almadon/conformIT/pull/19))
- **Security**: A match against a known-malware record now counts as critical
  and fails the run, and a critical (CVSS 9.0 or higher) vulnerability gets its
  own urgent line naming a fixed version. Both used to be hidden in the general
  vulnerability count. ([#18](https://github.com/almadon/conformIT/pull/18))
- **Docs**: Adopted the update policy: 7 and 14 day waits for new releases,
  deadlines for security fixes, and limits on falling behind.
  ([#17](https://github.com/almadon/conformIT/pull/17))
- **Added**: New projects start on `main`, with an audit warning when the
  default branch is something else or a workflow still names `master`.
  ([#16](https://github.com/almadon/conformIT/pull/16))
- **Added**: A comment, `conformit:allow-unpinned` with a reason, records that a
  requirements file is unpinned on purpose; the floating-reference comment now
  also needs a reason. Added the guide to pinning and updates.
  ([#15](https://github.com/almadon/conformIT/pull/15))
- **Fixed**: The private-address scan dropped a whole line if it held one exempt
  address, hiding a real address beside it. Placeholder emails, clone URLs and
  `example` hostnames no longer fail the audit.
  ([#13](https://github.com/almadon/conformIT/pull/13))
- **Fixed**: The cooldown check required `semver-major-days` on every Dependabot
  entry, but Dependabot does not support it for GitHub Actions or Docker, so
  following it could make Dependabot reject the file.
  ([#12](https://github.com/almadon/conformIT/pull/12))
- **Fixed**: A compliant inline `cooldown: {default-days: 7, ...}` was reported
  as unset, and a commented-out cooldown counted as present.
  ([#11](https://github.com/almadon/conformIT/pull/11))
- **Docs**: The em dash rule covers prose and comments, not code.
  ([#10](https://github.com/almadon/conformIT/pull/10))
- **Added**: The audit checks usability and accessibility signals in projects
  with a screen: viewport tag, language, alt text, motion, focus, a text size
  control, viewport tests. Text size is now a required option.
  ([#8](https://github.com/almadon/conformIT/pull/8))
- **Docs**: Usability and accessibility options became the fixed part of the
  interface standard; colour palettes became examples.
  ([#7](https://github.com/almadon/conformIT/pull/7))
- **Docs**: Added the wizard rule: collect answers, show what will happen, and ask
  before applying. ([#6](https://github.com/almadon/conformIT/pull/6))
- **Added**: A standard README order, a visual style, UI copy guidance, and a
  check of README sections, a top graphic and relative links.
  ([#5](https://github.com/almadon/conformIT/pull/5))
- **Docs**: Recorded the Consigliere session's proposed design principles with a
  triage; none adopted. ([#4](https://github.com/almadon/conformIT/pull/4))
- **Added**: A check that a release-age cooldown is configured, plus dependency
  and supply-chain checks (known vulnerabilities, outdated packages, Actions and
  base images). ([#3](https://github.com/almadon/conformIT/pull/3))
