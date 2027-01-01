import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from commit_world import data, public
from commit_world.themes.alpine import render
from .helpers import demo, edge_cases, make_weeks
from .test_cli import run


class Alpine(unittest.TestCase):
    def test_all_dates_are_represented_once(self):
        for name, weeks in edge_cases().items():
            with self.subTest(calendar=name):
                info = data.summarize(weeks, [])
                svg = render(weeks, info, mode="night")
                root = ET.fromstring(svg)
                lots = root.findall('.//*[@data-kind="day"]')
                self.assertCountEqual([(g.get("data-date"), int(g.get("data-count"))) for g in lots],
                                      [(stamp, count) for week in weeks for _, count, stamp in week])
                self.assertEqual(svg.count('href="#clock"'), int(info["total"] > 0))
                self.assertLess(len(svg.encode()), 400_000)
                self.assertLess(svg.count("<animate"), 150)

    def test_levels_and_first_maximum(self):
        weeks = make_weeks(lambda w, d: [0, 1, 2, 3, 4, 9, 9][d], n=1)
        tree = ET.fromstring(render(weeks, data.summarize(weeks, [])))
        lots = tree.findall('.//*[@data-kind="day"]')
        def asset(index):
            return lots[index].find(".//{*}use").get("{http://www.w3.org/1999/xlink}href")
        self.assertEqual(asset(5), "#clock")
        self.assertNotEqual(asset(6), "#clock")
        self.assertNotIn(asset(1), ("#house", "#lodge"))

    def test_references_resolve_in_both_modes(self):
        for mode in ("day", "night"):
            root = ET.fromstring(render(*demo(), mode=mode))
            ids = [n.get("id") for n in root.iter() if n.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            for node in root.iter():
                for k, v in node.items():
                    if k.endswith("href"):
                        self.assertIn(v, {"#"+i for i in ids})
                    if v.startswith("url("):
                        self.assertIn(v[5:-1], ids)

    def test_no_repo_requests_for_alpine(self):
        weeks, _ = demo()
        with tempfile.TemporaryDirectory() as out, mock.patch.object(data, "fetch_weeks", return_value=weeks), \
                mock.patch.object(data, "fetch_languages") as languages:
            code, _, err = run("u", "--themes", "alpine", "--out", out, env={"GITHUB_TOKEN": "abc"})
            self.assertEqual(code, 0, err)
            languages.assert_not_called()


class Import(unittest.TestCase):
    def test_public_calendar_orders_tooltips_and_ignores_token(self):
        html = b"""
        <td data-date="2026-01-04" id="b"></td>
        <td id="a" data-date="2026-01-03"></td>
        <td id="c" data-date="2026-01-05"></td>
        <tool-tip for="a">1 contribution on January 3rd.</tool-tip>
        <tool-tip for="b">1,234 contributions on January 4th.</tool-tip>
        <tool-tip for="c">No contributions on January 5th.</tool-tip>
        """
        with mock.patch("urllib.request.urlopen") as request, tempfile.TemporaryDirectory() as out:
            request.return_value.__enter__.return_value.read.return_value = html
            saved = Path(out) / "calendar.json"
            code, _, err = run("test", "--public", "--themes", "alpine", "--out", out,
                               "--save-data", str(saved), env={"GITHUB_TOKEN": "unused"})
            self.assertEqual(code, 0, err)
            self.assertFalse(request.call_args.args[0].has_header("Authorization"))
            weeks, info = data.load(saved)
            self.assertEqual([len(w) for w in weeks], [1, 2])
            self.assertEqual((info["total"], info["streak"]), (1235, 2))

    def test_fail_closed_on_missing_tooltip(self):
        parser = public.CalendarParser()
        parser.feed('<td data-date="2026-01-04" id="b"></td>')
        with self.assertRaises(data.DataError):
            parser.calendar()

    def test_untrusted_data_recomputes_summary_and_rejects_bad_dates(self):
        weeks, info = demo()
        with tempfile.TemporaryDirectory() as out:
            file = Path(out) / "calendar.json"
            data.save(file, weeks, dict(info, best_date="<invalid>"))
            self.assertEqual(data.load(file)[1], info)
            weeks[1][2][2] = "not a date"
            data.save(file, weeks, info)
            with self.assertRaises(data.DataError):
                data.load(file)
