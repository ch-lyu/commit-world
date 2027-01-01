# Commit World

A year of GitHub contributions in miniature. [Add to your profile](#add-to-your-profile) · [中文](README.zh-CN.md)

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/harbor.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.svg">
  <img src="docs/gallery/harbor.svg" width="100%" alt="A lighthouse, two ferries and a school of fish in ch-lyu’s contribution harbor">
</picture>

**`harbor`** · [Day](docs/gallery/harbor.svg) · [Night](docs/gallery/harbor-night.svg) · [Still](docs/gallery/harbor.png)

Each column is a week, with Sunday at the back. A quiet day leaves open water. One contribution plants two trees. Busier days build taller houses. The lighthouse marks the first day with the highest count.

## Gallery

All 13 themes use the same [@ch-lyu](https://github.com/ch-lyu) calendar. Click a preview to play the animation, or choose **Night** for the after-dark version.

### Cities

| | |
| :---: | :---: |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/neon-night.webp"><img src="docs/thumbs/neon.webp" alt="Maglev trains and a rooftop shuttle"></picture>](docs/gallery/neon.svg)<br>[`neon`](docs/gallery/neon.svg) · [Night](docs/gallery/neon-night.svg)<br>Maglev trains and a rooftop shuttle | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/tokyo-night.webp"><img src="docs/thumbs/tokyo.webp" alt="Cherry petals above a brick railway arcade"></picture>](docs/gallery/tokyo.svg)<br>[`tokyo`](docs/gallery/tokyo.svg) · [Night](docs/gallery/tokyo-night.svg)<br>Cherry petals above a brick railway arcade |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/metropolis-night.webp"><img src="docs/thumbs/metropolis.webp" alt="Townhouses, towers and rush-hour traffic"></picture>](docs/gallery/metropolis.svg)<br>[`metropolis`](docs/gallery/metropolis.svg) · [Night](docs/gallery/metropolis-night.svg)<br>Townhouses, towers and rush-hour traffic | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/venice-night.webp"><img src="docs/thumbs/venice.webp" alt="Gondolas between terracotta palazzi"></picture>](docs/gallery/venice.svg)<br>[`venice`](docs/gallery/venice.svg) · [Night](docs/gallery/venice-night.svg)<br>Gondolas between terracotta palazzi |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/medieval-night.webp"><img src="docs/thumbs/medieval.webp" alt="Windmills and a hilltop castle"></picture>](docs/gallery/medieval.svg)<br>[`medieval`](docs/gallery/medieval.svg) · [Night](docs/gallery/medieval-night.svg)<br>Windmills and a hilltop castle | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/construction-night.webp"><img src="docs/thumbs/construction.webp" alt="Cranes over the newest blocks"></picture>](docs/gallery/construction.svg)<br>[`construction`](docs/gallery/construction.svg) · [Night](docs/gallery/construction-night.svg)<br>Cranes over the newest blocks |

### Through the seasons

| | |
| :---: | :---: |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/alpine-night.webp"><img src="docs/thumbs/alpine.webp" alt="A steam train crossing a mountain viaduct"></picture>](docs/gallery/alpine.svg)<br>[`alpine`](docs/gallery/alpine.svg) · [Night](docs/gallery/alpine-night.svg)<br>A steam train crossing a mountain viaduct | [<img src="docs/thumbs/floating-island.webp" alt="A waterfall spilling into the clouds">](docs/gallery/floating-island.svg)<br>[`floating-island`](docs/gallery/floating-island.svg)<br>A waterfall spilling into the clouds |
| [<img src="docs/thumbs/archipelago.webp" alt="A chain of twelve monthly islands">](docs/gallery/archipelago.svg)<br>[`archipelago`](docs/gallery/archipelago.svg)<br>A chain of twelve monthly islands | [<img src="docs/thumbs/farm.webp" alt="Crops ripening around a red barn">](docs/gallery/farm.svg)<br>[`farm`](docs/gallery/farm.svg)<br>Crops ripening around a red barn |
| [<img src="docs/thumbs/lowpoly.webp" alt="Faceted cliffs and a crystal base">](docs/gallery/lowpoly.svg)<br>[`lowpoly`](docs/gallery/lowpoly.svg)<br>Faceted cliffs and a crystal base | [<img src="docs/thumbs/voxel.webp" alt="Block forests and October pumpkins">](docs/gallery/voxel.svg)<br>[`voxel`](docs/gallery/voxel.svg)<br>Block forests and October pumpkins |

