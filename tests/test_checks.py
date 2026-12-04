"""Permanent tests for the audit's own checks (decision #46).

Standard library only, so there is nothing to install:

    python3 -m unittest discover -s tests -v

Fixtures are built at run time in temporary git repositories. Fake addresses are
assembled from fragments so that conformIT's own scanners do not flag this file.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "scripts", "lib")
DEPCHECK = os.path.join(LIB, "py", "depcheck.py")
DOCSCHECK = os.path.join(LIB, "py", "docscheck.py")
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def repo(files, branch="main"):
    """A committed temporary repo. Returns its path."""
    d = tempfile.mkdtemp(prefix="conformit-test-")
    subprocess.run(["git", "init", "-q", "-b", branch, d], check=True)
    for rel, text in files.items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write(text)
    subprocess.run(GIT + ["-C", d, "add", "-A"], check=True)
    subprocess.run(GIT + ["-C", d, "commit", "-q", "-m", "chore: fixture"], check=True)
    return d


def helper(script, cmd, *args):
    r = subprocess.run([sys.executable, "-B", script, cmd, *args], capture_output=True, text=True)
    return r.stdout.strip().splitlines()


def bash(snippet):
    r = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True, cwd=ROOT)
    return r.stdout.strip()


class Licences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = load(DEPCHECK, "depcheck_t")

    def test_expression_classes(self):
        cases = [("MIT", "permissive"), ("Apache-2.0 OR MIT", "permissive"), ("MIT AND GPL-3.0-only", "strong"),
                 ("GPL-3.0-or-later", "strong"), ("LGPL-2.1+", "weak"), ("MPL-2.0", "weak"),
                 ("AGPL-3.0-only", "network"), ("SSPL-1.0", "network"), ("BSL-1.0", "permissive"),
                 ("BUSL-1.1", "restricted"), ("CC-BY-NC-4.0", "restricted"), ("NOASSERTION", "unknown"),
                 ("", "unknown"), ("(MIT OR GPL-3.0)", "permissive"), ("Totally-Made-Up", "unknown")]
        for expr, want in cases:
            with self.subTest(expr=expr):
                self.assertEqual(self.dc.lic_expr_class(expr), want)

    def test_most_restrictive_across_a_list(self):
        self.assertEqual(self.dc.lic_class(["MIT", "GPL-3.0-only"]), "strong")
        self.assertEqual(self.dc.lic_class([]), "unknown")


class Cooldown(unittest.TestCase):
    def check(self, cooldown, eco="npm"):
        # Only the ecosystem under test is in use, so Dependabot needs only that entry.
        uses = {"package.json": "{}"} if eco == "npm" else {".github/workflows/ci.yml": "on: push\n"}
        d = repo({**uses, ".github/dependabot.yml": f"version: 2\nupdates:\n  - package-ecosystem: {eco}\n    directory: /\n    cooldown: {cooldown}\n"})
        return " ".join(helper(DEPCHECK, "cooldown", d))

    def test_inline_mapping_is_read(self):
        self.assertIn("PASS", self.check("{default-days: 7, semver-major-days: 14}"))

    def test_quoted_keys_are_read(self):
        self.assertIn("PASS", self.check('{"default-days": 7, "semver-major-days": 14}'))

    def test_short_wait_is_flagged(self):
        self.assertIn("default-days 3", self.check("{default-days: 3, semver-major-days: 14}"))

    def test_actions_must_not_use_semver_keys(self):
        out = self.check("{default-days: 7, semver-major-days: 14}", eco="github-actions")
        self.assertIn("does not support", out)

    def test_actions_need_only_default_days(self):
        self.assertIn("PASS", self.check("{default-days: 7}", eco="github-actions"))


class OsvSummary(unittest.TestCase):
    def report(self, packages):
        d = repo({"package-lock.json": "{}"})
        path = os.path.join(d, "report.json")
        pk = lambda n, v, vulns, groups: {"package": {"name": n, "version": v, "ecosystem": "npm"}, "vulnerabilities": vulns, "groups": groups}
        with open(path, "w") as fh:
            json.dump({"results": [{"source": {"path": d + "/package-lock.json"}, "packages": [pk(*p) for p in packages]}]}, fh)
        return d, path

    def test_malware_is_critical_and_withdrawn_is_not(self):
        d, path = self.report([
            ("evil", "1.0.0", [{"id": "MAL-2026-1"}], [{"ids": ["MAL-2026-1"]}]),
            ("innocent", "1.0.0", [{"id": "MAL-2026-2", "withdrawn": "2026-01-01"}], [{"ids": ["MAL-2026-2"]}]),
        ])
        out = helper(DEPCHECK, "osv-summary", path, d)
        crit = [l for l in out if l.startswith("CRIT")]
        self.assertEqual(len(crit), 1)
        self.assertIn("evil@1.0.0", crit[0])
        self.assertNotIn("innocent", crit[0])

    def test_critical_names_a_fixed_version(self):
        aff = [{"package": {"name": "lib"}, "ranges": [{"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "1.2.5"}]}]}]
        d, path = self.report([("lib", "1.2.0", [{"id": "GHSA-1", "affected": aff}], [{"ids": ["GHSA-1"], "max_severity": "9.8"}])])
        urgent = [l for l in helper(DEPCHECK, "osv-summary", path, d) if "URGENT" in l]
        self.assertEqual(len(urgent), 1)
        self.assertIn("1.2.5", urgent[0])

    def test_below_critical_is_not_urgent(self):
        d, path = self.report([("lib", "1.0.0", [{"id": "GHSA-2"}], [{"ids": ["GHSA-2"], "max_severity": "8.9"}])])
        self.assertFalse([l for l in helper(DEPCHECK, "osv-summary", path, d) if "URGENT" in l])


class Network(unittest.TestCase):
    def test_only_https_is_fetched(self):
        dc = load(DEPCHECK, "depcheck_net")
        net = dc.Net()
        for url in ("file:///etc/hosts", "http://example.com/", "ftp://example.com/x"):
            with self.subTest(url=url):
                self.assertIsNone(net.get(url))
        self.assertEqual(net.failures, 3)


class BranchRules(unittest.TestCase):
    def run_with(self, answers):
        import io
        from contextlib import redirect_stdout
        dc = load(DEPCHECK, "depcheck_br")
        def fake(url, **kw):
            for suffix, value in answers.items():
                if url.endswith(suffix):
                    return value
            return None
        dc.NET.json = fake
        out = io.StringIO()
        with redirect_stdout(out):
            dc.cmd_branchrules("o/r")
        return out.getvalue()

    PUBLIC = {"/repos/o/r": {"private": False, "default_branch": "main"}}

    def test_both_rules_pass(self):
        out = self.run_with({**self.PUBLIC, "/rules/branches/main": [{"type": "deletion"}, {"type": "non_fast_forward"}]})
        self.assertTrue(out.startswith("PASS"))

    def test_a_missing_rule_is_named(self):
        out = self.run_with({**self.PUBLIC, "/rules/branches/main": [{"type": "deletion"}], "/branches/main": {"protected": True}})
        self.assertIn("does not block force pushes", out)
        self.assertNotIn("or deletion", out)

    def test_classic_protection_is_not_called_a_pass(self):
        out = self.run_with({**self.PUBLIC, "/rules/branches/main": [], "/branches/main": {"protected": True}})
        self.assertIn("cannot read", out)
        self.assertTrue(out.startswith("WARN"))

    def test_private_or_unreadable_repos_say_nothing(self):
        self.assertEqual(self.run_with({"/repos/o/r": {"private": True, "default_branch": "main"}}), "")
        self.assertEqual(self.run_with({}), "")

    def test_unreadable_rules_are_not_a_pass(self):
        self.assertTrue(self.run_with(self.PUBLIC).startswith("WARN"))


class ReadmeTemplates(unittest.TestCase):
    def test_each_framework_keeps_the_standard_order_and_both_boxes(self):
        for name in ("README.md", "README-field-guide.md", "README-reference-card.md"):
            with self.subTest(template=name):
                with open(os.path.join(ROOT, "templates", "docs", name)) as fh:
                    text = fh.read()
                self.assertIn("> [!IMPORTANT]\n> **Status", text)
                self.assertIn("> [!NOTE]\n> **LLM use.", text)
                out = " ".join(helper(DOCSCHECK, "readme", repo({"README.md": text})))
                self.assertNotIn("no section for", out)
                self.assertNotIn("out of the standard order", out)
                self.assertNotIn("no logo, screenshot or diagram", out)


class Targets(unittest.TestCase):
    def test_a_labelled_path_is_reported_under_its_label(self):
        target = repo({"README.md": "# x\n"})
        listing = os.path.join(tempfile.mkdtemp(), "t.yaml")
        with open(listing, "w") as fh:
            fh.write(f"targets:\n  - owner/name={target}\n")
        out = bash(f"PATH=/usr/bin:/bin:$PATH bash scripts/conform.sh audit --all --targets-file {listing} 2>/dev/null")
        rows = [l for l in out.splitlines() if l.startswith("| owner/name |")]
        self.assertEqual(len(rows), 1, out[-600:])
        self.assertNotIn("clone failed", rows[0])
        self.assertNotIn(target, rows[0])


class Changelog(unittest.TestCase):
    GOOD = "# Changelog\n\n## Unreleased\n\n- **Fixed**: The setting was read wrongly, so users saw the wrong value on every start.\n  ([#4](https://github.com/o/r/pull/4), `abc1234`)\n"

    def test_good_entry_passes(self):
        self.assertTrue(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": self.GOOD}))[0].startswith("PASS"))

    BREAK = "- **Changed (breaking)**: The old option is removed, so set the new one before you upgrade. (#9)\n"
    PLAIN = "- **Fixed**: A long enough line about what was fixed and why it mattered. (#8)\n"

    def run_log(self, body):
        return " ".join(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": "# C\n\n## 2026.1.2\n\n" + body})))

    def test_breaking_section_first_passes(self):
        self.assertTrue(self.run_log("### Breaking changes\n\n" + self.BREAK + "\n### Changes\n\n" + self.PLAIN).startswith("PASS"))

    def test_a_buried_breaking_change_is_flagged(self):
        for body in (self.PLAIN + self.BREAK, "### Changes\n\n" + self.PLAIN + "\n### Breaking changes\n\n" + self.BREAK):
            with self.subTest(body=body[:20]):
                self.assertIn("do not open with", self.run_log(body))

    def test_a_subheading_gives_the_type(self):
        text = "# C\n\n## 1.2.0\n\n### Added\n- Support for a second device, because the first one is discontinued. (#14)\n\n### Bug Fixes\n- The entity no longer disappears after a restart and break automations. (#15)\n"
        self.assertTrue(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": text}))[0].startswith("PASS"))

    def test_an_untyped_subheading_or_a_new_release_gives_no_type(self):
        text = "# C\n\n## 1.1.0\n\n### Fixed\n- A long enough line about what was fixed and why it was. (#1)\n\n## 1.0.0\n- A long enough line with no type of its own at all here. (#2)\n\n### Notes\n- Another long enough line that has no type given to it. (#3)\n"
        out = " ".join(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": text})))
        self.assertIn("2 of 3 CHANGELOG.md entries have no type", out)

    def test_a_sentence_starting_with_a_verb_is_not_a_type(self):
        out = " ".join(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": "# C\n\n## Unreleased\n\n- Fixed the thing that was wrong in the reader, after a report (#4).\n"})))
        self.assertIn("no type of change", out)

    def test_missing_reference_and_reason_are_flagged(self):
        bad = "# Changelog\n\n## Unreleased\n\n- Fix bug\n- **Fixed**: A long enough description of what changed and why it did, with no reference at all.\n"
        out = " ".join(helper(DOCSCHECK, "changelog", repo({"CHANGELOG.md": bad})))
        self.assertIn("no commit or pull request reference", out)
        self.assertIn("too short", out)
        self.assertIn("no type of change", out)


class Scanners(unittest.TestCase):
    def scan(self, lines):
        d = repo({"f.txt": "\n".join(lines) + "\n"})
        out = bash(f'. scripts/lib/audit-checks.sh; echo "E:$(_conformit_scan_emails {d} | cut -d: -f2 | sort -n | tr "\\n" " ")"; echo "P:$(_conformit_scan_private_urls {d} | cut -d: -f2 | sort -n | tr "\\n" " ")"')
        return dict(l.split(":", 1) for l in out.splitlines())

    def test_placeholders_pass_and_real_ones_fail(self):
        at, dot = "@", "."
        lines = [
            "git clone git" + at + "github.com:you/fleet.git",              # 1 exempt
            "mail you" + at + "example.com",                                 # 2 exempt
            "git clone git" + at + "git.privateforge.io:team/site.git",     # 3 flagged
            "contact jane.doe" + at + "gmail.com",                           # 4 flagged
            "url https://id.example.ts" + dot + "net",                       # 5 exempt
            "url https://box.tail1234.ts" + dot + "net",                     # 6 flagged
            "url https://notexample.ts" + dot + "net",                       # 7 flagged
            "docs 192" + dot + "0.2.10 only",                                # 8 exempt
            "addr 10" + dot + "1.2.3",                                       # 9 flagged
            "mixed 192" + dot + "0.2.10 next to 192" + dot + "168.50.9",    # 10 flagged: the old code hid this
        ]
        got = self.scan(lines)
        self.assertEqual(got["E"].split(), ["3", "4"])
        self.assertEqual(got["P"].split(), ["6", "7", "9", "10"])


class DefaultBranch(unittest.TestCase):
    def test_main_and_master(self):
        main, master = repo({"a": "x"}, "main"), repo({"a": "x"}, "master")
        self.assertEqual(bash(f". scripts/lib/audit-checks.sh; _conformit_default_branch {main}"), "main local")
        self.assertEqual(bash(f". scripts/lib/audit-checks.sh; _conformit_default_branch {master}"), "master local")

    def test_old_branch_references_but_not_other_projects(self):
        wf = "on:\n  push:\n    branches: [master]\n  pull_request:\n    branches:\n      - main\n      - master\njobs:\n  a:\n    steps:\n      - uses: owner/action@master\n"
        d = repo({".github/workflows/ci.yml": wf, "renovate.json": '{"baseBranches": ["master"]}'})
        lines = bash(f". scripts/lib/audit-checks.sh; _conformit_scan_old_branch_refs {d}").split()
        self.assertEqual(sorted(l.split(":")[1] for l in lines if l.startswith(".github")), ["3", "7"])
        self.assertTrue(any(l.startswith("renovate.json") for l in lines))
        self.assertFalse(any(l.endswith(":10") for l in lines))


if __name__ == "__main__":
    unittest.main()
