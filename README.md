# Commit World

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.png">
  <img width="100%" src="docs/gallery/harbor.png" alt="A scale model of ch-lyu’s contribution calendar, with terracotta roofs and a lighthouse.">
</picture>

[Day](docs/gallery/harbor.png) · [Night](docs/gallery/harbor-night.png) · [中文](README.zh-CN.md)

A year of GitHub contributions, rendered in Blender. Weeks run left to right, with Sunday at the back. A quiet day leaves open water. One contribution plants a pair of trees. Busier days add houses, with more floors as the count rises. The lighthouse marks the first day with the highest count.

## On your profile

Copy [commit-world.yml](examples/commit-world.yml) to `.github/workflows/commit-world.yml` in your profile repository. Run **Actions → commit-world → Run workflow** once. It renders both images daily with the built-in GitHub token and publishes them to a dedicated `world` branch. If that branch already holds other files, change the branch name in the workflow and links first.

Paste this into your profile README and replace `USER` throughout.

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.png">
  <img width="100%" src="https://raw.githubusercontent.com/USER/USER/world/harbor.png" alt="My GitHub contribution calendar">
</picture>
```

Cycles renders two transparent PNGs offline. GitHub displays the matching image for the reader’s color scheme. The 3D scene stays editable in Blender.

## Local render

Install Blender 4.3+ with `blender` on your PATH, or use Python 3.13 with `python3 -m pip install bpy==5.1.2`. The official Blender build includes OpenImageDenoise. Rendering works on a CPU.

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes harbor --night --blend
```

Open the files in `dist/`. Omit `--blend` to skip the editable scenes. For an offline demo, replace `--public` with `--data tests/fixtures/demo.json`.

<details>
<summary>Other themes and options</summary>

The 11 SVG themes use Python 3.9+ and the standard library. They animate inside a README. Choose a comma-separated list with `--themes` or the Action’s `themes` input. The default `all` selects the SVG set. Request `harbor` explicitly for Blender.

| Themes | Night | Seasons |
| --- | --- | --- |
| `harbor` (PNG) | Yes | No |
| [`alpine`](docs/gallery/alpine.svg) | [Yes](docs/gallery/alpine-night.svg) | Yes |
| `metropolis`, `venice`, `medieval`, `construction`, `tokyo` | Yes | No |
| `floating-island`, `farm`, `lowpoly`, `archipelago`, `voxel` | No | Yes |

Use `--night` for both versions and `--hemisphere south` for summer in December. The Action accepts `username`, `themes`, `night`, `hemisphere`, `token` and `output-dir`. See [action.yml](action.yml) for defaults. The example workflow uses Ubuntu and installs Blender only when requested. You can pin `@main` to a reviewed commit SHA.

`--public` reads GitHub’s public calendar HTML. It omits repository languages and depends on GitHub’s markup. To use the API instead, set `GITHUB_TOKEN` and omit `--public`. Use `--save-data me.json` to cache the calendar. Check visibility before sharing data, SVGs or Blender files, which can contain daily counts and dates.

Run `python3 -m unittest -v` for offline tests.

</details>

[MIT](LICENSE) · Based on [commit-diorama](https://github.com/chunxubioinfor/commit-diorama) by Chunxu Han. [Credits](NOTICE)
