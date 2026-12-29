"""Shared SRT parsing/formatting helpers (no dependencies)."""
import re

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)")

def parse_ts(s):
    m = TS.search(s)
    h, mi, sec, ms = (int(x) for x in m.groups())
    return h * 3600 + mi * 60 + sec + ms / 1000.0

def format_ts(t):
    t = max(0.0, t)
    h = int(t // 3600); mi = int((t % 3600) // 60); sec = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        sec += 1; ms = 0
    return f"{h:02d}:{mi:02d}:{sec:02d},{ms:03d}"

def parse_srt(path):
    text = open(path, encoding="utf-8-sig").read().strip()
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        timing = next((l for l in lines if "-->" in l), None)
        if not timing:
            continue
        start_s, end_s = timing.split("-->")
        body = lines[lines.index(timing) + 1:]
        cues.append({"start": parse_ts(start_s), "end": parse_ts(end_s),
                     "text": "\n".join(body)})
    return cues

def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{format_ts(c['start'])} --> {format_ts(c['end'])}\n{c['text']}\n\n")
