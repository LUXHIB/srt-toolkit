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

    def test_parse_scales_fraction_digits(self):
        # ",5" / ",50" are 500 ms, not 5 / 50 ms; extra digits truncate.
        self.assertEqual(parse_ts("00:00:01,5"), 1.5)
        self.assertEqual(parse_ts("00:00:01,50"), 1.5)
        self.assertEqual(parse_ts("00:00:01,500"), 1.5)
        self.assertEqual(parse_ts("00:00:01,5009"), 1.5)
        self.assertEqual(parse_ts("00:00:01.25"), 1.25)

    def test_parse_rejects_minutes_or_seconds_over_59(self):
        for bad in ("00:60:00,000", "00:00:60,000", "00:75:00,000"):
            with self.assertRaises(ValueError):
                parse_ts(bad)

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
                         [{"cue": 2, "overlaps_with": 1,
                           "overlap_seconds": 0.5}])
        self.assertEqual(summary["longest_cue"]["cue"], 2)
        self.assertEqual(summary["last_end"], "00:00:05,000")

    def test_summarize_catches_nested_overlap_and_out_of_order_span(self):
        # Cue 3 does not overlap cue 2, but it is still inside cue 1.
        # The earliest start / latest end are not the first/last cues
        # in file order, so the span must come from min/max, not position.
        cues = [
            {"start": 5.0, "end": 15.0, "text": "long"},
            {"start": 6.0, "end": 7.0, "text": "nested short"},
            {"start": 8.0, "end": 9.0, "text": "still inside cue 1"},
            {"start": 1.0, "end": 2.0, "text": "earliest, last in file"},
        ]
        summary = summarize(cues)
        self.assertEqual(summary["first_start"], "00:00:01,000")
        self.assertEqual(summary["last_end"], "00:00:15,000")
        self.assertEqual(summary["overlaps"], [
            {"cue": 2, "overlaps_with": 1, "overlap_seconds": 9.0},
            {"cue": 3, "overlaps_with": 1, "overlap_seconds": 7.0},
        ])

    def test_summarize_reports_gaps_and_largest_gap(self):
        cues = [
            {"start": 0.0, "end": 2.0, "text": "one"},
            {"start": 3.0, "end": 4.0, "text": "two"},
            {"start": 12.0, "end": 13.0, "text": "three"},
        ]
        summary = summarize(cues)
        self.assertEqual(summary["gaps"], [
            {"after_cue": 1, "before_cue": 2, "gap_seconds": 1.0},
            {"after_cue": 2, "before_cue": 3, "gap_seconds": 8.0},
        ])
        self.assertEqual(summary["largest_gap"],
                         {"after_cue": 2, "before_cue": 3,
                          "gap_seconds": 8.0})

    def test_summarize_gap_uses_latest_end_not_nested_cue(self):
        # Cue 2 is nested inside cue 1, so the gap before cue 3 is
        # measured from cue 1's end (15s), not cue 2's end (7s).
        # Touching cues (cue 4 starts exactly when cue 3 ends) are
        # neither a gap nor an overlap.
        cues = [
            {"start": 5.0, "end": 15.0, "text": "long"},
            {"start": 6.0, "end": 7.0, "text": "nested short"},
            {"start": 20.0, "end": 21.0, "text": "after the long cue"},
            {"start": 21.0, "end": 22.0, "text": "touching"},
        ]
        summary = summarize(cues)
        self.assertEqual(summary["gaps"],
                         [{"after_cue": 1, "before_cue": 3,
                           "gap_seconds": 5.0}])

    def test_summarize_empty_has_no_gaps(self):
        summary = summarize([])
        self.assertEqual(summary["gaps"], [])
        self.assertIsNone(summary["largest_gap"])

if __name__ == "__main__":
    unittest.main()
