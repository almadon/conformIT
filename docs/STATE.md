# Where this got to

Working notes for conformIT itself. Delete this file once the standards
have been applied to a real project and the process has settled. Per
[documentation-standard.md](documentation-standard.md), `STATE.md` is the
one document with an expiry.

**Last updated:** 2026-12-05. Released 2026.12.1; since then #30 to #35 merged
(branch protection, changelog and breaking-change rules, design practice, three
README frameworks), unreleased. conformIT's README moved to its own standard.
Open: a 2026.12.2 release waits on the maintainer; no Dependabot config or
commit-msg hook installed here.

Earlier, 2026-12-03. Merged #28. Preparing the first dated release,
2026.12.1: the reusable audit now audits the caller's own repository by default,
reporting is optional, and adopter templates and a guide exist (#50). flashDK
still needs its secret name fixed and its pin moved (the maintainer's).

Earlier, 2026-12-03. The three-job audit ran and published for the
first time (#48). Found: flashDK publishes nothing because its secret name does
not match (the maintainer's to fix), and the changelog check rejected
subheading-style changelogs (#49). No project calls conformIT except flashDK.

Earlier, 2026-12-01. Merged #22 to #26 and deleted the merged branches.
In review: reports are published by a job that runs no scanner (#48). Until the
maintainer runs `scripts/setup-report-encryption.sh`, the old single-job path
runs with a warning. Not yet run on GitHub: the new three-job audit, a real
Apprise send, and the other new checks.

Earlier, 2026-12-01. Built, not yet merged: a changelog and versioning
standard (#43), a no-warranty and not-an-authority statement (#44), dependency
licence alerts with a required project licence (#45), permanent tests (#46) and
Apprise notifications (#47). Not yet run for real: a send through Apprise, and
the new workflows. Known gap: the audit job still holds the reporting token
alongside the scanners; the notification credentials do not.

Earlier, 2026-12-01. Merged to `main`: the update policy, malware and
critical flags, zizmor, a daily audit and the GitHub toolchain, and project
types (#17 to #21). In progress: a changelog and versioning standard with a check
and conformIT's own `CHANGELOG.md` (#43, versioning soft). Known gap: the
reporting token shares a job with the scanners.

Earlier, 2026-12-01. The update policy is adopted for GitHub (#38).
Known malware is now critical and critical vulnerabilities are named with a fix
(#39), the audit runs zizmor (#40), runs daily, and a GitHub security
toolchain is written down with templates (#41). Not run for real: zizmor, a
real malware record, the new templates. Open: move report publishing to a job
without scanners, hash-pin semgrep, choose a firewall to try, build the
deadline checks. Forgejo equivalents are parked.

Earlier, 2026-12-01. Projects start on `main`, with an audit warning
as backstop (decision #37). Pull request #15 (decision #36), closed by
mistake, was reopened and merged. A revised update policy (decision #38) is
drafted and waits for the maintainer. No repository has been renamed.

Earlier, 2026-11-25. Corrected the cooldown check: Dependabot has no
`semver-major-days` for Actions or images, and earlier guidance asked for it
(decision #34). Placeholder addresses now pass the scanners, and a bug that hid
a real private address beside an exempt one is fixed (#35). Added a recorded
exception for unpinned files and `docs/dependency-updates.md` (#36). Open: how
to hold major Action and image updates 14 days (#34), and whether a declared
private repo may downgrade the private-address check (not built).

Earlier, 2026-11-27. First adoption reports (decision #33): fixed a
cooldown-check bug that reported compliant inline Dependabot mappings as unset,
added a per-line floating-ref exception and a Home Assistant manifest warning,
and documented module READMEs and extra sections. Open: two sensitive-content
scanner false positives (email-shaped clone URLs, placeholder tailnet hosts)
await a maintainer decision.

Earlier, 2026-11-26. The em dash rule is now scoped to prose and
comments, not code (decision #32): the standard says so, and the repo's own
check command reads Markdown only. The audit scanner was already prose-only.

Earlier, 2026-11-24. Accessibility audit check, a required text size
control and viewport testing (decision #31): `docscheck.py ui` scans source for
a viewport tag, lang, alt text, motion and focus handling, a text size control,
viewport tests and an accessibility statement. Source scan only, WARN only, not
tried on real UI projects other than AnjunaTree.

Earlier, 2026-11-24. Usability and accessibility standard (decision #30): `docs/accessibility.md`
fixes the options and the floor, and the palettes in `visual-style.md` are
examples. Reporting works again: a run dispatched later on 2026-11-24 published to `almadon/conformIT-reporting`, so the 403s in decision #25 are fixed (the earlier entry below saying the token needs recreating is superseded). Still open: conformIT's own README does not yet meet its own order, and the new checks have not been tried on the Home Assistant, Novak or Cmdr projects.

Earlier, 2026-11-24. The wizard rule as design principle 13, with decision #29. No audit check.

Earlier, 2026-11-24. Documentation pass (decision #28): a standard README order, `docs/visual-
style.md`, `docs/ui-copy.md`, a deprecated-repo README template, a diagram
template, and a README order and link check (`docscheck.py`). Proposals from
ha-propsense, the Cmdr notes, Novak Konzol and Consigliere are folded in.
conformIT's own README fails the new check and has not been rewritten.
Proposals from ha-niimbridge, ha-unity and ha-letpot had not arrived.

Earlier, 2026-11-24. Recorded the Consigliere session's eight proposed principles (13 to 20) as
decision #27 with a triage, not adopted. A scanner false positive on email-
shaped clone URLs is confirmed and not fixed.

Earlier, 2026-11-24. Release-age cooldown (decision #26), requested by the Projects Coordinator
after a stale cached `node:22-bookworm` image broke the burnand.shop build. A
`cooldown` audit check reads config only and warns on a missing Dependabot or
Renovate cooldown, a Forgejo repo with no security-update path, missing npm or
pnpm release-age settings, and base images with no digest. conformIT itself
has no updater config and does not conform. The audit cannot see the runner
image age that caused the incident; that fix belongs to the Consigliere
session on Sibeles. Renovate's digest handling needs a version check (see
#26).

Earlier, 2026-10-26. Fifteenth session: conformIT moved to
`almadon/conformIT` for good (decision #25). Every live reference was
repointed; the history in earlier decisions was not rewritten. Found that the
weekly audit has failed since 10-05; the 10-19 log shows a 403 at the
publish step because `main` still pointed at `placidIT/conformIT-reporting`; fixed by this
change, but the token still needs recreating by the maintainer (checklist in
#25). Also drafted, uncommitted until now: principle 12 (known-good
fallback) and the `docs/ownership.md` standard, from the Consigliere session
(decision #24).

Fourteenth session (2026-10-12): added dependency and
supply-chain checks (decision #23), at the request of another Claude
session relaying the maintainer after a manual sweep: known
vulnerabilities (one `osv-scanner` binary covering npm, PyPI and Cargo),
lockfile hygiene, outdated direct dependencies, deprecated packages and
Action runtimes, outdated or floating Actions refs on GitHub and Forgejo,
and end-of-life base images. Built and tested locally against fixtures and
five real repos; **not yet run in CI**, because nothing here is pushed.
Two things from the request were not done as asked. The private Forgejo
repos are not in `registry/targets.yaml`, since that file is public and
naming a private host there breaks `security-posture.md` rule 9; they go in
the gitignored `registry/targets.local.yaml` instead (template:
`registry/targets.local.example.yaml`), run locally. And I fixed a bug in
my own earlier work found while writing the sibling code: a crashing
gitleaks or semgrep used to be reported as a PASS. Also found the data
volume full mid-session; roughly 700 MiB of that was my own scratch clones
and venvs, since removed.

Thirteenth session (2026-10-07, later): conformIT is now
`placidIT/conformIT`; `SerenIT-org` was renamed and Consigliere went back to
`almadon/Consigliere` as a separate project (decision #22). Every live
reference, the local remote and the flashDK fix were repointed, after
checking the placidIT repos and tags exist. The older notes below that name
`SerenIT-org` are history, not instructions. What this changes for the
maintainer: `CONFORMIT_REPORTING_TOKEN` must be scoped to
`placidIT/conformIT-reporting`, not the `SerenIT-org` repo the Eleventh
session note below asks for.

Twelfth session (2026-10-07, earlier): checked the one deployed
external caller, `flashctrl/flashDK`, after the move. Three separate
problems, only one of them the move (decision #21 addendum). Its
`uses:` still named `almadon/conformIT`, which GitHub does **not**
redirect for reusable workflows (verified, not assumed), so `main` could
not even parse; a fix is open as
[flashDK#16](https://github.com/flashctrl/flashDK/pull/16), run against
its branch and green through the audit step. Its pin was also still
`@v1`, because the v2/v3/v4 bumps I reported earlier were pushed to a
branch that had already merged and never reached `main`. And its
scheduled publish has been failing since 2026-09-28 with
`Authentication failed` on the reporting token, which predates the move
and needs a new token from the maintainer. Unmerged, and unfixed until
that token is replaced.

Eleventh session (2026-10-06): the maintainer moved
conformIT, Consigliere and its fleet template from the `almadon` account
to the `SerenIT-org` organization. Updated every live reference (README,
`registry/targets.yaml`, both workflows, the adopter template) and left
the older entries in this file and in `docs/decisions.md` as they were,
since they record what was true when written. The private reporting repo
was not part of the move: `almadon/conformIT-reporting` still holds real
findings, so it was left alone, and a clean public template plus an
org-owned private copy were created instead (decision #21). Not done and
not doable from here: a new fine-grained token for the new reporting
repo. Until the maintainer replaces the `CONFORMIT_REPORTING_TOKEN` secret
with one scoped to `SerenIT-org/conformIT-reporting`, the publish step
will fail.

Tenth session (2026-08-28): added a `chats/` session-log
convention (decision #20) and a modularity/portability design principle
(decision #19, `design-principles.md` rule 11), both maintainer-
proposed. Gave conformIT its own root `.gitignore` for the first time
in the process (a real, independent gap, found while implementing this,
not caused by it). The audit checks `chats/` hygiene for real via
`git ls-files`, not just whether a `.gitignore` file happens to exist;
tested against all three states (absent, present-and-ignored,
present-and-committed) before trusting it. One thing this session
couldn't do: locate the original conversation that proposed the `chats/`
convention. Searched exhaustively across other Claude Code sessions and
found nothing; implemented from the maintainer's restated description
instead, and said so in decisions.md #20 rather than presenting the
search as more conclusive than it was.

Ninth session (previous day): made the audit portable
(`.github/workflows/reusable-audit.yml`, `on: workflow_call`) so any
org can adopt it without a GitHub App, tested against a genuine cross-
org caller (`flashctrl/flashDK`, PR pending review), plus a fork-
portability fix and a "reference or fork?" comparison in README.md
(decisions.md #17). Then added a SAST check via semgrep, with CodeQL
offered as a separate opt-in template for adopters who want deeper,
per-repo-configured analysis (decisions.md #18). Two real bugs caught
by checking documentation before writing code rather than by running it
and finding out: a bare `actions/checkout` inside a reusable workflow
checks out the *caller's* repo by default, not conformIT's own; secrets
can't be referenced directly in a step's `if:` (a second instance of
that exact gotcha).

Eighth session (previous day): the maintainer asked
whether reports should go to a private "meta" repo instead of
conformIT's own public job summary. Built `almadon/conformIT-reporting`
(private) plus a `--detail-dir` split in `scripts/conform.sh audit --all`
so the public summary carries counts only and the private repo carries
full per-finding detail (decision #16). Found and fixed two real gaps
while building it: the email check had been printing the actual
discovered address into the public summary this whole time (unlike the
secrets and private-URL checks, already redacted), and it didn't
recognize GitHub's own `users.noreply.github.com` convention, which this
same workflow's own bot commits use. **Now live end to end**: the
maintainer added `CONFORMIT_REPORTING_TOKEN` the same day, the workflow
was triggered by hand to confirm rather than waiting for the Monday
schedule, and the full path worked on the first real run, including the
real `gitleaks` engine in CI (not the local heuristic fallback). One
non-blocking finding from that run: GitHub flagged the pinned
`actions/checkout` SHA as targeting the deprecated Node 20 runtime,
auto-forced onto Node 24 for now. A version bump is due at some point;
not done here, since it wasn't what was being verified.

Seventh session (previous day): surveyed
external standards for AI-assisted work and adopted two (decision #15).
`AGENTS.md` replaces `CLAUDE.md` as the required agent-instructions file
(`CLAUDE.md` is now a one-line `@AGENTS.md` import, Anthropic's own
pattern); AI-authored commits carry `Assisted-by:`, the Linux kernel's
convention, instead of `Co-Authored-By:`. Both templates built
(`templates/AGENTS.md`, `templates/CLAUDE.md`) and applied to conformIT's
own root immediately, closing the `CLAUDE.md` gap this file has tracked
since the fourth session, just not in the shape originally planned.

Sixth session, same day as the fifth: added
sensitive-content scanning (secrets via gitleaks, personal emails, private
URLs) with a CRIT severity tier that's the one exception to "audit never
fails the job" (decision #13), and a copyable README scaffold plus a
warranty-disclaimer requirement (decision #14). `docs/credits.md` now
exists for real, since gitleaks is conformIT's first adopted dependency,
narrowing decision #10 exactly the way it predicted.

Fifth session (earlier the same day): built the first real tool,
`scripts/conform.sh audit`, plus a scheduled GitHub Actions workflow that
runs it against every repo in `registry/targets.yaml` and posts a
pass/fail table to the job summary. This closed flashDK finding #1 below
("there is still no tool to run") and partially resolved the open
question about whether conformIT installs into projects: for auditing,
the answer is no, it's a reference that clones and checks a target from
outside, per decision #12. Also closed finding #2 (`security.md`/
`SECURITY.md`) and decision #10's own loose end (the required-file table
was never actually marked conditional), both from the fourth session.

**Immediately useful finding from testing the new tool against real
repos:** `almadon/novak-integracije`, `almadon/novak-konzol`, and
`almadon/consigliere` have none of the required doc set at all (no
`LICENSE`, `CLAUDE.md`, `docs/STATE.md`, `docs/decisions.md`, or
`CHANGELOG.md`), and two of the three fail the LLM-disclosure heuristic.
`flashctrl/flashDK`, the one project that got a manual pass already,
comes back nearly clean. The tool tracks reality; see the full run
recorded in decision #12's "what it cost" section for the caveats before
treating any single FAIL as certain.

**Scope confirmed by the maintainer this session:** conformIT is meant to
cover infrastructure, documentation, safety, security, privacy, design
style, and writing style for software projects generally, not just the
categories already drafted. See "gaps against that scope" below.

## What is true right now

- **Eight standards documents exist and are complete as prose:**
  rules-of-engagement, design-principles, security-posture,
  licensing-and-provenance, documentation-standard, writing-style,
  commit-and-history, plus this file and decisions.md.
- **They are derived from a survey of nine repos** under
  `~/Workspaces/Apps`: Alfred, Kisbo, anjunatree, kuzka, novak, rmrg (5
  sub-repos), snapjudgement, tooling-as. The survey read committed docs and
  configs only. Session transcripts were deliberately not mined, a call made
  at kickoff.
- **`docs/decisions.md` records nine decisions** as of 2026-08-24, including
  the one genuine conflict found between existing repos (commit format) and
  entries added across later sessions (status/LLM disclosure, writing
  style, and the one-standard-for-humans-and-models reframe). This count
  was stale here (said "seven") until the first external audit, of `novak`,
  flagged it: exactly the drift this file exists to catch, in the one
  document whose job is being current.
- **conformIT's own docs violated its own writing-style rule** on the first
  pass: 108 em dashes across the set, found by grep right after the rule was
  written, then fixed. Recorded as decision #7 rather than quietly cleaned
  up.
- **flashDK is the first project conformIT has been checked against.**
  flashDK is an external, unrelated Apache-2.0 SDK (a clean-room client
  library for IP-KVM devices), audited by reading this repository's `docs/`
  directly rather than through `scripts/conform.sh`, which still doesn't
  exist. The audit produced two PRs against flashDK (adding the required
  documentation set, and separately fixing every em dash the standard's own
  grep command would have caught), both pending review at the time of this
  note, not yet merged. See "findings from flashDK's application" below for
  what the standard itself should take from it.

## What is not built yet

- **The semgrep SAST check works, verified both locally and in real CI.**
  Locally: installed pinned (`pip install semgrep==1.175.0`) in an
  isolated venv, tested against a synthetic fixture with a real command-
  injection pattern (caught, correct file:line, no code content leaked).
  In CI: triggered `audit.yml` by hand the same day it was built; the
  install step succeeded on a real runner and the check correctly
  reported `PASS` on conformIT's own codebase, confirmed by reading the
  published report, not just the green checkmark.
- **The CodeQL template (`templates/.github/workflows/codeql.yml`) has
  never been run.** Checked for YAML validity and correct, verified
  action pins (`actions/checkout` v7.0.1, `codeql-action` v4's actual
  commit); not tested against a real repository.
- **`flashctrl/flashDK` is the one known external caller, and it is
  currently broken twice over.** PR #11 merged on 2026-08-28 and ran
  successfully on schedule four times (Aug 31 to Sep 21), each publishing
  to `flashctrl/flashDK-reporting`. Since then: (1) the publish step has
  failed with `Authentication failed` since 2026-09-28, a token problem
  that predates the move; (2) the move left `uses: almadon/conformIT/...`
  unresolvable. A third scheduled run, 2026-10-05, failed for a GitHub-side
  reason (the hosted runner was never acquired) and tells us nothing.
  [flashDK#16](https://github.com/flashctrl/flashDK/pull/16) fixes (2)
  and the stale `@v1` pin; (1) needs a new `CONFORM_REPORTING_TOKEN`.
  This list of deployed callers exists only here and in whatever someone
  remembers; nothing in this repo inventories them, which is how
  decision #21's search missed this one.
- **`scripts/conform.sh audit` exists and works.** `init` still doesn't;
  running it prints a message pointing here instead of silently doing
  nothing. Audit supports a local path, an `owner/repo` shorthand, and
  `--all` against `registry/targets.yaml`; the checks live in
  `scripts/lib/audit-checks.sh` so all three modes share one
  implementation.
- **`.github/workflows/audit.yml` runs it weekly** (Mondays, 13:00 UTC)
  and on manual dispatch, against the six repos currently declared in
  `registry/targets.yaml` (conformIT itself included, deliberately).
  Confirmed working via a manual `gh workflow run` trigger, full green
  run; not yet observed on the actual Monday cron, which is a real
  difference (dispatch and schedule are different trigger paths in
  GitHub Actions) but not one there's reason to expect behaves any
  differently. See decision #12.
- **`almadon/conformIT-reporting` (private) existed and was live** until the move to `SerenIT-org` (decision #21 has the replacement): the
  maintainer added `CONFORMIT_REPORTING_TOKEN` the same day it was
  requested, and the first real publish run succeeded, six report files
  plus a regenerated README index, using the real `gitleaks` engine in
  CI. See decision #16.
- **`templates/` is partially populated.** `.githooks/commit-msg`,
  `.githooks/pre-commit` (the em-dash check), `.gitmessage`,
  `docs/README.md` (decision #14), and now `AGENTS.md` plus a `CLAUDE.md`
  stub (decision #15) exist. Still missing: skeletons for the other
  required `docs/` files, and a `.claude/settings.json` baseline.
- **The pre-commit hook exists but isn't installed anywhere, including
  here.** conformIT's own repo doesn't run it yet; per decision #10,
  `AGENTS.md` (then still `CLAUDE.md`) and `CHANGELOG.md` were
  prioritized as the open gaps first. `AGENTS.md` is done now;
  `CHANGELOG.md` is the one that's still open.
  Its scope is `docs/` and `README.md` only, matching writing-style.md's
  stated scope, which is why two pre-ban em dashes in `templates/` (a
  comment and a `.gitmessage` line, both predating decision #7) survived
  every grep run so far and were only caught by widening the check by
  hand this session. Not evidence the scope is wrong, since template
  comments aren't documentation, but worth knowing the hook wouldn't have
  caught these on its own.
- **No `CHANGELOG.md`** for conformIT itself, which its own documentation
  standard requires. Noted rather than silently excused.

## Findings from the survey worth acting on

Recorded here because they are project-level problems the standards imply
but don't themselves fix:

1. **Eight of nine repos have no `LICENSE`.** They default to all rights
   reserved, which is almost certainly not the intent for at least some of
   them. This is the single highest-value fix available and it's cheap.
2. **No repo has an agent-instructions file** (`CLAUDE.md` at the time
   this finding was written; `AGENTS.md` is the standard as of decision
   #15). Every session re-derives conventions that are already written
   down in prose the model isn't being pointed at.
3. **No repo states a project status or discloses LLM use.** Now required
   by [documentation-standard.md](documentation-standard.md); nothing
   surveyed does it yet, conformIT included until this session's README
   update.
4. **`.claude/settings.local.json` files are ad-hoc accretions.**
   `rmrg/burne` has 30+ entries, many one-off `cp` commands frozen from a
   single session. `rmrg/xenia` has a single 400-character compound
   command. None of this grants anything useful going forward; it's noise.
   A shared baseline of genuinely reusable read-only permissions would
   replace most of it.
5. **`novak/docs/credits.md` has nine unresolved `VERIFY` licence markers.**
   That's the process working as designed, but they're a release gate, and
   novak is the most likely of these projects to be published.
6. **Unpinned runtime dependencies.** Several MCP servers in novak run
   `npx -y` at container start, fetching latest on every boot. novak
   records this as a known weakness; the standard now names it as a rule.

## Findings from flashDK's application, worth acting on

The survey read nine repos that already existed. Applying the standard to a
tenth, from outside, surfaced a different kind of gap: not "this repo
doesn't do X" but "the standard doesn't say what to do when X." Recorded
here rather than folded into decisions.md, since these are observations
from one external application, not decisions the maintainer has made.

1. ~~There is still no tool to run.~~ **Fixed 2026-08-26**:
   `scripts/conform.sh audit` and the scheduled workflow exist now. It's a
   report-only script checking the required file set, the README
   heuristics, the em-dash scan, and recent commit-message conformance,
   which is a meaningful fraction of what a manual read caught, though not
   all of it: rules 3-6 below are all judgment calls a script can't make.
2. ~~`docs/security.md` and a repository's top-level `SECURITY.md` are easy
   to conflate.`~~ **Fixed 2026-08-26**: `documentation-standard.md` now
   has the disambiguating sentence directly under the required-file table.
3. **Security-posture rule 8 ("pin versions") and mainstream library
   convention in at least one ecosystem pull in opposite directions, and
   the rule doesn't acknowledge the tension.** The usual advice for a
   published Rust library is to omit its lockfile, so a downstream
   consumer's own dependency resolution controls the final build; rule 8
   argues for pinning generally, citing reproducibility and offline-outage
   risk. Both are right, for different kinds of artifact: something with
   runnable binaries wants a committed lockfile, a pure library generally
   doesn't, because its own lockfile has no effect on a consumer's build.
   flashDK's answer was that its workspace ships example binaries
   alongside the library, so it committed the lockfile for that reason
   specifically. Rule 8 doesn't currently have room for that distinction,
   and it likely isn't Rust-specific; other ecosystems draw a similar line
   between an application and a published package.
4. **Rule 8 also names "an unpinned action" as a flat failure mode, with no
   room for an action that's deliberately designed to float.**
   `dtolnay/rust-toolchain@stable` exists specifically to track whatever
   Rust currently calls "stable"; pinning it to a commit would defeat its
   purpose rather than harden it. flashDK's fix was to document the
   exception in its workflow file rather than force a pin, but a
   maintainer applying rule 8 literally for the first time could
   reasonably read it as having no exceptions. One sentence acknowledging
   that a small number of dependencies are intentionally designed to
   float, and that documenting the exception is the correct response
   rather than defeating the dependency's purpose, would have made this an
   easier call.
5. **`design-principles.md` doesn't distinguish which principles are
   infrastructure-shaped versus universal, and that matters for a project
   this document wasn't written for.** Applying it to flashDK, a client
   SDK with no server component, meant deciding that several principles (a
   services layer distinct from its clients, declare/apply/drift,
   single-homed until a second node exists) were simply not applicable,
   rather than violated. There's no documented way to record "not
   applicable, and here's why" the way `decisions.md` records a genuine
   departure, so an outside reader auditing a repository against
   `design-principles.md` can't tell the difference between a principle
   that was considered and rejected and one that never applied in the
   first place. A convention for recording inapplicability explicitly,
   perhaps as its own short section distinct from a rejected alternative,
   seems like it would generalize beyond this one case.
6. **The documentation standard's required-file table doesn't address a
   workspace or monorepo with more than one package.** flashDK is a single
   Cargo workspace with two crates, and one repository-root
   `docs/credits.md` and `docs/decisions.md` covering both worked fine
   here. That's an unstated assumption, though: a project with genuinely
   divergent per-package dependency sets, or packages published and
   versioned independently, might reasonably want per-package credits
   tables instead. Worth a line either way, even if the answer is
   "repo-root is fine unless there's a specific reason otherwise."

## Open questions

- Does conformIT install into projects for the parts other than
  auditing (a plugin, a submodule, a copied scaffold), or stay a pure
  reference? Resolved for auditing specifically (decision #12: reference,
  nothing installed, a target is cloned and thrown away). Still open for
  `init` and for `templates/`, whose whole point is to be copied into a
  target repo; those don't have the "clone and discard" option auditing
  does, so this question isn't actually closed, just narrowed.
- ~~Is `CLAUDE.md` per-repo, or one shared file plus a thin per-repo
  overlay?~~ **Resolved by decision #15**: `AGENTS.md` per repo, with
  the Rules of Engagement distilled into it rather than repeated in
  full; `templates/AGENTS.md`'s placeholder sections are exactly the
  per-repo scopes/commands/stack overlay this question was asking
  about.
- Should the em-dash grep run as an actual hook, or stay a documented manual
  check? Leaning toward a hook, since the whole point of this project is
  that unenforced standards drift, and this is the standard that just
  proved it by drifting within one session.

## Gaps against the confirmed scope

Two categories the maintainer named explicitly aren't covered as their own
documents yet:

- **Privacy**, as distinct from security. `security-posture.md` touches
  it in passing (rule 7, on auditable stores; rule 1, on not pasting
  secrets into a chat that gets logged), but there's no treatment of user
  data handling, retention, deletion, or third-party data sharing as its
  own subject. Worth a dedicated `privacy.md`, or a clearly separated
  section inside `security-posture.md` if the two turn out not to need
  separate documents.
- **Design style** meaning visual and interaction design, not the
  structural `design-principles.md` that exists today (services layer,
  declare/apply/drift, and so on). Nothing in the survey covered UI/UX
  conventions in a generalizable way; `anjunatree`'s palette-validator
  practice is the closest example and it's cited in
  `design-principles.md` rule 10, but that's one repo's accessibility gate,
  not a style standard.

Both need the same treatment as everything else here: survey first, write
second, cite sources, state cost. Not started.
