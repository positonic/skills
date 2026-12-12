#!/usr/bin/env python3
"""Fail when a team's private name appears in this public repo.

Usage: check_private_names.py              check all tracked files
       check_private_names.py --add NAME   add a name to the list

private-names.txt holds SHA-256 hashes, so the list does not publish the names.
A name is one word, or words joined by "-", and the match is case-sensitive.
CHANGELOG.md is history, so it is not checked.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = Path(__file__).resolve().parent / "private-names.txt"
WORD = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")


def digest(word):
    return hashlib.sha256(word.encode()).hexdigest()


def words(line):
    for match in WORD.findall(line):
        parts = match.split("-")
        for i in range(len(parts)):
            for j in range(i + 1, len(parts) + 1):
                yield "-".join(parts[i:j])


def main(argv):
    names = set(LIST.read_text().split())
    if argv[:1] == ["--add"]:
        if len(argv) != 2 or not WORD.fullmatch(argv[1]):
            sys.exit("give one name: letters, digits and '-' only")
        LIST.write_text("\n".join(sorted(names | {digest(argv[1])})) + "\n")
        return 0
    if not names:
        sys.exit("private-names.txt is empty, so nothing was checked")
    files = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    found = 0
    for name in filter(None, files.split("\0")):
        path = ROOT / name
        if name == "CHANGELOG.md" or path.is_symlink() or not path.is_file():
            continue
        lines = [(0, name)] + list(enumerate(path.read_text(errors="ignore").splitlines(), 1))
        for number, line in lines:
            for word in sorted({w for w in words(line) if digest(w) in names}):
                print(f"{name}:{number}: private name: {word}")
                found += 1
    print(f"{found} private names found")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
