#!/usr/bin/env python3
"""Entry point for make.fun `news-image-20261203` (Python 3.13, stdlib only).

The entry image is pre-rendered at build time and shipped as `entry.png`
beside this file (see `render.py` for how it was drawn). This program
copies it byte-identically to the output directory the harness provides,
so both runs of the program produce identical bytes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
