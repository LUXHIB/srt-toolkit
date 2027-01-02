# srt-toolkit

Small, dependency-free Python utilities for working with SRT subtitle files —
the kind of checks you want before burning subtitles into a long video.

## Tools

- `srt_info.py` — cue count, first/last timestamps, longest cue, gaps and overlaps
- `srt_shift.py` — shift every cue by a fixed offset (e.g. an intro was added to the video)

## Usage

```bash
python srt_info.py subtitles.srt
python srt_info.py subtitles.srt --json
python srt_shift.py subtitles.srt --by 5.1 --out shifted.srt
python srt_shift.py subtitles.srt --by -2.0 --out shifted.srt
```

Negative shifts drop cues that end at or before zero and clamp a cue that
crosses zero to start at `00:00:00,000`; both counts are reported.

Overlap checks scan cues in start-time order against the latest end seen so far, so a short cue nested inside a long one does not hide later overlaps with the long cue; the reported span uses the earliest start and latest end even when cues are out of order in the file.

Gap checks use the same scan: a gap is the silence between the latest end seen so far and the next cue's start, so a nested short cue does not create a false gap. Text output reports the gap count and the largest gap; `--json` includes every gap (`after_cue`, `before_cue`, `gap_seconds`) plus `largest_gap`, which is `null` when there are no gaps. A long gap can mean missing subtitles, so check the largest one before burning.

Timestamps are parsed strictly: a 1- or 2-digit fraction such as `,5` or `,50` means 500 ms, and minutes/seconds of 60 or more are rejected with a `ValueError` instead of being silently normalised.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT
