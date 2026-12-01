# GitHub security toolchain

What a conforming repository on GitHub runs to avoid poisoned packages and to
find vulnerabilities. The timing rules are in
[update-policy.md](update-policy.md). No tool here catches everything.
Forgejo equivalents are parked there.

## Every repository

- Commit lockfiles, and install from them in CI (`npm ci`).
- Configure the cooldown: [dependency-updates.md](dependency-updates.md).
- Turn package install scripts off in CI where the build allows
  (`npm ci --ignore-scripts`), and check the build still works.
- Scan with OSV-Scanner **daily**. The conformIT audit does this for the
  repositories it covers; use
  [`conform-audit.yml`](../templates/.github/workflows/conform-audit.yml).
  A weekly scan cannot meet a 3-day deadline.
- Switch on Dependabot security updates and malware alerts in the repository's
  settings. Alerts can be
  [turned off on quiet repositories](https://github.blog/changelog/2026-11-10-dependabot-alerts-will-pause-on-inactive-repositories/),
  so keep the outside scan too.

## Public repositories also run

| Tool | Does | Template |
|---|---|---|
| Dependabot | alerts and update pull requests | see dependency-updates.md |
| Dependency Review | blocks a pull request that adds a vulnerable dependency; make it required | [`dependency-review.yml`](../templates/.github/workflows/dependency-review.yml) |
| CodeQL | dataflow analysis of your code | [`codeql.yml`](../templates/.github/workflows/codeql.yml) |
| zizmor | security problems in workflows | [`zizmor.yml`](../templates/.github/workflows/zizmor.yml) |

Dependency Review needs paid code security on a private repository, and
third-party sources say CodeQL does too (VERIFY against GitHub's plans).
Dependency Review's page does not say it detects malware, so do not count on
it for that. zizmor and OSV-Scanner work on private repositories as
command-line tools.

## Rules for any scanner

A scanner runs inside CI, and in March 2026 attackers
[rewrote release tags of two scanners' Actions](https://www.sysdig.com/blog/teampcp-expands-supply-chain-compromise-spreads-from-trivy-to-checkmarx-github-actions).

1. Pin it to a full commit SHA, or a download to a checksum.
2. Pin the tool version an Action installs, too. Some default to the latest.
3. Give its job no secrets and read-only permissions. Publish results from a
   separate job.
4. Make its updates wait like any other dependency.

## Install firewall: to be tried

A firewall refuses a bad package while it is being installed. One is to be
tried on one project before any is required. **None has been chosen or
tested.** Candidates: [Safe Chain](https://github.com/AikidoSec/safe-chain)
(blocks known npm and Python malware and young releases; AGPL or commercial,
so read its terms for commercial work),
[Datadog Supply Chain Firewall](https://github.com/DataDog/supply-chain-firewall)
(Apache-2.0; features not evaluated) and Socket Firewall Free (terms not
checked). GitHub's own package firewall is a preview for Enterprise Cloud, npm
only.

A trial passes if it blocks a harmless test package the vendor provides,
does not break the project's install, lets a vetted security fix through, and
its terms allow the use.

## Not yet met by conformIT itself

- Its reusable audit installs and runs scanners in the same job whose later
  step holds the reporting token, against rule 3.
- It installs semgrep by version, without hashes for semgrep's own
  dependencies, against rule 1.
- It has no Dependabot configuration of its own.
