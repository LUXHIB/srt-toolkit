import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from srt_common import format_ts, parse_ts, shift_cues

class TimestampTests(unittest.TestCase):
    def test_format_carries_rounded_milliseconds(self):
        self.assertEqual(format_ts(59.9996), "00:01:00,000")
        self.assertEqual(format_ts(3599.9996), "01:00:00,000")

    def test_format_clamps_negative_to_zero(self):
        self.assertEqual(format_ts(-2.5), "00:00:00,000")

    def test_parse_rejects_invalid_timestamp(self):
        with self.assertRaises(ValueError):
            parse_ts("not a timestamp")

    def test_negative_shift_drops_and_clamps(self):
        cues = [
            {"start": 0.0, "end": 1.0, "text": "gone"},
            {"start": 1.0, "end": 3.0, "text": "clamped"},
            {"start": 4.0, "end": 5.0, "text": "kept"},
        ]
        shifted, dropped, clamped = shift_cues(cues, -2.0)
        self.assertEqual((dropped, clamped), (1, 1))
        self.assertEqual([(c["start"], c["end"]) for c in shifted],
                         [(0.0, 1.0), (2.0, 3.0)])

if __name__ == "__main__":
    unittest.main()

from srt_info import summarize
class SummaryTests(unittest.TestCase):
    def test_summarize_reports_overlaps_and_longest(self):
        cues = [
            {"start": 0.0, "end": 2.0, "text": "one"},
            {"start": 1.5, "end": 5.0, "text": "two"},
        ]
        summary = summarize(cues)
        self.assertEqual(summary["cues"], 2)
        self.assertEqual(summary["overlaps"],
                         [{"cue": 2, "overlap_seconds": 0.5}])
        self.assertEqual(summary["longest_cue"]["cue"], 2)
        self.assertEqual(summary["last_end"], "00:00:05,000")
