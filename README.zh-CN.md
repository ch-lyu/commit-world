# Commit World

把你的 GitHub 贡献日历画成一座四季变换的山间村落。下图来自 [@ch-lyu](https://github.com/ch-lyu) 的公开日历，深色模式下会自动切换到极光夜景。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/alpine-night.svg">
  <img width="100%" src="docs/gallery/alpine.svg" alt="山间列车驶过湖上拱桥，岸边的树木和小屋代表每天的 GitHub 贡献。">
</picture>

[白天](docs/gallery/alpine.svg) · [夜晚](docs/gallery/alpine-night.svg) · [English](README.md)

**怎么看这张图？** 从左到右是每一周，每列最后方是周日，最前方是周六。每格对应一天。没有贡献时保留草地或积雪，有贡献的日期按贡献数分成四档，依次长出小树、大树、木屋和楼房。钟楼代表贡献最多的一天，并列时取最早的一天。三条瀑布把日历分成大致等长的四段。GitHub 的贡献数包括提交、议题、拉取请求、代码审查等活动。

## 本地生成

需要 Python 3.9 或更高版本，无须安装第三方依赖。将下面的 `ch-lyu` 换成你的 GitHub 用户名。

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes alpine --night
```

用浏览器打开 `dist/alpine.svg` 或 `dist/alpine-night.svg`。直接打开 SVG 文件时，鼠标悬停在地块上可以查看日期和贡献数。

- `--public` 读取公开日历，无须令牌，不包含仓库语言统计。GitHub 更改网页结构时可能需要更新解析器。
- 使用官方 API 时，设置环境变量 `GITHUB_TOKEN` 并去掉 `--public`。可见范围取决于 GitHub 和令牌的权限。生成的 SVG 包含每天的日期和贡献数，公开前请确认这些数据可以分享。
- 加上 `--save-data me.json` 可以保存数据。下次把 `--public` 改成 `--data me.json` 就能离线生成。
- `--hemisphere south` 切换到南半球季节。`--themes all --night` 会生成全部 11 个主题和其中 6 个主题的夜景，共 17 张图。完整列表见[主题与参数](README.md#choose-a-theme)。

## 在个人主页每日更新

1. 把[工作流示例](examples/commit-world.yml)复制到个人主页仓库 `用户名/用户名` 的 `.github/workflows/commit-world.yml`。
2. 在 **Actions → commit-world → Run workflow** 手动运行一次，之后每天自动更新。示例使用 GitHub 内置令牌，不需要新建密钥。发布步骤会更新专用的 `world` 分支。如果已有同名分支保存其他内容，请先更换示例中的分支名。
3. 将下面链接中的所有 `USERNAME` 替换为用户名，并复制到个人主页 README。

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USERNAME/USERNAME/world/alpine-night.svg">
  <img width="100%" alt="我的 GitHub 贡献日历" src="https://raw.githubusercontent.com/USERNAME/USERNAME/world/alpine.svg">
</picture>
```

## 渲染与来源

Python 负责生成一份独立的 SVG。浏览器逐帧绘制列车、瀑布、云层和灯光。山地主题通过复用矢量图形控制体积，图中不含 JavaScript，也不依赖外部字体或图片。运行 `python3 -m unittest -v` 可离线检查渲染和数据处理。

本项目基于 Chunxu Han 的 [commit-diorama](https://github.com/chunxubioinfor/commit-diorama) 改编，保留原有十个主题，新增山地列车昼夜场景、窄屏排版和公开日历导入。详见 [NOTICE](NOTICE) 和 [MIT 许可证](LICENSE)。
