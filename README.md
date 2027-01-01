# Commit World

Turn your GitHub contribution calendar into an animated landscape for your profile. A single SVG runs in a README, with no JavaScript, web fonts or external assets.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/alpine-night.svg">
  <img width="100%" src="docs/gallery/alpine.svg" alt="A steam train crosses a lake below a village built from ch-lyu’s GitHub contributions.">
</picture>

[Daylight](docs/gallery/alpine.svg) · [Northern lights](docs/gallery/alpine-night.svg) · [中文使用说明](README.zh-CN.md)

**Alpine Express** follows the weeks from left to right. Sunday is at the back of each column. Every tile represents a day, including days off. Active days grow small trees, tall trees, cottages or lodges according to their contribution count. The clock tower marks the first day with the highest count. The three waterfalls divide the calendar into four stretches of roughly equal length.

The preview is a snapshot of [@ch-lyu](https://github.com/ch-lyu)'s public calendar. GitHub counts several kinds of contributions, including commits, pull requests, issues and reviews.

## Try your own calendar

Python 3.9+ with the standard library is enough. Replace `ch-lyu` with your username.

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes alpine --night
```

Open `dist/alpine.svg` or `dist/alpine-night.svg` in your browser. Open the SVG directly to see the date and count when hovering over a tile.

- `--public` reads GitHub's public calendar HTML without credentials. This mode omits repository languages and can break if GitHub changes the markup.
- For GitHub's API, omit `--public` and set `GITHUB_TOKEN`. The Action uses the built-in token. GitHub determines which contributions are visible to that token.
- To save a calendar locally, append `--save-data me.json`. Use `--data me.json` instead of `--public` to render again offline. The SVG includes each date and count, so inspect it before publishing.

## Update a profile every day

1. Copy [the example workflow](examples/commit-world.yml) into `.github/workflows/commit-world.yml` in your profile repository (`USERNAME/USERNAME`).
2. Open **Actions → commit-world → Run workflow**. The workflow publishes SVGs on a dedicated `world` branch and refreshes them daily. Use a new branch name if you already use `world` for other files.
3. Replace both occurrences of `USERNAME` in each URL below and paste the block into your profile README.

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USERNAME/USERNAME/world/alpine-night.svg">
  <img width="100%" alt="My GitHub contributions in the Alps" src="https://raw.githubusercontent.com/USERNAME/USERNAME/world/alpine.svg">
</picture>
```

The [Action](action.yml) only writes files. The publication step in the example needs `contents: write`. For a fixed version, replace `@main` in the example with a reviewed commit SHA.

## Choose a theme

| Themes | Night version | Seasons |
| --- | --- | --- |
| `alpine` | Yes | Yes |
| `metropolis`, `venice`, `medieval`, `construction`, `tokyo` | Yes | No |
| `floating-island`, `farm`, `lowpoly`, `archipelago`, `voxel` | No | Yes |

| Action input | Default | Purpose |
| --- | --- | --- |
| `username` | Repository owner | GitHub login |
| `themes` | `all` | Comma-separated names, e.g. `alpine,tokyo` |
| `night` | `false` | Also write `<theme>-night.svg` where supported |
| `hemisphere` | `north` | Set to `south` for summer in December |
| `output-dir` | `commit-world` | Output folder. The CLI uses `--out` and defaults to `dist`. |
| `token` | `github.token` | Token for GitHub's GraphQL and REST APIs |

## Development

```sh
python3 -m unittest -v
python3 -m commit_world demo --data tests/fixtures/demo.json --themes all --night
```

[Alpine](commit_world/themes/alpine) uses layered vector scenery, reusable SVG symbols and native SMIL animation. Each date seeds its own details. Python generates the SVG once, then the browser renders every frame. Check the demo output after changing artwork and run `python3 -m tests.update_snapshots` to record intentional changes.

## Credits

Commit World adapts [commit-diorama 1.2.0](https://github.com/chunxubioinfor/commit-diorama/tree/b8e730251203ab06bbf6df994c11b2df53644cbf) by Chunxu Han. It retains the original ten themes and adds Alpine Express, public calendar import and small-screen typography for Alpine. See [NOTICE](NOTICE) and the [MIT license](LICENSE).
