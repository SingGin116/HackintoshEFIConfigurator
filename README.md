# Hackintosh EFI Configurator

<p align="center"><img src="Image/logo-256.png" alt="HEC Logo" width="128"></p>

纯 Python 标准库实现的黑苹果 EFI 配置 Web 工具，零第三方依赖，浏览器即界面。

## ✨ 功能

| 模块 | 说明 |
|------|------|
| 🧙 平台向导 | 选择硬件平台，自动匹配 SMBIOS / Boot Args / Drivers（13 套预设覆盖全代际） |
| 📁 EFI 结构 | 可视化创建和浏览 EFI 分区目录结构 |
| 🔧 OpenCore | 从 GitHub 下载、安装 OpenCore .efi 引导文件 |
| 📦 Kext | 搜索、下载、部署内核扩展（含 GitHub 直链加速） |
| 📋 ACPI / SSDT | 预编译 SSDT 下载与管理（优先使用 OC Release 本地副本） |
| 🔌 Drivers | 一键应用 OC 驱动配置 |
| 🖥️ SMBIOS | 机型信息配置与序列号生成 |
| 🚀 Boot Args | 引导参数管理与快速切换 |
| 💿 macOS 镜像 | 在线下载 macOS Recovery 镜像（含 macOS Tahoe 26，断点续传 + 冷却机制） |
| ✏️ EFI 编辑器 | 类 OCAT 风格的 plist 编辑器（独立页面，支持外部文件夹） |
| 📂 项目管理 | 多 EFI 配置项目创建 / 切换 / 克隆 / 重命名 / 删除 |
| 💾 备份 / 恢复 | 一键打包 EFI + Kexts + ACPI 为 ZIP 备份，支持恢复前自动快照 |
| ✅ 配置校验 | 检查必装 Kext / ACPI / SMBIOS / UEFI Drivers / boot-args 合规性 |
| 📤 导出 / 📥 导入 | EFI 配置导出为 ZIP 分享 / base64 上传导入 |
| 🔍 硬件检测 | 自动识别 CPU / GPU / 网卡 / 声卡，推荐 Kext 与 SSDT |
| ⚙️ TUI 设置面板 | 终端全屏设置面板 (`--settings`)，调整 GitHub 加速 / 端口 / 路径 |
| 💿 EFI 挂载助手 | 跨平台 EFI 分区挂载 / 卸载（Windows diskpart + ACL 授权） |
| 📂 EFI 文件浏览器 | 内置文件管理器，浏览 / 编辑 / 上传 / 下载 / 删除 EFI 分区文件 |
| 🎨 GPU 属性生成器 | Intel 核显 + 独立显卡 DeviceProperties 一键生成 |
| 🔒 配置脱敏 | 自动替换 Serial / MLB / UUID / ROM 及 NVRAM 敏感变量 |
| 📊 Config Diff | 对比两个备份 ZIP 的 config.plist，递归差异高亮 |
| 🔄 Kext 更新检查 | 读取 Info.plist 版本号对比 GitHub Releases 最新版 |
| 🚀 快速启动向导 | 5 步串联：硬件检测→平台选择→OC 下载→Kext/SSDT 下载→应用配置 |
| 💻 CLI 终端 | 交互式命令行 REPL（`hec(project)>`），支持命令别名 + 系统命令 |
| 📋 日志 | 实时操作日志 + SSE 推送 |
| 🌟 鸣谢 | 贡献者列表 |

## 🚀 快速开始

### 一键安装（推荐）

脚本只下载**源文件**，不会预置 `HackintoshEFI/` 工作目录——首次启动时会按当前路径自动创建。GitHub 与 CNB 两端内容一致，任选其一即可；不指定源时会自动探测可用的一端。

**Windows（PowerShell）**

```powershell
# GitHub
irm https://raw.githubusercontent.com/SingGin116/HackintoshEFIConfigurator/main/install.ps1 | iex

# CNB
irm https://cnb.cool/Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator/-/git/raw/main/install.ps1 | iex
```

**macOS / Linux（Bash）**

```bash
# GitHub
curl -fsSL https://raw.githubusercontent.com/SingGin116/HackintoshEFIConfigurator/main/install.sh | bash

# CNB
curl -fsSL https://cnb.cool/Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator/-/git/raw/main/install.sh | bash
```

默认安装到当前目录的 `HackintoshEFIConfigurator/`，需要 Python 3.8+（仅标准库）。

| 需求 | 写法 |
|------|------|
| 指定源 / 目录（PowerShell） | `$env:HEC_SOURCE='github'; $env:HEC_DIR="$HOME\HEC"; irm .../install.ps1 \| iex` |
| 指定源 / 目录（Bash） | `curl -fsSL .../install.sh \| bash -s -- --source=cnb --dir=~/HEC` |
| 指定脚本块参数（PowerShell） | `& { $(irm .../install.ps1) } -Source cnb -Dir "$HOME\HEC"` |
| 安装后直接启动 | PowerShell `-Launch` / Bash `--launch` |
| 升级 | 重新运行同一条命令，只覆盖同名源文件，保留已有 `HackintoshEFI/` 和自定义文件 |

