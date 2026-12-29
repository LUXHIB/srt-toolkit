#!/usr/bin/env python3
"""Inspect an SRT file: counts, span, gaps, overlaps, long cues."""
import sys
from srt_common import parse_srt, format_ts

def main(path):
    cues = parse_srt(path)
    if not cues:
        print("no cues found"); return
    print(f"cues: {len(cues)}")
    print(f"first: {format_ts(cues[0]['start'])}  last end: {format_ts(cues[-1]['end'])}")
    overlaps = [(i, cues[i]['start'] - cues[i-1]['end'])
                for i in range(1, len(cues)) if cues[i]['start'] < cues[i-1]['end']]
    print(f"overlaps: {len(overlaps)}")
    for i, d in overlaps[:10]:
        print(f"  cue {i+1} starts {-d:.2f}s before cue {i} ends")
    longest = max(cues, key=lambda c: c['end'] - c['start'])
    print(f"longest cue: {longest['end']-longest['start']:.2f}s  {longest['text'][:60]!r}")
    long_text = [c for c in cues if len(c['text']) > 84]
    print(f"cues over 84 chars: {len(long_text)}")

if __name__ == "__main__":
    main(sys.argv[1])
