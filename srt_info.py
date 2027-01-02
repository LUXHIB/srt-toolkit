#!/usr/bin/env python3
"""Inspect an SRT file: counts, span, gaps, overlaps, long cues."""
import argparse, json
from srt_common import parse_srt, format_ts

def summarize(cues):
    if not cues:
        return {"cues": 0, "first_start": None, "last_end": None,
                "overlaps": [], "gaps": [], "largest_gap": None,
                "longest_cue": None, "cues_over_84_chars": 0}
    # Scan in start-time order against the latest end seen so far, not
    # just the previous cue in the file: a short cue nested inside a
    # long one must not hide later overlaps with the long cue, and an
    # out-of-order cue must not be reported as overlapping a cue it
    # merely follows in the file.
    overlaps, gaps = [], []
    latest_end, latest_end_cue = None, None
    by_start = sorted(enumerate(cues, 1),
                      key=lambda item: (item[1]["start"], item[1]["end"]))
    for i, cue in by_start:
        if latest_end is not None and cue["start"] < latest_end:
            overlaps.append({
                "cue": i,
                "overlaps_with": latest_end_cue,
                "overlap_seconds": round(latest_end - cue["start"], 3),
            })
        elif latest_end is not None and cue["start"] > latest_end:
            # A gap is measured from the latest end seen so far, so a
            # short cue nested inside a long one does not create a
            # false gap before the next cue after the long one.
            gaps.append({
                "after_cue": latest_end_cue,
                "before_cue": i,
                "gap_seconds": round(cue["start"] - latest_end, 3),
            })
        if latest_end is None or cue["end"] > latest_end:
            latest_end, latest_end_cue = cue["end"], i
    longest_index, longest = max(
        enumerate(cues, 1), key=lambda item: item[1]["end"] - item[1]["start"])
    return {
        "cues": len(cues),
        "first_start": format_ts(min(c["start"] for c in cues)),
        "last_end": format_ts(max(c["end"] for c in cues)),
        "overlaps": overlaps,
        "gaps": gaps,
        "largest_gap": max(gaps, key=lambda gap: gap["gap_seconds"],
                           default=None),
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
              f"{overlap['overlap_seconds']:.2f}s before cue {overlap['overlaps_with']} ends")
    print(f"gaps: {len(summary['gaps'])}")
    largest_gap = summary["largest_gap"]
    if largest_gap:
        print(f"  largest gap: {largest_gap['gap_seconds']:.2f}s between "
              f"cue {largest_gap['after_cue']} and cue {largest_gap['before_cue']}")
    longest = summary["longest_cue"]
    print(f"longest cue: {longest['duration_seconds']:.2f}s  {longest['text'][:60]!r}")
    print(f"cues over 84 chars: {summary['cues_over_84_chars']}")

if __name__ == "__main__":
    main()
