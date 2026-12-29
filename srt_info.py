#!/usr/bin/env python3
"""Inspect an SRT file: counts, span, gaps, overlaps, long cues."""
import argparse, json
from srt_common import parse_srt, format_ts

def summarize(cues):
    if not cues:
        return {"cues": 0, "first_start": None, "last_end": None,
                "overlaps": [], "longest_cue": None, "cues_over_84_chars": 0}
    overlaps = [
        {"cue": i + 1, "overlap_seconds": round(cues[i - 1]["end"] - cues[i]["start"], 3)}
        for i in range(1, len(cues)) if cues[i]["start"] < cues[i - 1]["end"]
    ]
    longest_index, longest = max(
        enumerate(cues, 1), key=lambda item: item[1]["end"] - item[1]["start"])
    return {
        "cues": len(cues),
        "first_start": format_ts(cues[0]["start"]),
        "last_end": format_ts(cues[-1]["end"]),
        "overlaps": overlaps,
        "longest_cue": {
            "cue": longest_index,
            "duration_seconds": round(longest["end"] - longest["start"], 3),
            "text": longest["text"],
        },
        "cues_over_84_chars": sum(1 for c in cues if len(c["text"]) > 84),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt")
    ap.add_argument("--json", action="store_true",
                    help="print machine-readable JSON instead of text")
    args = ap.parse_args()
    summary = summarize(parse_srt(args.srt))
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    if not summary["cues"]:
        print("no cues found"); return
    print(f"cues: {summary['cues']}")
    print(f"first: {summary['first_start']}  last end: {summary['last_end']}")
    print(f"overlaps: {len(summary['overlaps'])}")
    for overlap in summary["overlaps"][:10]:
        print(f"  cue {overlap['cue']} starts "
              f"{overlap['overlap_seconds']:.2f}s before cue {overlap['cue'] - 1} ends")
    longest = summary["longest_cue"]
    print(f"longest cue: {longest['duration_seconds']:.2f}s  {longest['text'][:60]!r}")
    print(f"cues over 84 chars: {summary['cues_over_84_chars']}")

if __name__ == "__main__":
    main()
