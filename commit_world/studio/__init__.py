"""Bridge between the dependency-free CLI and a headless Blender process."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from . import motion


class RenderError(Exception):
    pass


def command():
    script = str(Path(__file__).with_name("harbor.py").resolve())
    if importlib.util.find_spec("bpy"):
        return [sys.executable, script, "--"]
    blender = shutil.which("blender")
    if not blender:
        raise RenderError("harbor requires Blender 4.3+ on PATH or the bpy package (see README)")
    return [
        blender,
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        script,
        "--",
    ]


def render(weeks, directory, night=False, blend=False):
    """Render to a temporary location. Do not publish partial images after a failure."""
    directory = Path(directory).resolve()
    runner = command()
    env = os.environ.copy()
    env.pop("GITHUB_TOKEN", None)
    with tempfile.TemporaryDirectory(dir=directory) as folder:
        calendar = Path(folder) / "calendar.json"
        calendar.write_text(json.dumps({"weeks": weeks}), encoding="utf-8")
        files = []
        for name in (["harbor", "harbor-night"] if night else ["harbor"]):
            png = calendar.with_name(name + ".png")
            args = runner + [str(calendar), str(png)]
            if name.endswith("-night"):
                args.append("--night")
            files.append(png)
            if blend:
                scene = png.with_suffix(".blend")
                args.extend(["--blend", str(scene)])
                files.append(scene)
            try:
                subprocess.run(args, env=env, check=True)
                camera = json.loads(png.with_suffix(".camera.json").read_text(encoding="utf-8"))
                webp = png.with_suffix(".webp").read_bytes()
                if not webp:
                    raise RenderError("Blender did not write a WebP image")
                svg = png.with_suffix(".svg")
                svg.write_text(motion.render(weeks, camera, webp, name.endswith("-night")), encoding="utf-8")
                files.append(svg)
            except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
                raise RenderError(
                    f"could not render {name}. Check the Blender output above. {exc}"
                ) from exc
        if any(not f.is_file() or not f.stat().st_size for f in files):
            raise RenderError("Blender did not write all requested files")
        for file in files:
            path = file.replace(directory / file.name)
            print("wrote", path)
