#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader's output directory.

This program is deliberately tiny and uses only the Python standard
library: the grader runs it with no third-party packages installed,
so importing PIL, numpy or anything beyond os / shutil / sys would
fail the run before it even starts.

The image itself is rendered at build time by gen.py (which does use
PIL) and committed to this repository as entry.png. At grade time this
program only has to move those exact bytes to the output directory
the grader points at with MAKEFUN_OUTPUT_DIR.

Behaviour:
  * The source is entry.png next to this file, inside the repository.
  * The destination is <MAKEFUN_OUTPUT_DIR>/entry.png, defaulting to
    an "out" directory next to this file when the variable is unset.
  * The destination directory is created if it does not exist yet.
  * The copy is byte-exact (shutil.copyfile) and is verified after
    the copy by comparing file sizes and SHA-256 digests.
  * The program exits non-zero if the source is missing, if the copy
    fails, or if the verification does not match, so a broken entry
    fails loudly instead of silently shipping a wrong image.
  * Nothing is read from the network and nothing is written outside
    the output directory, so the program is safe to run twice: both
    runs write the same bytes, as the competition requires.

Run it locally the same way the grader does:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
and then compare out/entry.png with entry.png in this repository.
"""

import hashlib
import os
import shutil
import sys


def sha256_of(path):
    """Return the hex SHA-256 digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(repo_dir, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dest = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("main.py: source image not found: %s" % source,
              file=sys.stderr)
        return 1

    with open(source, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("main.py: source is not a PNG file", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, dest)

    src_size = os.path.getsize(source)
    dst_size = os.path.getsize(dest)
    if src_size != dst_size:
        print("main.py: size mismatch after copy (%d != %d)"
              % (src_size, dst_size), file=sys.stderr)
        return 1
    if src_size > 1048576:
        print("main.py: entry.png over the 1 MiB cap: %d bytes"
              % src_size, file=sys.stderr)
        return 1

    src_hash = sha256_of(source)
    dst_hash = sha256_of(dest)
    if src_hash != dst_hash:
        print("main.py: sha256 mismatch after copy", file=sys.stderr)
        return 1

    print("main.py: copied %s -> %s (%d bytes, sha256=%s)"
          % (source, dest, dst_size, dst_hash))
    print("main.py: done -- entry is deterministic, reruns match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
