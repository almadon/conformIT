"""Tests for the notification sender (decision #47). Standard library only.

A stand-in for the `apprise` program records what it was asked to do, so nothing
is sent anywhere and Apprise is not needed to run these.
"""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTIFY = os.path.join(ROOT, "scripts", "lib", "py", "notify.py")
TEMPLATES = os.path.join(ROOT, "notify", "templates.json")

FAKE = """#!{py}
import json, os, sys, stat
argv = sys.argv[1:]
cfg = argv[argv.index("--config") + 1]
with open(cfg) as fh:
    text = fh.read()
json.dump({{"argv": argv, "config": text, "mode": stat.S_IMODE(os.stat(cfg).st_mode), "cfg_path": cfg}}, open(os.environ["FAKE_CAPTURE"], "w"))
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
"""


def run(*args, env=None, config=None, fake_exit=0):
    tmp = tempfile.mkdtemp(prefix="notify-test-")
    fake = os.path.join(tmp, "apprise")
    with open(fake, "w") as fh:
        fh.write(FAKE.format(py=sys.executable))
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IXUSR)
    capture = os.path.join(tmp, "capture.json")
    e = {"PATH": os.environ.get("PATH", ""), "APPRISE_BIN": fake, "FAKE_CAPTURE": capture, "FAKE_EXIT": str(fake_exit)}
    if config is not None:
        e["APPRISE_CONFIG"] = config
    e.update(env or {})
    r = subprocess.run([sys.executable, "-B", NOTIFY, *args], capture_output=True, text=True, env=e)
    got = json.load(open(capture)) if os.path.exists(capture) else None
    return r, got


class Templates(unittest.TestCase):
    def test_every_event_is_complete_and_uses_only_listed_fields(self):
        r = subprocess.run([sys.executable, "-B", "-c",
                            "import importlib.util as u;s=u.spec_from_file_location('n',%r);m=u.module_from_spec(s);s.loader.exec_module(m);d=m.load_templates();print(len(d['events']))" % NOTIFY],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(int(r.stdout), 6)

    def test_tags_are_the_documented_ones(self):
        tags = {e["tag"] for e in json.load(open(TEMPLATES))["events"].values()}
        self.assertTrue(tags <= {"critical", "failure", "error", "heartbeat", "urgent"}, tags)


class Render(unittest.TestCase):
    def test_values_are_filled_in(self):
        r, _ = run("render", "audit-critical", env={"NOTIFY_REPO": "o/r", "NOTIFY_CRIT": "2", "NOTIFY_FAIL": "1", "NOTIFY_RUN_URL": "https://example.com/run/1"})
        msg = json.loads(r.stdout)
        self.assertEqual(msg["tag"], "critical")
        self.assertIn("o/r", msg["title"])
        self.assertIn("2 critical", msg["title"])
        self.assertIn("https://example.com/run/1", msg["body"])

    def test_untrusted_values_are_cleaned(self):
        nasty = "evil\nname\r\x07\x1b[31m  {repo} " + "x" * 500
        r, _ = run("render", "build-failed", env={"NOTIFY_REPO": "o/r", "NOTIFY_SUBJECT": nasty})
        msg = json.loads(r.stdout)
        self.assertNotIn("\n", msg["title"])
        self.assertNotIn("\x1b", msg["title"] + msg["body"])
        self.assertNotIn("\x07", msg["title"] + msg["body"])
        self.assertLessEqual(len(msg["body"]), 1000)
        # a value that looks like a placeholder is text, not a second round of substitution
        self.assertIn("{repo}", msg["title"])

    def test_missing_values_show_a_question_mark(self):
        r, _ = run("render", "audit-failure")
        self.assertIn("?", json.loads(r.stdout)["title"])

    def test_unknown_event_is_refused(self):
        r, _ = run("render", "no-such-event")
        self.assertEqual(r.returncode, 2)


class Send(unittest.TestCase):
    CFG = "# comment\n\npover://USER_KEY@APP_TOKEN\ncritical,failure=discord://WEBHOOK_ID/WEBHOOK_TOKEN\n"

    def test_no_targets_is_not_an_error(self):
        r, got = run("send", "audit-ok", config="")
        self.assertEqual(r.returncode, 0)
        self.assertIsNone(got)
        self.assertIn("nothing sent", r.stdout)

    def test_sends_with_the_event_tag_and_all(self):
        r, got = run("send", "audit-critical", config=self.CFG, env={"NOTIFY_REPO": "o/r", "NOTIFY_CRIT": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        a = got["argv"]
        self.assertEqual([a[i + 1] for i, x in enumerate(a) if x == "-g"], ["critical", "all"])
        self.assertIn("[CRITICAL] o/r", a[a.index("-t") + 1])
        self.assertIn("critical finding", a[a.index("-b") + 1])

    def test_config_is_private_and_stripped_of_comments(self):
        _, got = run("send", "audit-failure", config=self.CFG)
        self.assertEqual(got["mode"], 0o600)
        self.assertNotIn("# comment", got["config"])
        self.assertIn("critical,failure=discord://WEBHOOK_ID/WEBHOOK_TOKEN", got["config"])
        self.assertFalse(os.path.exists(got["cfg_path"]), "the config file should be deleted after sending")

    def test_a_failing_target_fails_loudly_without_leaking_the_uri(self):
        r, _ = run("send", "audit-failure", config=self.CFG, fake_exit=4)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("APP_TOKEN", r.stdout + r.stderr)
        self.assertNotIn("WEBHOOK_TOKEN", r.stdout + r.stderr)

    def test_success_output_names_no_target(self):
        r, _ = run("send", "audit-failure", config=self.CFG)
        self.assertNotIn("USER_KEY", r.stdout)
        self.assertIn("2 configured target", r.stdout)


if __name__ == "__main__":
    unittest.main()
