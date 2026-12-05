#!/usr/bin/env python3
"""Sync the vendored decoder files in the firmware sketches from the
sister repository jma-geocoder-lite.

Copied files (into both geo-api-esp/ and geo-serial-esp/):
  decoder/geo_impl.h        -> geo_impl.h
  decoder/names4.h          -> names4.h
  decoder/host/impl.h       -> impl.h
  decoder/host/test_points.h-> test_points.h

Usage:
  python3 sync_decoder.py [--from <path to jma-geocoder-lite>] [--apply]

Without --apply it only reports which files differ (dry run). The source
is a sibling checkout (../jma-geocoder-lite) by default; its git commit
is recorded in decoder-source.txt on --apply.
Standard library only.
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILES = [("decoder/geo_impl.h", "geo_impl.h"),
         ("decoder/names4.h", "names4.h"),
         ("decoder/host/impl.h", "impl.h"),
         ("decoder/host/test_points.h", "test_points.h")]
SKETCHES = ("geo-api-esp", "geo-serial-esp")


def digest(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", default=str(HERE.parent / "jma-geocoder-lite"))
    ap.add_argument("--apply", action="store_true", help="actually copy (default: dry run)")
    args = ap.parse_args()
    src = Path(args.src)
    if not (src / "decoder" / "geo_impl.h").exists():
        print(f"error: {src} does not look like a jma-geocoder-lite checkout", file=sys.stderr)
        return 1
    commit = subprocess.run(["git", "-C", str(src), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or "unknown"
    changed = 0
    for rel, name in FILES:
        s = src / rel
        for sketch in SKETCHES:
            d = HERE / sketch / name
            same = d.exists() and digest(d) == digest(s)
            print(f"{'same ' if same else 'DIFF '} {sketch}/{name}")
            if not same:
                changed += 1
                if args.apply:
                    d.write_bytes(s.read_bytes())
    if args.apply:
        (HERE / "decoder-source.txt").write_text(
            f"jma-geocoder-lite commit {commit} ({src})\n")
        print(f"synced from jma-geocoder-lite @ {commit}; recorded in decoder-source.txt")
    else:
        print(f"{changed} file(s) differ. Re-run with --apply to sync from {src} @ {commit}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
