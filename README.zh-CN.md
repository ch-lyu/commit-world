# Commit World

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/gallery/harbor-night.png">
  <img width="100%" src="docs/gallery/harbor.png" alt="由 ch-lyu 的 GitHub 贡献日历生成的港湾模型">
</picture>

[白天](docs/gallery/harbor.png) · [夜晚](docs/gallery/harbor-night.png) · [English](README.md)

这座港湾由 [@ch-lyu](https://github.com/ch-lyu) 的公开贡献日历生成。从左到右是每一周，每列最后方是周日。空白日留作水面，一次贡献种两棵树，再多就盖房子。贡献越多，楼层越高。灯塔标记贡献最多的一天，并列时取最早的一天。

## 放在 GitHub 个人主页

1. 把[示例工作流](examples/commit-world.yml)复制到个人主页仓库 `用户名/用户名` 的 `.github/workflows/commit-world.yml`。
2. 打开 **Actions → commit-world → Run workflow**，手动运行一次。之后每天用 GitHub 内置令牌生成两张透明 PNG，发布到专用的 `world` 分支。如果这个分支已有其他文件，请先修改工作流和下面链接里的分支名。
3. 把以下代码中的所有 `USER` 替换为用户名，粘贴到主页 README。

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/USER/USER/world/harbor-night.png">
  <img width="100%" src="https://raw.githubusercontent.com/USER/USER/world/harbor.png" alt="我的 GitHub 贡献日历">
</picture>
```

Blender Cycles 在后台渲染。读者打开主页时，浏览器会根据明暗模式选择图片。主页里不能直接旋转模型。

## 本地渲染

安装 Blender 4.3 或更高版本，确保命令行能找到 `blender`。也可以用 Python 3.13 执行 `python3 -m pip install bpy==5.1.2`。使用 CPU 即可。

```sh
git clone https://github.com/ch-lyu/commit-world.git
cd commit-world
python3 -m commit_world ch-lyu --public --themes harbor --night --blend
```

文件保存在 `dist/`。去掉 `--blend` 只输出图片。模型中每个活跃日的物体都以日期和贡献数命名，可在 Blender 中单独调整。

- `--public` 读取公开网页，无需令牌，无法获取语言统计。GitHub 更改页面结构后，解析器可能需要更新。
- 使用官方 API 时，设置环境变量 `GITHUB_TOKEN` 并去掉 `--public`。公开模型或数据文件前，请检查可以分享的范围。
- 用 `--save-data me.json` 保存日历，再用 `--data me.json` 离线生成。仓库也附有 `tests/fixtures/demo.json`。
- 原有 [11 个 SVG 动画主题](README.md#local-render)仍可使用，不依赖 Blender。`--themes all` 仅生成 SVG，港湾需要指定 `--themes harbor`。

[MIT 许可证](LICENSE) · 基于 Chunxu Han 的 [commit-diorama](https://github.com/chunxubioinfor/commit-diorama) 改编。[来源说明](NOTICE)
