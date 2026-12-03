#!/usr/bin/env python3
"""conformIT: send a notification through Apprise (decision #47).

    notify.py render <event>   print the title, body and tag as JSON
    notify.py send <event>     send it to the targets in $APPRISE_CONFIG

The values for the placeholders come from environment variables named
NOTIFY_<FIELD> (NOTIFY_REPO, NOTIFY_RUN_URL, ...), never from the command line,
and they are treated as untrusted text: control characters are removed, spaces
collapsed and the length capped. The templates live in notify/templates.json,
and only the fields that file lists can appear. Messages carry counts and a
link, not finding details, because a notification may land in a public channel.

$APPRISE_CONFIG holds one Apprise URI per line, optionally preceded by tags
(`critical,failure=pover://USER_KEY@APP_TOKEN`). A line with no tags is sent
every event. Lines starting with `#` are ignored. No config means no targets,
and that is not an error. $APPRISE_BIN overrides the `apprise` program.

Standard library only. Prints no URI and no credential, in any outcome.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "..", "..", "..", "notify", "templates.json")
MAX_VALUE = 200
MAX_BODY = 1000
PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def load_templates():
    with open(TEMPLATES, encoding="utf-8") as fh:
        data = json.load(fh)
    fields = set(data["fields"])
    for name, ev in data["events"].items():
        for key in ("tag", "title", "body"):
            if not ev.get(key):
                raise ValueError(f"event {name!r} has no {key}")
        for text in (ev["title"], ev["body"]):
            unknown = set(PLACEHOLDER.findall(text)) - fields
            if unknown:
                raise ValueError(f"event {name!r} uses unlisted field(s): {sorted(unknown)}")
    return data


def clean(value):
    value = re.sub(r"[\x00-\x1f\x7f]", " ", value or "")
    value = re.sub(r"\s+", " ", value).strip()
    return value[:MAX_VALUE]


def render(event):
    data = load_templates()
    if event not in data["events"]:
        raise KeyError(f"unknown event {event!r}; known: {', '.join(sorted(data['events']))}")
    ev = data["events"][event]
    values = {f: clean(os.environ.get("NOTIFY_" + f.upper(), "")) or "?" for f in data["fields"]}
    fill = lambda text: PLACEHOLDER.sub(lambda m: values[m.group(1)], text)
    return {"tag": ev["tag"], "title": fill(ev["title"])[:200], "body": fill(ev["body"])[:MAX_BODY]}


def config_lines(text):
    return [l.strip() for l in (text or "").splitlines() if l.strip() and not l.strip().startswith("#")]


def send(event):
    msg = render(event)
    lines = config_lines(os.environ.get("APPRISE_CONFIG", ""))
    if not lines:
        print("no notification targets configured (APPRISE_CONFIG is empty); nothing sent")
        return 0
    fd, path = tempfile.mkstemp(prefix="apprise-", suffix=".cfg")
    try:
        os.chmod(path, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        cmd = [os.environ.get("APPRISE_BIN", "apprise"), "--config", path, "-g", msg["tag"], "-g", "all",
               "-t", msg["title"], "-b", msg["body"]]
        try:
            # A list, no shell. The program is set only by the workflow (or a test).
            # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-tainted-env-args.dangerous-subprocess-use-tainted-env-args
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"notification failed: could not run apprise ({type(e).__name__})", file=sys.stderr)
            return 1
        if r.returncode != 0:
            print(f"notification failed: apprise exited {r.returncode}; check the targets in APPRISE_CONFIG", file=sys.stderr)
            return 1
        print(f"sent {event} ({msg['tag']}) to {len(lines)} configured target(s)")
        return 0
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def main(argv):
    if len(argv) != 3 or argv[1] not in ("render", "send"):
        print(__doc__)
        return 2
    try:
        if argv[1] == "render":
            print(json.dumps(render(argv[2]), indent=2))
            return 0
        return send(argv[2])
    except (KeyError, ValueError, OSError) as e:
        print(f"notify.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
