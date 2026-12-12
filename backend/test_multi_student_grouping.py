import os
import sys
import unittest

_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_VENV_SITE_PACKAGES = os.path.join(_BACKEND_DIR, ".venv", "Lib", "site-packages")
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)
if os.path.isdir(_VENV_SITE_PACKAGES) and _VENV_SITE_PACKAGES not in sys.path:
    sys.path.append(_VENV_SITE_PACKAGES)

from others.exams import _group_multi_student_pages, _matches_active_student


class TestMultiStudentGrouping(unittest.TestCase):
    def setUp(self):
        self.roster = [
            {"user_id": "u1", "name": "Arun Kumar", "roll_no": "2306"},
            {"user_id": "u2", "name": "Priya Sharma", "roll_no": "2308"},
            {"user_id": "u3", "name": "Arun Kumar", "roll_no": "2310"},
            {"user_id": "u4", "name": "Meena Nair", "roll_no": "2312"},
        ]

    def test_1_full_name_and_roll_every_page(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": False},
            3: {"page_num": 3, "matched": True, "user_id": "u2", "student_name": "Priya Sharma", "roll_no": "2308", "is_start": True},
        }
        groups = _group_multi_student_pages(3, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0, 1])
        self.assertEqual(groups["u2"]["pages"], [2])

    def test_2_full_name_only_on_continuation(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": False, "user_id": None, "student_name": "Arun Kumar", "roll_no": "", "is_start": False},
        }
        groups = _group_multi_student_pages(2, insp, self.roster)
        self.assertEqual(list(groups.keys()), ["u1"])
        self.assertEqual(groups["u1"]["pages"], [0, 1])

    def test_3_partial_name_and_same_roll(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": False, "user_id": None, "student_name": "Arun", "roll_no": "2306", "is_start": False},
            3: {"page_num": 3, "matched": False, "user_id": None, "student_name": "Kumar", "roll_no": "2306", "is_start": False},
            4: {"page_num": 4, "matched": False, "user_id": None, "student_name": "Arun K.", "roll_no": "", "is_start": False},
        }
        groups = _group_multi_student_pages(4, insp, self.roster)
        self.assertEqual(list(groups.keys()), ["u1"])
        self.assertEqual(groups["u1"]["pages"], [0, 1, 2, 3])

    def test_4_roll_number_only_on_continuation(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": True, "user_id": "u1", "student_name": "", "roll_no": "2306", "is_start": False},
        }
        groups = _group_multi_student_pages(2, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0, 1])

    def test_5_no_name_no_roll_continuation_pages(self):
        # 9-page example from user's specification
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": False, "user_id": None, "student_name": "Arun", "roll_no": "2306", "is_start": False},
            3: {"page_num": 3, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            4: {"page_num": 4, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            5: {"page_num": 5, "matched": True, "user_id": "u2", "student_name": "Priya Sharma", "roll_no": "2308", "is_start": True},
            6: {"page_num": 6, "matched": True, "user_id": "u2", "student_name": "Priya", "roll_no": "2308", "is_start": False},
            7: {"page_num": 7, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            8: {"page_num": 8, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            9: {"page_num": 9, "matched": True, "user_id": "u4", "student_name": "Meena Nair", "roll_no": "2312", "is_start": True},
        }
        groups = _group_multi_student_pages(9, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0, 1, 2, 3])
        self.assertEqual(groups["u2"]["pages"], [4, 5, 6, 7])
        self.assertEqual(groups["u4"]["pages"], [8])

    def test_6_different_students_same_name_different_roll(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": True, "user_id": "u3", "student_name": "Arun Kumar", "roll_no": "2310", "is_start": True},
        }
        groups = _group_multi_student_pages(2, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0])
        self.assertEqual(groups["u3"]["pages"], [1])

    def test_7_duplicate_name_with_no_roll_on_new_sheet_unmatched(self):
        # Page 1 has no active student; Page 1 has duplicate name 'Arun Kumar' with no roll number
        insp = {
            1: {"page_num": 1, "matched": False, "user_id": None, "student_name": "Arun Kumar", "roll_no": "", "is_start": True},
        }
        groups = _group_multi_student_pages(1, insp, self.roster)
        self.assertEqual(len(groups), 1)
        only_grp = list(groups.values())[0]
        self.assertFalse(only_grp["is_matched"])
        self.assertEqual(only_grp["pages"], [0])

    def test_8_variable_page_counts(self):
        # Student A has 5 pages (ID only on Page 1), Student B has 2 pages (ID only on Page 6)
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            3: {"page_num": 3, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            4: {"page_num": 4, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            5: {"page_num": 5, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
            6: {"page_num": 6, "matched": True, "user_id": "u2", "student_name": "Priya Sharma", "roll_no": "2308", "is_start": True},
            7: {"page_num": 7, "matched": False, "user_id": None, "student_name": "", "roll_no": "", "is_start": False},
        }
        groups = _group_multi_student_pages(7, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0, 1, 2, 3, 4])
        self.assertEqual(groups["u2"]["pages"], [5, 6])

    def test_9_unknown_or_conflicting_roll_number_never_merges(self):
        insp = {
            1: {"page_num": 1, "matched": True, "user_id": "u1", "student_name": "Arun Kumar", "roll_no": "2306", "is_start": True},
            2: {"page_num": 2, "matched": False, "user_id": None, "student_name": "Arun Kumar", "roll_no": "9999", "is_start": True},
        }
        groups = _group_multi_student_pages(2, insp, self.roster)
        self.assertEqual(groups["u1"]["pages"], [0])
        unmatched = [g for g in groups.values() if not g["is_matched"]]
        self.assertEqual(len(unmatched), 1)
        self.assertEqual(unmatched[0]["pages"], [1])


if __name__ == "__main__":
    unittest.main()
