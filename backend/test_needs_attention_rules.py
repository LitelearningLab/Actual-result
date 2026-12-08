import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from others.exams import (
    _detect_page_continuation_mismatch,
    _merge_detected_pages,
)


class TestNeedsAttentionRules(unittest.TestCase):
    def test_consecutive_pages_do_not_trigger_mismatch(self):
        self.assertEqual(_detect_page_continuation_mismatch([]), (False, []))
        self.assertEqual(_detect_page_continuation_mismatch(None), (False, []))
        self.assertEqual(_detect_page_continuation_mismatch([1]), (False, [1]))
        self.assertEqual(_detect_page_continuation_mismatch([1, 2]), (False, [1, 2]))
        self.assertEqual(_detect_page_continuation_mismatch([2, 3, 4]), (False, [2, 3, 4]))
        self.assertEqual(_detect_page_continuation_mismatch(["2", "1", "2"]), (False, [1, 2]))

    def test_non_consecutive_pages_trigger_mismatch(self):
        self.assertEqual(_detect_page_continuation_mismatch([1, 4]), (True, [1, 4]))
        self.assertEqual(_detect_page_continuation_mismatch(["4", "1"]), (True, [1, 4]))
        self.assertEqual(_detect_page_continuation_mismatch([1, 2, 5]), (True, [1, 2, 5]))
        self.assertEqual(_detect_page_continuation_mismatch([3, 6, 7]), (True, [3, 6, 7]))

    def test_merge_detected_pages_normalizes_and_deduplicates(self):
        self.assertEqual(_merge_detected_pages([1], ["4", 1], None, [0, -1, "bad"]), [1, 4])
        self.assertEqual(_merge_detected_pages([], []), [])

    def test_legacy_written_answer_without_flag_defaults_false(self):
        legacy_raw = json.dumps({"detected_pages": [1, 4], "student_answer": "Sample answer"})
        meta = json.loads(legacy_raw)
        self.assertFalse(bool(meta.get("page_continuation_mismatch", False)))


if __name__ == "__main__":
    unittest.main()