脚本优先下载 `v2.0` Release 包并用 Python 标准库解压（剥掉外层目录、排除工作目录与 `.git`/缓存）；若发布包不可用，自动改为逐文件从仓库 raw 下载。可用 `--ref` / `-Ref`、`--tag` / `-Tag` 指定分支与 Release 标签。

### 系统要求

- **Python** ≥ 3.8（仅标准库，无需安装任何第三方包）
- **操作系统**：Windows 10+ / macOS 10.15+ / Linux

### 启动方式

**Windows — 双击启动**

```
双击 hackintosh_efi_configurator.bat
```

**macOS — 双击启动**

```bash
# 首次使用需要赋予执行权限
chmod +x hackintosh_efi_configurator.command

# 之后双击即可
双击 hackintosh_efi_configurator.command
```

**命令行启动**

```bash
cd /path/to/project
python hackintosh_efi_configurator.py

# 指定端口
python hackintosh_efi_configurator.py --port 9999

# 不自动打开浏览器
python hackintosh_efi_configurator.py --no-browser

# TUI 设置面板 (终端全屏)
python hackintosh_efi_configurator.py --settings

# CLI 交互式终端
python hackintosh_efi_configurator.py --cli

# 查看帮助
python hackintosh_efi_configurator.py --help
```

启动后浏览器会自动打开，默认访问 `http://localhost:8888`。如端口被占用会自动递增寻找可用端口。

## 📁 目录结构

```
HackintoshEFI/          # 工具自动生成的工作目录
├── EFI/                # EFI 分区根
│   ├── OC/             # OpenCore 引导
│   │   ├── Kexts/      # 内核扩展
│   │   ├── ACPI/       # SSDT 文件
│   │   ├── Drivers/    # .efi 驱动
│   │   ├── Tools/      # OC 工具
│   │   └── config.plist
│   └── BOOT/
├── KextCache/          # Kext 缓存
├── SSDT/               # ACPI 缓存
├── DriversCache/       # 驱动缓存
├── Backups/            # 备份 ZIP 存放
└── macOS/              # macOS Recovery 镜像
```

## ⚙️ TUI 设置面板

纯终端操作，无需浏览器（`python hackintosh_efi_configurator.py --settings`）：

| 设置项 | 说明 |
|--------|------|
| GitHub 加速节点 | 切换 gh.llkk.cc / ghproxy.net / 直连 |
| 下载保存路径 | 自定义 EFI / Kext / macOS 镜像存放目录 |
| 启动端口 | 设置 Web 服务默认端口 |
| 自动打开浏览器 | 开/关 |

**操作方式**：`↑↓` 选择项目、`← →` 修改值、`Enter` 编辑文本、`Q/Esc` 保存退出、`R` 恢复默认。

> **WSL 用户注意**：TUI 面板已适配 WSL 终端，方向键全局 raw 模式管理，消除 cooked 模式间隙导致的乱码问题。

所有设置保存到 `HackintoshEFI/settings.json`，下次启动自动生效。

## 💻 CLI 交互式终端

无参数启动即进入交互式终端（`hec(project)>`），也可以用 `--cli` 显式指定：

```bash
python hackintosh_efi_configurator.py
# 或
python hackintosh_efi_configurator.py --cli
```

| 命令 | 别名 | 说明 |
|------|------|------|
| `list-platforms` | `lp` | 列出所有平台预设 |
| `apply-platform --platform <key>` | `use` | 应用平台预设 |
| `health-check` | `hc` | 运行健康检查 |
| `sanitize --output <path>` | — | 生成脱敏 config |
| `status` | `st` | 显示当前状态 |
| `list-kexts` | `lk` | 列出已安装 Kext |
| `check-updates` | `cu` | 检查 Kext 更新 |
| `list-disks` | `ld` | 列出磁盘和 EFI 分区 |
| `mount-efi --device <path>` | — | 挂载 EFI 分区 |
| `unmount-efi --mount-point <path>` | — | 卸载 EFI 分区 |
| `web` | — | 切换到 Web 服务器模式 |
| `version` | `ver` | 显示版本信息 |
| `clear` | `cls` | 清屏 |
| `help [命令]` | — | 显示帮助 / 命令详情 |
| `!<shell命令>` | — | 执行系统 Shell 命令 |
| `exit` | `quit`/`q` | 退出终端 |


### 📂 项目管理

支持创建多个 EFI 配置项目，方便多台机器或多种方案切换：

