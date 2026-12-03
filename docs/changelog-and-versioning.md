# Changelog and versioning

Two things a reader of a release wants to know: **what changed and why**, and
**which version they are on**. The first is core to conformIT, which exists for
transparency of changes. The second is a soft preference.

## The changelog

`CHANGELOG.md` is a required file ([documentation-standard.md](documentation-standard.md)).
Release notes on a host (GitHub Releases) follow the same shape. Each entry has
three things:

1. **The type of change.**
2. **A reference**: the pull request, or the commit, linked.
3. **The reasoning**: what changed and why, in a sentence or two a stranger can
   follow. "Fix bug" is not an entry.

| Type | For |
|---|---|
| **Added** | something new |
| **Changed** | existing behaviour that now differs. Mark a break as **Changed (breaking)**; see [Breaking changes](#breaking-changes) |
| **Fixed** | a bug |
| **Security** | a vulnerability fix, or a hardening. See below |
| **Deprecated** | still works, will go |
| **Removed** | gone |
| **Reverted** | a change taken back, and why. Reverts stay in the record |
| **Docs** | documentation and standards only |

The type can be a label at the start of each entry (`**Fixed**:`) or a
subheading above the list (`### Fixed`), which gives every entry under it that
type.

An entry, with a link:

```markdown
- **Fixed**: The audit read `semver-major-days` as required on every
  Dependabot entry, but Dependabot does not support it for GitHub Actions or
  Docker, so following the audit could make Dependabot reject the file.
  ([#12](https://github.com/almadon/conformIT/pull/12), `d37a3b1`)
```

A **Security** entry also says which versions are affected, which version fixes
it, the advisory identifier if there is one, and whether it was known to be
exploited. A project with no advisory says so.

Group entries under the release they shipped in, newest first, with an
`Unreleased` section at the top. A change that is a dependency update names the
package and both versions, and says whether it was a security fix. Write the
entry when the change merges, not when the release is cut.

The audit warns when entries have no type, no reference, or are too short to
give a reason. It reads the shape, not the quality, so a reviewer still reads
the words. Template: [`templates/CHANGELOG.md`](../templates/CHANGELOG.md).

**Citing a change before its pull request exists:** open the pull request,
then add its number. Do not cite a branch commit that a squash or rebase merge
will replace.

## Breaking changes

A change is breaking when someone who upgrades without reading has something
stop working, or behave differently in a way they would not expect: a removed or
renamed option, a changed default, a new check that fails a run, a data
migration that cannot be undone.

**Put it first.** A release with a breaking change opens its notes with a
`### Breaking changes` section, above the summary and everything else. Each item
says what changes, who is affected, and what to do.

**Say it before, and keep saying it after.** Readers often skip releases.

| When | What the section carries |
|---|---|
| **2 to 3 releases before** | "Coming": what will break, in which release or when, and how to prepare |
| **The release itself** | "In this release": what broke and what to do |
| **About 5 releases after** | "Since `<version>`": the same notice, shortened, with a link to the full one |

```markdown
### Breaking changes

**Coming in 2026.12.9**

- **Changed (breaking)**: The `legacy_mode` option will be removed. Set
  `mode: standard` before upgrading. ([#41](https://github.com/OWNER/REPO/pull/41))

**Since 2026.12.1**

- **Changed (breaking)**: With no `targets`, the audit now checks the calling
  repository. List targets to keep the old behaviour.
  ([#29](https://github.com/OWNER/REPO/pull/29))
```

The numbers are a guide, not a stopwatch. Where releases are rare, give a
stated period of time as well. A security fix that has to break something does
not wait for advance notice: ship it, and carry the notice afterwards.

The audit warns when a release has an entry marked breaking but its notes do not
open with this section. It cannot tell whether a change that is not marked is
breaking, or whether notice was given early enough.

## Write for a person

Verbose and readable, both. Say what changed and why in whole sentences, as you
would to a colleague who was away. After any breaking changes, release notes open with a short plain summary
and a section headed **What you need to do**, saying so even when the answer is
"nothing", before the full list.

## Backfilling an old project

A project that adopts this late rebuilds its history from the record, and says
so.

- Work from merged pull requests, then commits. Every entry still has a type
  and a pull request or commit reference.
- **Do not invent reasons.** Where the record does not say why, write what
  changed and "the reason was not recorded".
- **Do not invent releases or dates.** Group by releases that really happened:
  tags, published packages, store versions. Work that never shipped under a
  version goes in one dated section.
- Mark a rebuilt section, for example `## 0.3.0 (reconstructed from git
  history)`, so nobody reads it as written at the time.
- It is fine to start at a chosen point and say what the file begins with,
  rather than reach back to the first commit.
- Backfilling fixes the file. It does not rewrite history: no rewording old
  commits, no new tags for versions that were never released.

Three cases come up often:

- **A version in a manifest or file that was never released.** Do not invent a
  release for it. Put its changes under the first release that included them,
  and say so.
- **A fork.** History and tags inherited from upstream are upstream's. Do not
  republish them as your own releases.
- **Release notes already published.** Leave them unless they are wrong. Mark
  any correction as a correction.

## Cutting a release

Releases are optional where a project has no one who installs by version.
Where there is:

1. Release from `main`, with its checks passing.
2. Move the `Unreleased` entries under the new version and date, and use that
   text as the release notes.
3. Make the tag match the version the package or manifest declares. Some hosts
   require it (VERIFY for Home Assistant's HACS).
4. **Never move or reuse a published tag.** Others pin it. A mistake gets the
   next number.
5. A security fix says so in the notes, with the affected and fixed versions.

A project already publishing semantic versions keeps them unless there is a
reason to change: switching to date versions can look like a jump to a registry
or an updater.

## Versioning: a soft preference

The preferred scheme is a **date version**, `YEAR.MONTH.NUMBER`, written with no
leading zeros: `2026.11.4`, `2026.11.12`. A release says when it was made, which
is what people want from a tool that is kept current.

The third number is the project's choice, and the project says which:

- a **counter** that rises within the month (the first release of November is
  `2026.11.1`). Two releases on the same day never collide.
- the **day of the month**, if one release a day is enough.

A counter is the safer default. Home Assistant's versions are in this shape
(VERIFY that it counts releases).

With a counter, a second release the same day is simply the next number. Do not add letters
(`4b`, `4c`) to tell releases apart: Python's version rules read them as beta
and release-candidate markers that sort **before** `2026.11.4`, and npm
requires valid semver. Where a pre-release is meant, use the ecosystem's own
form (`2026.11.4b1`, `2026.11.4-rc.1`).

This is advised, not required. Some projects have a versioning structure they
need, and that is fine. Semantic versioning suits a library whose users rely
on it to judge risk, and a project already on a scheme need not change.

State which scheme you use in the README or the changelog header. The audit does not
check the scheme. conformIT's own tags are `v1` to `v4`, which callers pin; they
stay until a release is cut that is worth moving them for.