## Add to your profile

1. In your public `USER/USER` profile repository, copy [the workflow](examples/commit-world.yml) to `.github/workflows/commit-world.yml`.
2. Run **Actions → commit-world → Run workflow**. The example publishes Harbor and Neon to a dedicated `world` branch, then refreshes them daily. If that branch already holds other files, change `publish_branch` and the links below first.
3. Replace both occurrences of `USER` with your GitHub username and paste either line into your profile README.

```md
![My contribution harbor](https://raw.githubusercontent.com/USER/USER/world/harbor.svg)
![My city at night](https://raw.githubusercontent.com/USER/USER/world/neon-night.svg)
```

To show another theme, add its name to `themes` in the workflow, run it again and change the filename in your README. The built-in GitHub token is enough.

### Match the reader’s appearance settings

This version switches Harbor between day and night. Readers who prefer reduced motion get the corresponding PNG. Replace every `USER` with your username.

```html
<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor.png">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.svg">
  <img src="https://raw.githubusercontent.com/USER/USER/world/harbor.svg" width="100%" alt="My year of GitHub contributions">
</picture>
```

## Action options

| Input | Default | Effect |
| --- | --- | --- |
| `themes` | `all` | The 12 themes that run without Blender. Set `harbor,neon` for the example pair or `harbor` for the port alone. |
| `night` | `false` | Also write `-night.svg` for Harbor, Alpine and the six cities, plus `harbor-night.png` for Harbor. |
| `hemisphere` | `north` | Set `south` for summer in December. |
| `username` | Repository owner | Whose calendar to read. |
| `output-dir` | `commit-world` | Directory to publish. |
| `token` | `github.token` | Token for the GitHub API. |

## Render locally

For the cities and seasonal themes, use Python 3.9+ with the standard library.

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes neon,tokyo --night
```

For Harbor, install Blender 4.3+ with `blender` on your PATH, or run `python3 -m pip install bpy==5.1.2` under Python 3.13. The example Action installs Blender automatically.

```sh
python3 -m commit_world ch-lyu --public --themes harbor --night --blend
```

Cycles renders a transparent PNG on the CPU. The SVG embeds the same view as WebP and uses the Blender camera to position the ferries, fish and beacon. GitHub displays this animation as an image. Open the optional `.blend` files in `dist/` to edit the geometry and lighting.

For an offline demo, replace `--public` with `--data tests/fixtures/demo.json`. The public HTML calendar omits language stats. For the API, set `GITHUB_TOKEN` and omit `--public`. On GitHub Enterprise, also set `GITHUB_API_URL` and `GITHUB_GRAPHQL_URL`; GitHub Actions already provides both. `--public` reads `GITHUB_SERVER_URL` when that is set. Check dates and counts before sharing saved data, SVGs or Blender files.

<details>
<summary>Verify the render</summary>

Run `python3 -m unittest -v` for offline tests. For browser checks, install Pillow, Playwright and Chromium. These commands use the checked-in gallery.

```sh
python3 -m pip install pillow playwright
python3 -m playwright install chromium
python3 scripts/check_motion.py docs/gallery/*.svg
python3 scripts/check_motion.py --reduced-motion png docs/gallery/harbor*.svg
```

</details>

[MIT](LICENSE) · Adapted from [commit-diorama](https://github.com/chunxubioinfor/commit-diorama) by Chunxu Han. [Credits](NOTICE)
