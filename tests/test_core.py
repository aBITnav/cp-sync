# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""Unit tests for cp-sync core helpers, parsers, and 6-platform SVG rendering."""
import unittest
from cp_sync.core import ext_for_lang, sanitize
from cp_sync.platforms.codechef import parse_codechef_time
from cp_sync.platforms.hackerearth import _extract_track
from cp_sync.stats_svg import render_6platform_svg


class TestCore(unittest.TestCase):
    def test_ext_for_lang(self):
        self.assertEqual(ext_for_lang("GNU C++17"), "cpp")
        self.assertEqual(ext_for_lang("cpp14"), "cpp")
        self.assertEqual(ext_for_lang("pypy3"), "py")
        self.assertEqual(ext_for_lang("mysql"), "sql")
        self.assertEqual(ext_for_lang("oracle"), "sql")
        self.assertEqual(ext_for_lang("javascript"), "js")
        self.assertEqual(ext_for_lang("java8"), "java")

    def test_sanitize(self):
        self.assertEqual(sanitize("Two Sum (Hard)!"), "two-sum-hard")
        self.assertEqual(sanitize("10 Days of Statistics"), "10-days-of-statistics")

    def test_codechef_time_ist_to_utc(self):
        # 08:48 PM IST on 25/09/2021 == 15:18 UTC == 1632583080
        self.assertEqual(parse_codechef_time("08:48 PM 25/09/21"), 1632583080)

    def test_hackerearth_track_extraction(self):
        self.assertEqual(
            _extract_track("/practice/algorithms/graphs/shortest-path-algorithms/practice-problems/algorithm/foo/"),
            "algorithms-graphs",
        )
        self.assertEqual(
            _extract_track("/challenges/competitive/may-circuits-20/algorithm/foo/"),
            "may-circuits-20",
        )

    def test_render_6platform_svg(self):
        svg = render_6platform_svg({
            "codeforces": {"unique_solved": 915, "max_problem_rating": 2200},
            "leetcode": {"All": 804, "Easy": 211, "Medium": 508, "Hard": 85},
            "hackerrank": {"unique_solved": 319},
            "atcoder": {"unique_solved": 184},
            "hackerearth": {"unique_solved": 86},
            "codechef": {"unique_solved": 38},
        })
        self.assertIn("<svg", svg)
        self.assertIn("2,346 Solved", svg)
        for plat in ("Codeforces", "LeetCode", "HackerRank", "AtCoder", "HackerEarth", "CodeChef"):
            self.assertIn(plat, svg)


if __name__ == "__main__":
    unittest.main()
