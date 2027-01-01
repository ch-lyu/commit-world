# Commit World

把一年的 GitHub 贡献日历变成微缩景观。[放到个人主页](#放到个人主页) · [English](README.md)

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/harbor.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.svg">
  <img src="docs/gallery/harbor.svg" width="100%" alt="由 ch-lyu 的贡献日历生成的港湾，灯塔下有渡轮，水面下有鱼群">
</picture>

**`harbor`** · [白天](docs/gallery/harbor.svg) · [夜晚](docs/gallery/harbor-night.svg) · [静态图](docs/gallery/harbor.png)

每列是一周，最靠后的一格是周日。没有贡献的日子留作水面，一次贡献种两棵树，再多就盖房子。贡献越多，房子越高。灯塔标记贡献最多的那天，并列时取最早的一天。

## 画廊

13 个主题都使用 [@ch-lyu](https://github.com/ch-lyu) 的同一份公开日历。点缩略图看动画，点「夜景」看夜间版本。

### 城市

| | |
| :---: | :---: |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/neon-night.webp"><img src="docs/thumbs/neon.webp" alt="双向磁悬浮与空中穿梭艇"></picture>](docs/gallery/neon.svg)<br>[`neon`](docs/gallery/neon.svg) · [夜景](docs/gallery/neon-night.svg)<br>双向磁悬浮与空中穿梭艇 | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/tokyo-night.webp"><img src="docs/thumbs/tokyo.webp" alt="樱花街巷下的砖拱地铁"></picture>](docs/gallery/tokyo.svg)<br>[`tokyo`](docs/gallery/tokyo.svg) · [夜景](docs/gallery/tokyo-night.svg)<br>樱花街巷下的砖拱地铁 |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/metropolis-night.webp"><img src="docs/thumbs/metropolis.webp" alt="住宅、摩天楼与街头车流"></picture>](docs/gallery/metropolis.svg)<br>[`metropolis`](docs/gallery/metropolis.svg) · [夜景](docs/gallery/metropolis-night.svg)<br>住宅、摩天楼与街头车流 | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/venice-night.webp"><img src="docs/thumbs/venice.webp" alt="贡多拉穿过水巷和红顶宅邸"></picture>](docs/gallery/venice.svg)<br>[`venice`](docs/gallery/venice.svg) · [夜景](docs/gallery/venice-night.svg)<br>贡多拉穿过水巷和红顶宅邸 |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/medieval-night.webp"><img src="docs/thumbs/medieval.webp" alt="风车、集市和城堡"></picture>](docs/gallery/medieval.svg)<br>[`medieval`](docs/gallery/medieval.svg) · [夜景](docs/gallery/medieval-night.svg)<br>风车、集市和城堡 | [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/construction-night.webp"><img src="docs/thumbs/construction.webp" alt="最近几周的工地和塔吊"></picture>](docs/gallery/construction.svg)<br>[`construction`](docs/gallery/construction.svg) · [夜景](docs/gallery/construction-night.svg)<br>最近几周的工地和塔吊 |

### 四季

| | |
| :---: | :---: |
| [<picture><source media="(prefers-color-scheme: dark)" srcset="docs/thumbs/alpine-night.webp"><img src="docs/thumbs/alpine.webp" alt="蒸汽火车驶过雪山高架桥"></picture>](docs/gallery/alpine.svg)<br>[`alpine`](docs/gallery/alpine.svg) · [夜景](docs/gallery/alpine-night.svg)<br>蒸汽火车驶过雪山高架桥 | [<img src="docs/thumbs/floating-island.webp" alt="瀑布从浮岛落入云海">](docs/gallery/floating-island.svg)<br>[`floating-island`](docs/gallery/floating-island.svg)<br>瀑布从浮岛落入云海 |
| [<img src="docs/thumbs/archipelago.webp" alt="十二个月，十二座小岛">](docs/gallery/archipelago.svg)<br>[`archipelago`](docs/gallery/archipelago.svg)<br>十二个月，十二座小岛 | [<img src="docs/thumbs/farm.webp" alt="谷仓、麦田和牧场">](docs/gallery/farm.svg)<br>[`farm`](docs/gallery/farm.svg)<br>谷仓、麦田和牧场 |
| [<img src="docs/thumbs/lowpoly.webp" alt="多面岩壁和水晶底座">](docs/gallery/lowpoly.svg)<br>[`lowpoly`](docs/gallery/lowpoly.svg)<br>多面岩壁和水晶底座 | [<img src="docs/thumbs/voxel.webp" alt="方块森林和十月的南瓜">](docs/gallery/voxel.svg)<br>[`voxel`](docs/gallery/voxel.svg)<br>方块森林和十月的南瓜 |

