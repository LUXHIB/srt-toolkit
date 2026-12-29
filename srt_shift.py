#!/usr/bin/env python3
"""Shift every cue in an SRT file by a fixed offset in seconds."""
import argparse
from srt_common import parse_srt, write_srt

ap = argparse.ArgumentParser()
ap.add_argument("srt"); ap.add_argument("--by", type=float, required=True)
ap.add_argument("--out", required=True)
args = ap.parse_args()
cues = parse_srt(args.srt)
for c in cues:
    c["start"] += args.by; c["end"] += args.by
write_srt(cues, args.out)
print(f"shifted {len(cues)} cues by {args.by:+.3f}s -> {args.out}")