- **创建 / 克隆 / 重命名 / 删除** EFI 配置项目
- 一键**切换**当前活动项目
- 路径越界安全检查，禁止访问工作目录外的路径

### 💾 备份 / 恢复

- **一键备份**：将当前 EFI + Kexts + ACPI 打包为带时间戳的 ZIP
- **恢复**：选择历史备份恢复，恢复前自动创建当前状态快照
- **下载 / 删除**：支持浏览器下载备份文件或清理旧备份

### ✅ 配置校验

保存 `config.plist` 前自动校验，检查项包括：

| 检查项 | 说明 |
|--------|------|
| 必装 Kext | Lilu / VirtualSMC / WhateverGreen 是否存在 |
| ACPI | ACPI Add 列表是否非空 |
| SMBIOS | 机型 / 序列号 / 主板序列号是否完整 |
| UEFI Drivers | Drivers 列表是否非空 |
| boot-args | 是否包含 `-v`（verbose 模式建议） |

### 📤 导出 / 📥 导入

- **导出**：将当前 EFI 配置（含 Kexts、ACPI）打包为 ZIP，方便分享或迁移
- **导入**：上传 ZIP 文件（base64 编码分块传输），自动解压部署

### 💿 EFI 挂载助手

跨平台 EFI 系统分区挂载 / 卸载，无需第三方工具：

| 平台 | 挂载方式 | 卸载方式 |
|------|---------|---------|
| Windows | diskpart 精确选择 disk/partition 分配盘符 + icacls 自动授权 | diskpart remove letter + 验证 |
| macOS | diskutil mount | diskutil unmount |
| Linux | mount / umount | umount |

- 挂载后自动取得 ACL 权限（Windows: 先 icacls 后 takeown）
- 卸载后主动验证盘符是否真正移除，避免静默失败误报
- Windows 首次磁盘扫描可能需要 5-15 秒（PowerShell 冷启动）

### 📂 EFI 文件浏览器

挂载 EFI 分区后，内置文件浏览器替代 Windows 资源管理器（后者对 EFI 分区有额外渲染保护）：

- **浏览**：面包屑导航 + 目录 / 文件列表
- **编辑**：在线编辑文本文件（plist / .txt 等）
- **上传**：拖拽文件上传（base64 分块传输，避免栈溢出）
- **下载**：浏览器下载 EFI 分区内的文件
- **删除 / 重命名 / 新建目录**：完整的文件操作
- 路径安全校验：阻止 `..` 路径穿越，限制在挂载点内

### 🎨 GPU DeviceProperties 生成器

一键为 Intel 核显和独立显卡生成 DeviceProperties 配置：

| GPU 类型 | 支持范围 |
|---------|---------|
| Intel 核显 | 9 套预设（Skylake ~ Alder Lake，含桌面 / 笔记本） |
| 独立显卡 | AMD / NVIDIA 主流型号（8+1 条） |

通过 API `/api/gpu/catalog` 查询目录，`POST /api/gpu/properties` 生成属性，直接写入 config.plist。

### 🔒 配置脱敏

一键生成脱敏 config.plist，安全分享配置文件：

- 自动替换 `SerialNumber` / `MLB` / `SystemUUID` / `ROM`
- 清理 NVRAM 中的敏感变量（`csr-active-config` / `prev-lang:kbd` 等）
- API: `POST /api/config/sanitize`

### 📊 Config Diff

对比两个备份 ZIP 中的 config.plist，递归差异高亮：

- 支持嵌套 dict / list 深度对比
- 新增 / 删除 / 修改节点分别标注
- API: `GET /api/config/diff?backup1=<name>&backup2=<name>`

### 🔄 Kext 更新检查

读取已安装 Kext 的 `Info.plist` 版本号，对比 GitHub Releases 最新版：

- 批量检查所有已安装 Kext
- 显示当前版本 / 最新版本 / 是否需要更新
- API: `/api/kext/check-updates`

### 🚀 快速启动向导

5 步串联引导新用户完成首次配置：

1. **硬件检测** → 自动识别 CPU / GPU / 网卡 / 声卡
2. **平台选择** → 根据硬件推荐合适平台预设
3. **OpenCore 下载** → 从 GitHub 下载最新 OC
4. **Kext / SSDT 下载** → 自动下载推荐组件
5. **应用配置** → 一键写入 config.plist

### ✅ 健康检查面板

Overview 页面自动验证 EFI 配置合规性：

| 检查项 | 级别 | 说明 |
|--------|------|------|
| 必装 Kext | error | Lilu / VirtualSMC / WhateverGreen 是否存在 |
| Kext 依赖链 | warn | 检查 Kext 之间的依赖关系是否完整 |
| ACPI | warn | ACPI Add 列表是否非空 |
| SMBIOS | warn | 机型 / 序列号 / 主板序列号是否完整 |
| UEFI Drivers | warn | Drivers 列表是否非空 |
| boot-args | info | 是否包含 `-v`（verbose 模式建议） |

