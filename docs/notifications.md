# Notifications

When something needs a person, conformIT can tell them. It sends a short message
through [Apprise](https://github.com/caronc/apprise), which speaks to dozens of
services (Pushover, Telegram, Discord, Slack, ntfy, email and more) from one
configuration. The audit uses it today, and the same sender works for a failed
build.

conformIT is provided with no warranty. A notification can be delayed, dropped
or never sent, so it supplements looking at the results and does not replace it.

## What gets sent

| Event | Tag | When |
|---|---|---|
| `audit-critical` | `critical` | the audit found a possible secret or a malicious package |
| `audit-failure` | `failure` | the audit has failing checks |
| `audit-error` | `error` | the audit stopped before it finished, so its result is unknown |
| `audit-ok` | `heartbeat` | the audit ran (only if you switch heartbeats on) |
| `build-failed` | `failure` | a workflow you chose to watch failed |
| `vuln-urgent` | `urgent` | a critical vulnerability needs a fix now (the message exists; nothing sends it yet) |

The wording of each message is in [`notify/templates.json`](../notify/templates.json),
so every project sends the same thing for the same event. Messages carry **counts
and a link, never finding details**, because a notification can end up in a
public channel. Values that come from outside (a branch name, a workflow name)
are treated as untrusted: control characters are removed, spaces collapsed and
length capped, and they are never run as commands.

## Setting up targets

A target is one Apprise **URI**, which holds the service, the destination and the
credential together, on one line. Put one per line, optionally with tags in front
to say which events it receives:

```text
# everything, to a phone
pover://USER_KEY@APP_TOKEN

# only critical events, to the team chat
critical=discord://WEBHOOK_ID/WEBHOOK_TOKEN

# failures and errors, by email
failure,error=mailtos://USER:PASSWORD@mail.example.com?to=you@example.com
```

- A line with **no tags** receives every event.
- Tags are the ones in the table above: `critical`, `failure`, `error`,
  `heartbeat`, `urgent`. Several tags separated by commas mean "any of these".
- Lines starting with `#` are comments.
- Each service writes its URI differently. The values above are placeholders and
  the shapes are examples: look up your service on
  [Apprise's service list](https://github.com/caronc/apprise#supported-notifications)
  for its exact form (VERIFY before relying on one).

### Where to keep the configuration

| Where | Use it for |
|---|---|
| A repository or organization **secret** named `APPRISE_CONFIG` | **Anything with a credential in it.** This is the normal choice |
| A repository or organization **variable** named `APPRISE_CONFIG` | Only targets with no credential, such as a public ntfy topic. Variables are not hidden |

```bash
gh secret set APPRISE_CONFIG --repo OWNER/REPO < apprise.txt
gh secret set APPRISE_CONFIG --org ORG --visibility selected --repos repo1,repo2 < apprise.txt
```

With neither set, nothing is sent and nothing fails. The configuration is written
to a temporary file readable only by the job, used once, and deleted. It is never
printed, and neither is any URI.

## Turning it on

**The audit.** conformIT's own audit passes `APPRISE_CONFIG` to the reusable audit
workflow. A project calling [`reusable-audit.yml`](../.github/workflows/reusable-audit.yml)
passes the secret in the same way, and can add `notify_heartbeat: true`.

**A failed build.** Copy
[`templates/.github/workflows/notify-on-failure.yml`](../templates/.github/workflows/notify-on-failure.yml),
list the workflows to watch, and pin the conformIT reference.

## Heartbeats

An audit that stops running looks exactly like an audit with nothing to report.
Turn on `notify_heartbeat` for a short "audit ran" message each run, route it to a
quiet channel with the `heartbeat` tag, and treat its absence as the alarm.

## How it is kept safe

- The notification runs in a **separate job**, so the credentials never share a
  machine with the scanners.
- Apprise is pinned to a version that has passed the update cooldown. Its own
  dependencies are not hash-pinned, the same gap as the audit's other Python tool.
- A target that fails makes the job fail, visibly. A missing configuration does not.

## Not built yet

This sends messages. It does not yet act: there is no automatic revert, no fix
pull request, and no escalation by severity beyond the tags. Those are proposals
in [update-policy.md](update-policy.md) and decision #47. Real sending was tested
with a stand-in for Apprise, not against a live service.
