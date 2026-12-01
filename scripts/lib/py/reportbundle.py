#!/usr/bin/env python3
"""conformIT: carry the audit's detail reports between two jobs (decision #48).

    reportbundle.py pack   <detail-dir> <certificate.pem> <out>
    reportbundle.py unpack <bundle> <private-key.pem> <out-dir>

The audit job runs scanners and holds no secrets. It packs its detail reports
and encrypts them to a public certificate. Only the publish job, which holds the
token, also holds the private key, so a compromised scanner cannot read the
bundle or steal the token, and a workflow artifact on a public repository
reveals nothing. The scanner job is untrusted from the publish job's side, so
`unpack` accepts only plain `.md` files with safe names and sane sizes, and
extracts by writing bytes itself, never by letting tar decide a path.

Standard library plus the `openssl` program. Prints no key and no content.
"""
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.md$")
MAX_FILES = 500
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 20 * 1024 * 1024


def openssl(args, **kw):
    return subprocess.run(["openssl", "smime", *args], capture_output=True, **kw)


def pack(detail_dir, cert, out):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name in sorted(os.listdir(detail_dir)):
            path = os.path.join(detail_dir, name)
            if os.path.isfile(path) and not os.path.islink(path) and NAME.match(name):
                tar.add(path, arcname=name, recursive=False)
    fd, tmp = tempfile.mkstemp(prefix="bundle-")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(buf.getvalue())
        r = openssl(["-encrypt", "-binary", "-aes256", "-outform", "DER", "-in", tmp, "-out", out, cert])
    finally:
        os.unlink(tmp)
    if r.returncode != 0:
        print("could not encrypt the report bundle", file=sys.stderr)
        return 1
    print(f"packed and encrypted {len(buf.getvalue())} bytes")
    return 0


def unpack(bundle, key, out_dir):
    fd, tmp = tempfile.mkstemp(prefix="bundle-")
    os.close(fd)
    try:
        r = openssl(["-decrypt", "-binary", "-inform", "DER", "-in", bundle, "-inkey", key, "-out", tmp])
        if r.returncode != 0:
            print("could not decrypt the report bundle (wrong key, or not a bundle)", file=sys.stderr)
            return 1
        if os.path.getsize(tmp) > MAX_TOTAL:
            print("refusing an oversized bundle", file=sys.stderr)
            return 1
        os.makedirs(out_dir, exist_ok=True)
        total = count = 0
        with tarfile.open(tmp, mode="r:gz") as tar:
            members = tar.getmembers()
            if len(members) > MAX_FILES:
                print("refusing a bundle with too many files", file=sys.stderr)
                return 1
            for m in members:
                if not m.isfile() or not NAME.match(m.name):
                    print(f"refusing a bundle with an unexpected entry (type or name not allowed)", file=sys.stderr)
                    return 1
                if m.size > MAX_FILE:
                    print("refusing a bundle with an oversized file", file=sys.stderr)
                    return 1
                total += m.size
                if total > MAX_TOTAL:
                    print("refusing an oversized bundle", file=sys.stderr)
                    return 1
            for m in members:
                data = tar.extractfile(m).read()
                with open(os.path.join(out_dir, m.name), "wb") as fh:
                    fh.write(data)
                count += 1
        print(f"unpacked {count} report file(s)")
        return 0
    except tarfile.TarError:
        print("the decrypted bundle is not a valid archive", file=sys.stderr)
        return 1
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def main(argv):
    if len(argv) == 5 and argv[1] == "pack":
        return pack(argv[2], argv[3], argv[4])
    if len(argv) == 5 and argv[1] == "unpack":
        return unpack(argv[2], argv[3], argv[4])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