每个 issue 带导航目标，点击直接跳转到对应 Tab 修复。

### 🔍 硬件检测

自动识别当前硬件并推荐配置：

| 检测项 | 方式 |
|--------|------|
| CPU | Windows: PowerShell `Get-CimInstance` / Linux: `/proc/cpuinfo` |
| GPU | Windows: `Win32_VideoController` / Linux: `lspci` |
| 网卡 | Windows: `Win32_NetworkAdapter`（自动过滤虚拟网卡）/ Linux: `lspci` |
| 声卡 | Windows: `Win32_SoundDevice` / Linux: `lspci` |

**智能推荐**：根据 CPU 代际自动推荐对应 Kext 与 SSDT（13 套预设覆盖 Intel 4-14 代桌面 / 笔记本 + AMD 全系列）：
- Intel 4-5 代 → Haswell/Broadwell 方案
- Intel 6-7 代 → Skylake/KabyLake 方案
- Intel 8-9 代 → CoffeeLake 方案（含 SSDT-PMC）
- Intel 10-11 代 → CometLake/IceLake 方案（含 SSDT-AWAC）
- Intel 12-14 代 → AlderLake/RaptorLake 方案（含 SSDT-CPUR 大小核支持）
- AMD Ryzen → AMD 专用方案（含 SSDT-CPUR）

> **注意**：Windows 硬件检测使用 PowerShell `Get-CimInstance` 替代已弃用的 `wmic`，并通过 UTF-8 编码输出确保中文正常显示。

### 💿 macOS 镜像下载冷却

支持下载 macOS Recovery 镜像（含最新 macOS Tahoe 26），为避免频繁请求导致下载失败，新增冷却机制：
- 同一下载任务**进行中**时，重复请求返回 `429`（并发拦截）
- 下载完成后 **60 秒冷却期**内再次请求返回 `429` + 剩余冷却秒数

## ⚠️ 注意事项

1. **本机访问**：工具默认绑定 `127.0.0.1:8888`，仅限本机浏览器访问，不暴露到局域网
2. **Token 鉴权**：启动时自动生成随机 Token，前端通过 API 获取后用于所有请求
3. **端口占用**：如 8888 端口被占用，工具会自动递增寻找可用端口（最多尝试 20 个）；也可通过 `--port` 手动指定
4. **网络依赖**：OpenCore / Kext 下载依赖 GitHub 访问，国内网络可能需要代理
5. **macOS Recovery 镜像**：下载逻辑预留给用户自定义（`_api_macos_download` 方法），含冷却机制
6. **权限**：工具会在脚本所在目录创建 `HackintoshEFI/` 文件夹，请确保有写入权限
7. **外部文件编辑**：EFI 编辑器支持打开外部文件夹的 plist 文件，但禁止访问系统目录（如 `/System`、`C:\Windows`）
8. **macOS 用户**：如使用 Homebrew 安装的 Python 遇到 `expat` 符号冲突错误，建议改用 [python.org](https://www.python.org/downloads/) 官方安装包或使用 `pyenv` 管理 Python 版本

## 🔒 安全特性

| 特性 | 说明 |
|------|------|
| 本地绑定 | 仅监听 `127.0.0.1`，拒绝外部访问 |
| Token 鉴权 | 随机 32 位 Token，一机一密 |
| 路径防护 | 禁止工作目录外的越界访问，外部分开白名单机制 |
| ZIP 安全 | 解压时校验路径防止 ZIP Slip 攻击 |
| XSS 防护 | 前端统一转义用户输入 |
| 请求限制 | POST Body 最大 10MB |
| 安全 Header | CSP / X-Frame-Options / X-Content-Type-Options |

## 🌐 支持平台

| 桌面操作系统 | 状态 | 启动方式 |
|-------------|------|---------|
| Windows 10/11 | ✅ 支持 | `.bat` 双击 / 命令行 |
| macOS 10.15+ | ✅ 支持 | `.command` 双击 / 命令行 |
| Linux | ✅ 支持 | 命令行 |
| WSL | ✅ 支持 | 命令行（TUI 已适配方向键） |

| 浏览器 | 状态 |
|--------|------|
| Chrome / Edge | ✅ 推荐 |
| Firefox | ✅ 支持 |
| Safari | ✅ 支持 |

## 🤝 鸣谢

感谢为本项目提供安全审计与测试反馈的群友：
- **SDCOM**
- **MQ-明秋**
- **Bonny_07**
- **小杨YANGJL**
- **凌烁Linkstar**
- **φ →（φ → φ）**
- **Molloy**

## 📄 许可

本项目仅供学习与研究使用。请遵守相关国家/地区的法律法规。