## 放到个人主页

1. 打开个人主页的公开仓库 `用户名/用户名`，把[示例工作流](examples/commit-world.yml)复制到 `.github/workflows/commit-world.yml`。
2. 在 **Actions → commit-world → Run workflow** 手动运行一次。示例会把港湾和霓虹城的日夜图发布到专用的 `world` 分支，之后每天更新。如果该分支已有其他文件，请先修改工作流的 `publish_branch` 和下方链接中的分支名。
3. 任选一行，把两处 `USER` 都换成你的 GitHub 用户名，粘贴到个人主页 README。

```md
![我的贡献港湾](https://raw.githubusercontent.com/USER/USER/world/harbor.svg)
![霓虹城夜景](https://raw.githubusercontent.com/USER/USER/world/neon-night.svg)
```

想换主题，把上方画廊里的名字加入工作流的 `themes`，用英文逗号隔开。重新运行后，把图片链接末尾的文件名换成对应主题即可。工作流使用 GitHub 内置令牌。

### 根据系统设置切换图片

把下面所有的 `USER` 换成你的用户名。浏览器会根据读者的明暗偏好切换港湾日夜景。开启「减少动态效果」时，会显示对应的静态 PNG。

```html
<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor.png">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.svg">
  <img src="https://raw.githubusercontent.com/USER/USER/world/harbor.svg" width="100%" alt="我的 GitHub 贡献港湾">
</picture>
```

## 工作流参数

| 参数 | 默认值 | 用途 |
| --- | --- | --- |
| `themes` | `all` | 生成无需 Blender 的 12 个主题。示例选用 `harbor,neon`，只要港湾可填 `harbor`。 |
| `night` | `false` | 设为 `true` 时，港湾、高山和六个城市主题会额外生成 `-night.svg`，港湾还会生成 `harbor-night.png`。 |
| `hemisphere` | `north` | 改为 `south` 后，十二月是夏季。 |
| `username` | 仓库所有者 | 使用谁的贡献日历。 |
| `output-dir` | `commit-world` | 图片输出目录。 |
| `token` | `github.token` | 读取 GitHub API 的令牌。 |

## 本地渲染

城市和四季主题只需要 Python 3.9 及以上版本的标准库。

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes neon,tokyo --night
```

渲染港湾时，请安装 Blender 4.3 或更高版本，确保命令行能找到 `blender`。也可在 Python 3.13 环境中执行 `python3 -m pip install bpy==5.1.2`。示例工作流会自动安装 Blender。

```sh
python3 -m commit_world ch-lyu --public --themes harbor --night --blend
```

Cycles 在 CPU 上渲染透明 PNG。同一视角的 WebP 内嵌在 SVG 中，渡轮、鱼群和灯光按 Blender 相机的投影运动。GitHub 主页直接播放这张图。加上 `--blend` 后，可在 Blender 中打开 `dist/` 里的模型，调整建筑和灯光。

离线试用时，把 `--public` 换成 `--data tests/fixtures/demo.json`。公开网页不提供语言统计。要使用 API，请设置环境变量 `GITHUB_TOKEN` 并去掉 `--public`。在 GitHub Enterprise 上还要设置 `GITHUB_API_URL` 和 `GITHUB_GRAPHQL_URL`；GitHub Actions 会自动提供这两个变量。`--public` 在设置了 `GITHUB_SERVER_URL` 时会改读对应站点。分享日历、SVG 或模型前，请检查其中的日期和贡献数是否适合公开。

运行 `python3 -m unittest -v` 做离线测试。[浏览器验证步骤](README.md#render-locally)会比较桌面和手机宽度下的动画帧。

[MIT 许可证](LICENSE) · 基于 Chunxu Han 的 [commit-diorama](https://github.com/chunxubioinfor/commit-diorama) 改编。[来源说明](NOTICE)
