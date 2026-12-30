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

Timestamps are parsed strictly: a 1- or 2-digit fraction such as `,5` or `,50` means 500 ms, and minutes/seconds of 60 or more are rejected with a `ValueError` instead of being silently normalised.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT
