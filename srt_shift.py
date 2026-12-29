#!/usr/bin/env python3
"""Shift every cue in an SRT file by a fixed offset in seconds."""
import argparse
from srt_common import parse_srt, shift_cues, write_srt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt"); ap.add_argument("--by", type=float, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cues, dropped, clamped = shift_cues(parse_srt(args.srt), args.by)
    write_srt(cues, args.out)
    print(f"shifted {len(cues)} cues by {args.by:+.3f}s -> {args.out}")
    if dropped:
        print(f"dropped {dropped} cue(s) ending at or before 00:00:00,000")
    if clamped:
        print(f"clamped {clamped} cue(s) to start at 00:00:00,000")

if __name__ == "__main__":
    main()
