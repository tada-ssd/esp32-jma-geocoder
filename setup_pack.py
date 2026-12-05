#!/usr/bin/env python3
"""Fetch the GEO1 pack from the sister repository (jma-geocoder-lite) and
generate geo_data.h into both firmware sketches.

Usage: python3 setup_pack.py [--from <pack.bin>] [--pack geocoder_quake.bin]

Pack source, in order:
  1. --from path
  2. a sibling checkout: ../jma-geocoder-lite/data/<pack>
  3. download from https://raw.githubusercontent.com/tada-ssd/jma-geocoder-lite/main/data/<pack>

The pack is derived from Japan Meteorological Agency GIS data; see
NOTICE.md and the core repository for terms.
Standard library only.
"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
RAW = "https://raw.githubusercontent.com/tada-ssd/jma-geocoder-lite/main/data/"


def write_header(data, out):
    lines = [f"// generated from pack ({len(data)} bytes) by setup_pack.py",
             "#pragma once",
             "#include <stdint.h>",
             f"static const uint32_t GEO_LEN = {len(data)};",
             "static const uint8_t GEO_DATA[] = {"]
    for i in range(0, len(data), 20):
        lines.append("  " + ",".join(str(b) for b in data[i:i + 20]) + ",")
    lines.append("};")
    out.write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", default=None, help="path to a GEO1 pack .bin")
    ap.add_argument("--pack", default="geocoder_v2.bin", help="pack file name in the core repo")
    args = ap.parse_args()

    if args.src:
        data = Path(args.src).read_bytes()
        origin = args.src
    else:
        sibling = HERE.parent / "jma-geocoder-lite" / "data" / args.pack
        if sibling.exists():
            data = sibling.read_bytes()
            origin = str(sibling)
        else:
            url = RAW + args.pack
            print(f"downloading {url}")
            data = urllib.request.urlopen(url).read()
            origin = url
    if data[:4] != b"GEO1":
        print("error: not a GEO1 pack", file=sys.stderr)
        return 1
    print(f"pack: {origin} ({len(data)} bytes, md5 {hashlib.md5(data).hexdigest()})")
    for sketch in ("geo-api-esp", "geo-serial-esp"):
        out = HERE / sketch / "geo_data.h"
        write_header(data, out)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
