"""Tests for first_seen_chart.py. Run: python3 -m unittest discover -s .agents/skills/geo-software-research-competitor/scripts"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import first_seen_chart  # noqa: E402


def card(org, seen):
    tail = f"first_seen: {seen}\nfirst_seen_by: wayback\n" if seen else ""
    return f"---\nfinancial: commercial\norganization: {org}\n{tail}---\n\n# x\n"


class Count(unittest.TestCase):
    def setUp(self):
        self.c = first_seen_chart.count([
            card("individual", "2020-05-01"), card("corp-smb", "2020-01-01"), card("corp-ent", "2022-03-03"),
            card("gov-central", "2022-01-01"), card("individual", "none"), card("corp-ent", None)])

    def test_years_run_without_gaps(self):
        self.assertEqual(self.c["years"], [2020, 2021, 2022])

    def test_corporate_is_smb_and_ent_and_total_includes_government(self):
        self.assertEqual(self.c["new"]["individual"], [1, 0, 0])
        self.assertEqual(self.c["new"]["corporate"], [1, 0, 1])
        self.assertEqual(self.c["new"]["total"], [2, 0, 2])

    def test_cumulative(self):
        self.assertEqual(self.c["cumulative"]["total"], [2, 2, 4])

    def test_cards_without_a_date_are_counted_apart(self):
        self.assertEqual(self.c["undated"], 2)


if __name__ == "__main__":
    unittest.main()
