# PCL-iOS

PCL 风格的 iOS Minecraft Java 启动器，**不需要 JIT**。

下载：[Releases](https://github.com/sss2443/PCL-iOS/releases/latest) 里的 `net.kdt.pojavlauncher-3.0-ios.ipa`（未签名，约 104 MB）

## 它是什么

基于 PojavLauncherTeam 归档的原版 `PojavLauncher_iOS`（v3.0，非 AngelAura / Amethyst 分支），加一个 `-Xint` 补丁：

- 检测不到 JIT 时，JVM 自动加 `-Xint`，走解释器模式，不会因 W^X 拒绝执行而崩溃
- 默认打开「跳过等待 JIT」，启动前不再弹 JIT 等待弹窗、不再卡住
- 桌面名称显示为 `PCL`

## 运行时

上游 `nightly.link` 的 JRE 产物已经全部 404，因此构建时从官方 **v2.2 Deepslate IPA** 里提取 `java-8-openjdk` 与 `java-17-openjdk`（含 `rt.jar` / `lib/modules` / `libjvm.dylib`），不提供 Java 21。

## 已知限制

- 解释器模式性能很低：1.8.9 / 1.12.2 可玩，1.18+ 会非常卡甚至进不去
- 不能装大型模组、光影
- 界面是 Pojav 的，不是 PCL2 的 Windows 界面
- 需要自备正版账号才能联机；离线模式只可单机 / 离线服
- 未签名 IPA，侧载工具会重签；应用本身用 `net.kdt.pojavlauncher` 包名

## 安装

- **TrollStore**：直接导入 IPA，永久签名
- **SideStore / AltStore**：导入 IPA，7 天重签

## 构建流程

每次 push 到 `main`，GitHub Actions（macOS）会：

1. 拉取上游 PojavLauncher_iOS 源码
2. 执行 `patch/apply_nojit.py`（加 `-Xint`、打开跳过 JIT、改名为 PCL、去掉失效的 java-21）
3. 从 v2.2 官方 IPA 提取 JRE 8/17
4. `make package PLATFORM=2` 产出未签名 IPA
5. 校验 `libjvm.dylib` 存在后上传 artifact 与 Release

## 目录

- `patch/apply_nojit.py` — 唯一的源码改动入口
- `.github/workflows/build.yml` — 构建流水线

## 声明

本项目不含任何 Mojang 的游戏文件、资源或账号数据，仅提供启动器。请使用自己拥有的正版账号。
