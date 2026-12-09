#!/usr/bin/env python3
"""Fail if git tracks a keystore, private key or password file. Exit 2 when git cannot list tracked files."""
import re
import subprocess
import sys
from pathlib import Path

EXTENSIONS = ("jks", "keystore", "p12", "pfx", "pem", "key", "pk8", "der", "jceks")
NAMES = ("keystore.properties", "key.properties", "signing.properties")
KEY_MATERIAL = re.compile(
    r"(^|/)([^/]*\.(" + "|".join(EXTENSIONS) + r"|password)|(" + "|".join(n.replace(".", r"\.") for n in NAMES) + r"))$",
    re.IGNORECASE,
)


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    try:
        result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True)
    except OSError as error:
        print(f"cannot run git: {error}", file=sys.stderr)
        return 2
    if result.returncode != 0:
        print("git ls-files failed; cannot prove no key material is tracked", file=sys.stderr)
        return 2
    tracked = [p for p in result.stdout.decode("utf-8").split("\0") if p]
    bad = [p for p in tracked if KEY_MATERIAL.search(p)]
    if bad:
        print("tracked key material: " + ", ".join(bad), file=sys.stderr)
        return 1
    print(f"no key material tracked ({len(tracked)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
