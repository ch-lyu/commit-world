"""Exercise the CLI/Blender boundary without requiring Blender on the test host."""

import json
import os
from pathlib import Path
from subprocess import CalledProcessError
import tempfile
import unittest
from unittest.mock import patch

from commit_world import studio
from .helpers import FIXTURE, demo
from .test_cli import run


class Harbor(unittest.TestCase):
    def test_day_night_assets_are_isolated_from_profile_token(self):
        weeks, _ = demo()
        calls = []

        def render(args, env, check):
            calls.append(args)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertTrue(check)
            self.assertEqual(json.loads(Path(args[2]).read_text()), {"weeks": weeks})
            Path(args[3]).write_bytes(b"png")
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
                ["harbor.png", "harbor.blend", "harbor-night.png", "harbor-night.blend"],
            )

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
