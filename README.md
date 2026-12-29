# srt-toolkit

Small, dependency-free Python utilities for working with SRT subtitle files —
the kind of checks you want before burning subtitles into a long video.

## Tools

- `srt_info.py` — cue count, first/last timestamps, longest cue, gaps and overlaps
- `srt_shift.py` — shift every cue by a fixed offset (e.g. an intro was added to the video)

## Usage

```bash
python srt_info.py subtitles.srt
python srt_shift.py subtitles.srt --by 5.1 --out shifted.srt
python srt_shift.py subtitles.srt --by -2.0 --out shifted.srt
```

## License

MIT
