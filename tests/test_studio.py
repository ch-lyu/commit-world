"""Exercise the CLI/Blender boundary without requiring Blender on the test host."""

import json
import os
from pathlib import Path
from subprocess import CalledProcessError
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

from commit_world import studio
from .helpers import FIXTURE, demo, make_weeks
from .test_cli import run


def camera(weeks):
    return dict(
        size=[1000, 520],
        weeks=len(weeks),
        front=-5.45,
        depth=2.83,
        origin=[500, 240],
        axes=[[15, 5], [10, -8], [0, -15]],
    )


class Harbor(unittest.TestCase):
    def test_day_night_assets_are_isolated_from_profile_token(self):
        weeks, _ = demo()
        calls = []

        def render(args, env, check):
            calls.append(args)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertTrue(check)
            self.assertEqual(json.loads(Path(args[2]).read_text()), {"weeks": weeks})
            png = Path(args[3])
            png.write_bytes(b"png")
            png.with_suffix(".camera.json").write_text(json.dumps(camera(weeks)))
            png.with_suffix(".webp").write_bytes(b"webp")
            Path(args[args.index("--blend") + 1]).write_bytes(b"blend")

        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(studio, "command", return_value=["bpy", "--"]),
            patch("commit_world.studio.subprocess.run", side_effect=render),
        ):
            code, _, err = run(
                "u",
                "--themes",
                "harbor",
                "--night",
                "--blend",
                "--data",
                FIXTURE,
                "--out",
                folder,
                env={"GITHUB_TOKEN": "test"},
            )
            self.assertEqual(code, 0, err)
            self.assertNotIn("--night", calls[0])
            self.assertIn("--night", calls[1])
            self.assertCountEqual(
                os.listdir(folder),
                [name + ext for name in ("harbor", "harbor-night") for ext in (".png", ".blend", ".svg")],
            )
            for name in ("harbor", "harbor-night"):
                svg = ET.parse(Path(folder, name + ".svg")).getroot()
                self.assertEqual(svg.get("viewBox"), "0 0 1000 520")
                self.assertEqual(len(svg.findall('.//*[@data-kind="ferry"]')), 2)
                self.assertEqual(
                    len(svg.findall('.//{*}animate[@attributeName="d"]')), int(name.endswith("-night"))
                )
                self.assertIsNone(svg.find(".//{*}script"))
                href = svg.find("{*}image").get("{http://www.w3.org/1999/xlink}href")
                self.assertEqual(href, "data:image/webp;base64,d2VicA==")

    def test_quiet_calendar_has_no_beacon_and_short_channel_no_ferries(self):
        weeks = make_weeks(lambda i, d: 0, n=2)
        svg = studio.motion.render(weeks, camera(weeks), b"webp", night=True)
        self.assertNotIn('attributeName="d"', svg)
        self.assertNotIn('data-kind="ferry"', svg)
        self.assertIn("0 GitHub contributions", svg)

    def test_failure_keeps_existing_artwork(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(studio, "command", return_value=["bpy", "--"]),
            patch("commit_world.studio.subprocess.run", side_effect=CalledProcessError(1, "bpy")),
        ):
            path = Path(folder, "harbor.png")
            path.write_bytes(b"previous")
            result = run("u", "--themes", "harbor", "--data", FIXTURE, "--out", folder)
            self.assertEqual(result[0], 1)
            self.assertIn("could not render", result[2])
            self.assertEqual(path.read_bytes(), b"previous")
            self.assertEqual(os.listdir(folder), ["harbor.png"])

    def test_missing_blender(self):
        with (
            patch("importlib.util.find_spec", return_value=None),
            patch("shutil.which", return_value=None),
        ):
            with self.assertRaisesRegex(studio.RenderError, "requires Blender"):
                studio.command()

    def test_blend_requires_harbor(self):
        self.assertIn("--blend requires", run("u", "--themes", "farm", "--blend")[2])
