"""Tests for the private-denylist scanner template (decision #57)."""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "templates", "scripts", "sensitive-terms.sh")
HAVE_GIT = shutil.which("git") is not None


def run(mode, cwd, env=None, stdin=""):
    full = {k: v for k, v in os.environ.items() if not k.startswith("CONFORM_DENYLIST")}
    full.update(env or {})
    return subprocess.run(["bash", SCRIPT, mode], cwd=cwd, env=full, input=stdin,
                          capture_output=True, text=True)


@unittest.skipUnless(HAVE_GIT, "needs git")
class SensitiveTerms(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = os.path.join(self.tmp.name, "repo")
        os.mkdir(self.repo)
        git = ["git", "-C", self.repo]
        subprocess.run(git + ["init", "-q"], check=True)
        with open(os.path.join(self.repo, "a.md"), "w") as fh:
            fh.write("fine line\nreach it at box.lab.test today\n")
        subprocess.run(git + ["add", "a.md"], check=True)
        self.list = os.path.join(self.tmp.name, "denylist")
        with open(self.list, "w") as fh:
            fh.write("# a comment\n\nlab\\.test\n")

    def test_tree_reports_file_and_line_but_not_the_value(self):
        r = run("--tree", self.repo, {"CONFORM_DENYLIST_FILE": self.list})
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.md:2", r.stderr)
        self.assertNotIn("lab.test", r.stderr)

    def test_staged_checks_what_is_staged(self):
        r = run("--staged", self.repo, {"CONFORM_DENYLIST_FILE": self.list})
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.md:2", r.stderr)

    def test_text_mode_is_case_insensitive(self):
        r = run("--text", self.repo, {"CONFORM_DENYLIST": "lab\\.test"}, stdin="x\nBOX.LAB.TEST\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("text:2", r.stderr)

    def test_clean_text_passes(self):
        r = run("--text", self.repo, {"CONFORM_DENYLIST": "lab\\.test"}, stdin="host.example.org\n")
        self.assertEqual(r.returncode, 0)

    def test_no_denylist_warns_and_passes(self):
        r = run("--tree", self.repo)
        self.assertEqual(r.returncode, 0)
        self.assertIn("no denylist configured", r.stderr)

    def test_invalid_pattern_is_a_setup_error(self):
        r = run("--tree", self.repo, {"CONFORM_DENYLIST": "a("})
        self.assertEqual(r.returncode, 2)

    def test_denylist_inside_the_repo_is_refused(self):
        inside = os.path.join(self.repo, "denylist")
        shutil.copy(self.list, inside)
        r = run("--tree", self.repo, {"CONFORM_DENYLIST_FILE": inside})
        self.assertEqual(r.returncode, 2)
        self.assertIn("inside this repository", r.stderr)


if __name__ == "__main__":
    unittest.main()
