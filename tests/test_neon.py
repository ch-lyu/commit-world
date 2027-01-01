import os
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

from commit_world.data import summarize
from commit_world.engine import BUDGET_ANIMATIONS, BUDGET_BYTES
from commit_world.themes.city.neon import render

from .helpers import edge_cases, make_weeks


class Neon(unittest.TestCase):
    @mock.patch.dict(os.environ, {"COMMIT_WORLD_ANNOTATE": "1"})
    def test_lots_follow_calendar_and_first_peak(self):
        weeks = make_weeks(lambda w, d: 20 if d == 4 else d, n=3)
        weeks[0] = weeks[0][2:]
        weeks[-1] = weeks[-1][:3]
        svg = ET.fromstring(render(weeks, summarize(weeks, [])))
        lots = svg.findall('.//*[@data-kind="day"]')
        self.assertCountEqual(
            [(lot.get("data-date"), int(lot.get("data-count"))) for lot in lots],
            [(date, count) for week in weeks for _, count, date in week],
        )
        refs = {
            lot.get("data-date"): lot.find(".//{*}use").get("{http://www.w3.org/1999/xlink}href")
            for lot in lots
        }
        self.assertEqual([date for date, ref in refs.items() if ref == "#needle"], [weeks[0][2][2]])
        ids = {node.get("id") for node in svg.iter()}
        self.assertTrue(all(ref[1:] in ids for ref in refs.values()))

    def test_quiet_year_has_no_record_tower(self):
        weeks = make_weeks(lambda w, d: 0)
        self.assertNotIn("#needle", render(weeks, summarize(weeks, [])))

    def test_night_uses_distinct_colors_and_stays_small(self):
        weeks = edge_cases()["every day heavy"]
        info = summarize(weeks, [])
        night = render(weeks, info, mode="night")
        ET.fromstring(night)
        self.assertNotEqual(night, render(weeks, info))
        self.assertEqual(night, render(weeks, info, mode="night"))
        self.assertLess(len(night.encode()), BUDGET_BYTES)
        self.assertLessEqual(night.count("<animate"), BUDGET_ANIMATIONS)
