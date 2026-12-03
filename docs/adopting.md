# Set up auditing for your repositories

conformIT is evergreen: you point at a release, and newer releases come to you
as pull requests. It comes with no warranty and is not a legal or security
authority.

## One repository, two minutes

1. Copy [`templates/.github/workflows/conform-audit.yml`](../templates/.github/workflows/conform-audit.yml)
   to `.github/workflows/conform-audit.yml`.
2. Commit it, then run it once from the Actions tab.

It audits the repository it lives in, private or public, with the run's own
read-only token. The run summary shows counts. Nothing is stored elsewhere and
no secret is needed.

## Stay current

Copy [`templates/.github/dependabot.yml`](../templates/.github/dependabot.yml)
(or add its entry to yours). When conformIT cuts a release, Dependabot proposes
the new pin after seven days; read the release notes and merge.

That is deliberate. conformIT does not offer a moving tag that changes what runs
in your repository without you seeing it: the workflow can hold your reporting
token, and the update policy's own advice is to pin. (VERIFY: that Dependabot
reads date tags such as `2026.12.1` as versions. A repository pinned to `v4`
should move to the date tag by hand once.)

## Optional, in the order you might want them

| You want | Do this |
|---|---|
| The full findings kept (file and line) | Make a private reporting repository from [the template](https://github.com/almadon/conformIT-reporting-template), create a fine-grained token for only that repository, and set `reporting_repo` and `reporting_token` |
| Publishing kept away from the scanners | Run `scripts/setup-report-encryption.sh your-org/your-repo` once, then set `report_certificate` and `report_decryption_key` |
| To be told about problems | Set an `APPRISE_CONFIG` secret; see [notifications.md](notifications.md) |
| To be told when a build fails | Copy [`notify-on-failure.yml`](../templates/.github/workflows/notify-on-failure.yml) |

## Many repositories

- **Public repositories:** one workflow can audit a list. Put them under
  `targets` and keep one reporting repository for all of them.
- **Private repositories:** each runs its own copy of the workflow, because the
  run's token can only read its own repository. They can share one reporting
  repository. In an organization, set the secrets and variables once at
  organization level and limit them to the repositories that need them.

## If nothing is published

The run warns "Reports not published" when the token that arrived is empty,
usually because the secret name in the workflow does not match a secret the
repository can read.

## What is conformIT's own, not yours

[`registry/targets.yaml`](../registry/targets.yaml) is the list conformIT's own
scheduled audit uses. An adopter never needs it and never receives it.
