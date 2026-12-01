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
| **Changed** | existing behaviour that now differs. Mark a break as **Changed (breaking)** and say what a user must do |
| **Fixed** | a bug |
| **Security** | a vulnerability fix, or a hardening. See below |
| **Deprecated** | still works, will go |
| **Removed** | gone |
| **Reverted** | a change taken back, and why. Reverts stay in the record |
| **Docs** | documentation and standards only |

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

**Same-number variants.** Writing a second release as `2026.11.4b`, `4c` works
in a git tag but **not in a package registry**:

- In Python's rules (PEP 440), `4b` is a beta and `4c` a release candidate. Both
  sort **before** `2026.11.4`, installers skip them by default, and `4d` is not
  a valid version.
- npm requires valid semver, which does not allow `4b` as a patch number.

So for anything published to a registry, the second release of the day is simply
the next number. Keep letters for tags nobody installs by version. Where a
pre-release is meant, use the ecosystem's own form (`2026.11.4b1`,
`2026.11.4-rc.1`).

This is a preference. Semantic versioning is fine for a library whose users rely
on it to judge risk, and a project already on a scheme need not change. State
which scheme you use in the README or the changelog header. The audit does not
check the scheme. conformIT's own tags are `v1` to `v4`, which callers pin; they
stay until a release is cut that is worth moving them for.
