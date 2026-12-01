"""Tests for the encrypted report bundle (decision #48). Needs the openssl program."""
import io
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLE = os.path.join(ROOT, "scripts", "lib", "py", "reportbundle.py")
HAVE_OPENSSL = shutil.which("openssl") is not None


def run(*args):
    return subprocess.run([sys.executable, "-B", BUNDLE, *args], capture_output=True, text=True)


def keypair(d, name="key"):
    key, cert = os.path.join(d, name + ".pem"), os.path.join(d, name + ".crt")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key, "-out", cert,
                    "-subj", "/CN=test", "-days", "2"], capture_output=True, check=True)
    return key, cert


def encrypt_bytes(d, data, cert):
    plain, out = os.path.join(d, "plain.tgz"), os.path.join(d, "hostile.cms")
    with open(plain, "wb") as fh:
        fh.write(data)
    subprocess.run(["openssl", "smime", "-encrypt", "-binary", "-aes256", "-outform", "DER", "-in", plain, "-out", out, cert],
                   capture_output=True, check=True)
    return out


def tar_with(add):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        add(tar)
    return buf.getvalue()


@unittest.skipUnless(HAVE_OPENSSL, "openssl not installed")
class Bundle(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="bundle-test-")
        self.key, self.cert = keypair(self.d)

    def test_round_trip_keeps_only_markdown_reports(self):
        src = os.path.join(self.d, "detail")
        os.makedirs(src)
        for n, t in (("a.md", "# a\n"), ("b.md", "# b\n"), ("secret.txt", "nope\n")):
            with open(os.path.join(src, n), "w") as fh:
                fh.write(t)
        out = os.path.join(self.d, "b.cms")
        self.assertEqual(run("pack", src, self.cert, out).returncode, 0)
        dest = os.path.join(self.d, "out")
        self.assertEqual(run("unpack", out, self.key, dest).returncode, 0)
        self.assertEqual(sorted(os.listdir(dest)), ["a.md", "b.md"])
        self.assertEqual(open(os.path.join(dest, "a.md")).read(), "# a\n")

    def test_the_wrong_key_cannot_read_it(self):
        src = os.path.join(self.d, "detail")
        os.makedirs(src)
        open(os.path.join(src, "a.md"), "w").write("x")
        out = os.path.join(self.d, "b.cms")
        run("pack", src, self.cert, out)
        other, _ = keypair(self.d, "other")
        r = run("unpack", out, other, os.path.join(self.d, "o"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(os.listdir(os.path.join(self.d, "o")) if os.path.isdir(os.path.join(self.d, "o")) else [], [])

    def hostile(self, add):
        bundle = encrypt_bytes(self.d, tar_with(add), self.cert)
        dest = os.path.join(self.d, "dest")
        r = run("unpack", bundle, self.key, dest)
        written = os.listdir(dest) if os.path.isdir(dest) else []
        return r, written

    def test_path_traversal_is_refused_and_nothing_is_written(self):
        def add(tar):
            info = tarfile.TarInfo("../escape.md")
            info.size = 3
            tar.addfile(info, io.BytesIO(b"bad"))
        r, written = self.hostile(add)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(written, [])
        self.assertFalse(os.path.exists(os.path.join(self.d, "escape.md")))

    def test_symlinks_are_refused(self):
        def add(tar):
            info = tarfile.TarInfo("link.md")
            info.type = tarfile.SYMTYPE
            info.linkname = "/etc/passwd"
            tar.addfile(info)
        r, written = self.hostile(add)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(written, [])

    def test_a_bad_name_is_refused(self):
        def add(tar):
            info = tarfile.TarInfo("run me.sh")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        r, _ = self.hostile(add)
        self.assertEqual(r.returncode, 1)

    def test_an_oversized_file_is_refused(self):
        def add(tar):
            info = tarfile.TarInfo("big.md")
            info.size = 3 * 1024 * 1024
            tar.addfile(info, io.BytesIO(b"x" * info.size))
        r, written = self.hostile(add)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(written, [])

    def test_a_good_file_next_to_a_bad_one_writes_nothing(self):
        def add(tar):
            good = tarfile.TarInfo("ok.md")
            good.size = 2
            tar.addfile(good, io.BytesIO(b"ok"))
            bad = tarfile.TarInfo("../x.md")
            bad.size = 1
            tar.addfile(bad, io.BytesIO(b"x"))
        r, written = self.hostile(add)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(written, [])


if __name__ == "__main__":
    unittest.main()
