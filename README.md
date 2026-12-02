# PCL-iOS

PCL 风格的 iOS Minecraft Java 启动器，**不需要 JIT**。

## 它是什么

基于 PojavLauncherTeam 归档的原版 `PojavLauncher_iOS`（v3.0，非 AngelAura/Amethyst 分支），加上一个补丁：

- 检测不到 JIT 时，JVM 自动加 `-Xint`，走解释器模式，不会因 W^X 拒绝执行而崩溃
- 默认打开「跳过等待 JIT」，启动前不再弹 JIT 等待弹窗、不再卡住
- 桌面名称显示为 `PCL`

## 已知限制

- 解释器模式性能很低：1.8.9 / 1.12.2 可玩，1.18+ 会非常卡甚至进不去
- 不能装大型模组、光影
- 仍是 Pojav 的界面，不是 PCL 的 Windows 界面（PCL2 的 UI 是 Windows 专属）
- 需要自备正版账号才能联机；离线模式只可单机/离线服

## 自己构建 / 下载

每次 push 到 `main`，GitHub Actions 会在 macOS runner 上自动：

1. 拉取上游 PojavLauncher_iOS 源码
2. 应用 `patch/apply_nojit.py`
3. `make package PLATFORM=2` 产出未签名 IPA
4. 上传到 Actions artifact 和 Release

下载后用它侧载：

- **TrollStore**（推荐，免签名、可长期使用）
- **SideStore / AltStore**（需要 7 天重签）

## 目录

- `patch/apply_nojit.py` — 无 JIT 补丁，唯一的源码改动入口
- `.github/workflows/build.yml` — 构建流水线

## 声明

本项目不含任何 Mojang 的游戏文件、资源或账号数据，仅提供启动器。请使用自己拥有的正版账号。
