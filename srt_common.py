"""Shared SRT parsing/formatting helpers (no dependencies)."""
import math, re

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)")

def parse_ts(s):
    m = TS.search(s)
    if not m:
        raise ValueError(f"invalid SRT timestamp: {s!r}")
    h, mi, sec = (int(x) for x in m.groups()[:3])
    if mi >= 60 or sec >= 60:
        raise ValueError(f"invalid SRT timestamp: {s!r}")
    # The fraction is decimal, not a raw millisecond count: ",5" and
    # ",50" both mean 500 ms. Pad/truncate to exactly three digits.
    ms = int((m.group(4) + "000")[:3])
    return h * 3600 + mi * 60 + sec + ms / 1000.0

def format_ts(t):
    """Format seconds as HH:MM:SS,mmm, carrying rounded milliseconds."""
    total_ms = int(math.floor(max(0.0, t) * 1000 + 0.5))
    h, rem = divmod(total_ms, 3_600_000)
    mi, rem = divmod(rem, 60_000)
    sec, ms = divmod(rem, 1000)
    return f"{h:02d}:{mi:02d}:{sec:02d},{ms:03d}"

def parse_srt(path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read().strip()
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        timing = next((l for l in lines if "-->" in l), None)
        if not timing:
            continue
        start_s, end_s = timing.split("-->", 1)
        body = lines[lines.index(timing) + 1:]
        cues.append({"start": parse_ts(start_s), "end": parse_ts(end_s),
                     "text": "\n".join(body)})
    return cues

def shift_cues(cues, offset):
    """Shift cues, dropping cues that end at/before zero.

    A cue that starts before zero but ends after zero is clamped to start
    at zero, so the output never contains a zero/negative-duration cue.
    Returns (shifted_cues, dropped_count, clamped_count).
    """
    shifted, dropped, clamped = [], 0, 0
    for cue in cues:
        start = cue["start"] + offset
        end = cue["end"] + offset
        if end <= 0:
            dropped += 1
            continue
        if start < 0:
            start = 0.0
            clamped += 1
        shifted.append({**cue, "start": start, "end": end})
    return shifted, dropped, clamped

def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{format_ts(c['start'])} --> {format_ts(c['end'])}\n{c['text']}\n\n")
