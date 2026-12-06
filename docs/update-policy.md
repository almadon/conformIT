# Update policy: wait long enough, patch fast enough

**Status: adopted** on 2026-12-01 (decision #38), for repositories on GitHub.
It builds on decision #26 as corrected by #34. The Forgejo equivalents are
parked; see the end. Adopted is not the same as enforced: the table under "How
it would be enforced" says what the audit can check today.

## The problem is two clocks

A bad release is dangerous for a short time **after it is published**. A known
vulnerability is dangerous for as long as you stay unpatched **after it is
disclosed**. One waiting period cannot serve both, so this policy has two
lanes: routine updates wait, and security fixes do not.

## What the evidence says

**Most poisoned releases are caught quickly.** GitHub's July 2026 post on
[why Dependabot now waits](https://github.blog/security/supply-chain-security/the-case-for-a-cooldown-why-dependabot-now-waits-before-issuing-version-updates/)
says the September 2025 chalk and debug compromise was live for about two
hours, and that the Axios, ua-parser-js and Solana web3.js ones were caught
within hours. It chose a 3-day default.

**Longer waits catch a few more.** William Woodruff's
[sample of ten attacks](https://blog.yossarian.net/2025/11/21/We-should-all-be-using-dependency-cooldowns)
(November 2025, which the author calls very small) has eight with a window
under a week, one of about ten days, and xz-utils at about five weeks. By that
table 7 days stops eight, 14 days stops nine, and neither stops xz-utils.

**A cooldown does nothing against patient attacks.** GitHub names dormant
backdoors, maintainer sabotage and compromised build systems.

**Exploitation can be immediate.**
[VulnCheck's first half of 2026](https://www.vulncheck.com/blog/state-of-exploitation-1h-2026)
found that 23.43% of the 495 known exploited vulnerabilities it added showed
exploitation on or before the day the CVE was published. These cover all kinds
of software; the report does not separate out open-source libraries. Its
80-day median from publication to listing is not a measure of how long you
have.

**A reference point for deadlines.** CISA's
[BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk)
(June 2026, binding on US federal civilian agencies only) ranks by exposure,
known exploitation, automatability and impact, and has a three-day tier with
forensic triage. Its full table is an image that was not read here; secondary
sources report 14 and 60 day tiers (VERIFY).

**A trap.** [Renovate](https://docs.renovatebot.com/key-concepts/minimum-release-age/)
skips its own waiting period for security updates, and Dependabot does too,
but a package manager's own age setting still applies. A fix younger than that
setting fails to install. Renovate's page says the lockfile update then fails;
for pnpm it offers an opt-in exception.

## Lane 1: routine updates wait

| Release | Wait | Basis |
|---|---|---|
| patch and minor | 7 days | Evidence: covers most of the sampled attacks. Same as today. |
| major | 14 days | Judgement; the sample suggests 14 catches one more case. Same as today. |
| anything merged without a person reading it | 14 days | Judgement: with no reviewer, the wait is the main guard. Renovate's guidance for automerge is reported as 14 days (VERIFY). |
| majors of Actions and images under Dependabot | 7, then held by the reviewer to 14 | Dependabot cannot express it (#34). |

The Consigliere session proposed 14 days routine and 30 for majors. That is
defensible. On this evidence the step from 7 to 14 buys one case in ten from a
very small sample, and the cost is every ordinary fix arriving a week later.
The cost is higher wherever the security lane is weak. No source read here
supports 30.

## Lane 2: security fixes have deadlines, not delays

The clock starts when a fixed version exists, or for malware when it is
reported. These deadlines are **judgement**, informed by the evidence above,
not taken from a study.

| Case | Deadline |
|---|---|
| **Malicious package or compromised release** you have installed | Now. Remove or roll back, then **rotate every secret that machine or job could read**. Updating is not enough. |
| Known to be exploited, and reachable in something you run | 3 days |
| Critical, reachable | 7 days |
| High, reachable | 14 days |
| Anything else, including not reachable | 30 days |

**Critical vulnerabilities are flagged as soon as they are found, and the fix
starts at once.** Seven days is the latest allowed, not the target: move to a
corrected version as soon as one passes the checks below. A critical one that
is known to be exploited and reachable keeps the 3-day limit.

A malware report can be wrong: the OSV database has
[withdrawn automated false reports](https://socket.dev/blog/osv-withdraws-157-malware-reports).
Contain first (stop using the package, isolate the machine or job), confirm the
report, then clean up and rotate.

- Meeting a deadline can mean mitigating: switch the feature off, block the
  path. Record it, and still patch.
- No fixed version: mitigate within the same deadline.
- "Not reachable" is a claim. Write down why.
- Nobody has judged reachability yet: treat it as reachable.

**Going fast without going blind.** Before taking a fix younger than the
routine wait: check the advisory names that package and version; pin exactly
that version; read what changed; let CI run; have a person merge. If the
package manager's age setting blocks it, exempt **that package at that
version only**, with a reason and a removal date. Never switch the setting off.

**When the version you have is yanked.** A yanked release is one its author has
withdrawn, and a scanner such as cargo-deny will fail on it. If every older
release is also yanked, the only good version may still be inside the waiting
period. In that case, and only that case, take the newest unyanked release
before it has aged. Check that it really is the only unyanked one, pin exactly
it, read what changed, and record an exemption with the reason and a removal
date. Drop the exemption once the release has aged past the window. If an older
unyanked release exists, use that and keep waiting.

## Not falling behind is enforced too

A cooldown with no upper limit turns into never updating.

| What | Limit (judgement) |
|---|---|
| A routine update that has finished waiting | merged within 30 days, or deferred in writing with a date |
| A new major version | upgraded or deferred in writing within 90 days |
| End of life runtime or image | none in use; plan 90 days ahead |
| Cached runner and host images | refreshed weekly |
| Any exception | names one package and version or one file, with a reason and an expiry of 90 days at most |

## What also has to be true

A cooldown is one layer. Commit lockfiles with hashes and install from them
(`npm ci`, not `npm install`) in CI. Turn off package install scripts where
the build allows. Pin Actions to a commit and images to a digest. Give CI jobs
the fewest secrets and shortest-lived tokens they can work with. Publish with
trusted publishing where the registry offers it.

## Settings for installs

| Tool | Setting |
|---|---|
| npm | `min-release-age` in days (npm 11.10 or later, per two secondary sources; 11.20.0 was checked here) |
| pnpm | `minimumReleaseAge` in minutes; reported default 1440 since pnpm 11 |
| pip | `--uploaded-prior-to P7D`; pip's guide lists the option from 26.0, with the `P7D` form marked 26.1 |
| Yarn, Bun, uv | have settings; defaults and syntax not confirmed here (VERIFY) |

These act when versions are chosen. A lockfile install takes what the lockfile
says.

## How it would be enforced

| Rule | Check today | Still to build |
|---|---|---|
| Cooldown configured | yes, a warning | fail once projects have had time to adopt |
| Known vulnerability present | yes, a failure | |
| Fix available past its deadline | no | compare the fix's publication date with the table; severity can come from the advisory, reachability needs the project's written claim |
| Malicious package present | not specifically | treat OSV malware advisories as critical (VERIFY how the scanner reports them) |
| Routine updates left unmerged | no | age of open updater pull requests; needs host access, GitHub and Forgejo separately |
| End of life | yes, a failure | |
| Exception expired | no | require an expiry on each exception comment and fail past it |

Until the second, third, fifth and seventh rows are settled, the deadlines are
a promise a person keeps, not something the audit proves. A scheduled audit
also only finds a late fix as often as it runs: weekly is too slow for a 3-day
deadline, so the audit would need to run daily, or the updater's security
alerts must reach a person.

**A GitHub trap.** From 2026-12-08,
[GitHub turns Dependabot alerts off](https://github.blog/changelog/2026-11-10-dependabot-alerts-will-pause-on-inactive-repositories/)
on most repositories with no activity in a year. A push or the repository
setting turns them back on. The notice does not say whether security updates
or malware alerts are affected. A quiet repository cannot rely on alerts
alone; a daily scan from outside it still sees it.

## Still open

1. When missing a deadline starts failing the audit.
2. The checks listed above as still to build.

## Not read or not verified

CISA's tier table; the full Renovate page (about half was read word for word);
Yarn, Bun and uv documentation; the external 21-incident review GitHub cites.
There is no study here measuring how long poisoned releases stay available
across a large sample.

## Parked: Forgejo

The maintainer asked to settle GitHub first. Kept here so it is not lost:

- Forgejo has no vulnerability-alert API, and Dependabot does not run there.
  Renovate is the updater.
- Renovate's `osvVulnerabilityAlerts` is experimental and covers direct
  dependencies only, so the 3 and 7 day deadlines there depend on a daily scan
  that a person reads.
- Command-line scanners such as OSV-Scanner should run in Forgejo Actions;
  none has been tested there.
- The renovate configuration in
  [dependency-updates.md](dependency-updates.md) still stands as a starting
  point.
