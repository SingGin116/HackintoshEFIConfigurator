# HECAI — 黑苹果 EFI 配置工具集

黑苹果（Hackintosh）EFI 配置助手。帮你搜索、读取、分析 OpenCore 配置文件和 Kext，诊断启动问题。

> 不内置 AI——输出标准工具定义，接入你喜欢的 AI Agent（Claude Code / CodeX / Cursor / 自定义）。

---

## 安装

```bash
cd hec-ai
npm install
```

零外部依赖，纯 Node.js 运行。

---

## 快速使用

### 1. 确认项目

找到你的黑苹果 EFI 项目目录，确保里面有：
- `EFI/` 文件夹
- `EFI/OC/config.plist` 配置文件
- `.workbuddy/project-snapshot.json` 项目快照（可选，描述平台和机型）

### 2. 查看工具备选列表

```bash
node src/index.js tools
```

输出 JSON 包含 4 个工具定义，可直接发给任何 AI Agent：

```json
{
  "name": "hec-ai",
  "tools": [
    { "type": "function", "function": { "name": "file_search", ... } },
    { "type": "function", "function": { "name": "file_read", ... } },
    { "type": "function", "function": { "name": "list_dir", ... } },
    { "type": "function", "function": { "name": "run_command", ... } }
  ]
}
```

### 3. 手动调用工具

```bash
# 搜索 kext
node src/index.js run file_search --args '{"pattern":"*.kext"}' --root /path/to/EFI

# 读取 config.plist
node src/index.js run file_read --args '{"path":"EFI/OC/config.plist"}' --root /path/to/EFI

# 列出目录
node src/index.js run list_dir --args '{}' --root /path/to/EFI

# 执行命令
node src/index.js run run_command --args '{"command":"git status"}' --root /path/to/EFI
```

### 4. 查看项目上下文

```bash
node src/index.js context
```

读取 `.workbuddy/project-snapshot.json`，输出当前平台的 SMBIOS、已装 Kexts 等信息。

---

## 命令一览

| 命令 | 说明 |
|------|------|
| `tools` | 输出工具定义 JSON（给 Agent 用） |
| `run <tool> --args <json>` | 执行工具，输出结果 |
| `context` | 显示项目上下文 |
| `resolve <path>` | 解析路径（安全检查演示） |
| `help` | 帮助信息 |
| `version` | 版本号 |

---

## 工具说明

### `file_search(pattern)`

按文件名通配符搜索文件，递归深度最多 5 层，最多返回 100 个结果。

```bash
node src/index.js run file_search --args '{"pattern":"*.kext"}'
node src/index.js run file_search --args '{"pattern":"config.*"}'
node src/index.js run file_search --args '{"pattern":"SSDT*.aml"}'
```

### `file_read(path)`

读取项目内文件内容，最大 256KB。

```bash
node src/index.js run file_read --args '{"path":"EFI/OC/config.plist"}'
node src/index.js run file_read --args '{"path":"README.md"}'
```

### `list_dir(path)`

列出目录结构和子目录。

```bash
node src/index.js run list_dir --args '{}'                     # 根目录
node src/index.js run list_dir --args '{"path":"EFI/OC"}'      # EFI/OC
node src/index.js run list_dir --args '{"path":"EFI/OC/Kexts"}' # 所有 kext
```

### `run_command(command)`

执行系统命令（在当前项目目录下），需要用户确认。

```bash
node src/index.js run run_command --args '{"command":"git log --oneline -5"}'
node src/index.js run run_command --args '{"command":"systeminfo"}'
node src/index.js run run_command --args '{"command":"python --version"}'
```

---

## 安全机制

hec-ai 内置多层保护：

- **路径穿越防护**：禁止 `../`、绝对路径、`~` 展开
- **命令黑名单**：`rm -rf`、`format`、`diskpart`、`shutdown`、`regedit` 等危险命令被拦截
- **命令链检查**：管道 `\|`、分号 `;`、`&&` 中的每段都独立检查
- **大小限制**：文件读取上限 256KB，搜索深度 5 层，目录列出上限 200 项

---

## 给 Agent 集成

把工具定义注入 AI Agent 的 prompt：

```
你拥有以下工具（调用 CLI 执行）：
1. file_search(pattern) — 在项目目录中按通配符搜索文件
2. file_read(path) — 读取项目目录内文件内容（最大 256KB）
3. list_dir(path) — 列出目录内容
4. run_command(command) — 执行系统命令（需确认）

CLI 路径: node hec-ai/src/index.js run <工具名> --args '<JSON>' --root <项目路径>
```

或者更简单，直接让用户复制粘贴：

```bash
# 获取完整工具定义
node hec-ai/src/index.js tools
```

然后告诉 Agent："这是可用的工具，按需调用。"

---

## 黑苹果常用操作示例

### 分析 EFI 结构

```bash
# 看整体结构
node src/index.js run list_dir --args '{}' --root /path/to/EFI

# 列出所有 kext
node src/index.js run file_search --args '{"pattern":"*.kext"}' --root /path/to/EFI

# 读取配置
node src/index.js run file_read --args '{"path":"EFI/OC/config.plist"}' --root /path/to/EFI
```

### 诊断启动问题

```bash
# 读取引导日志
node src/index.js run file_read --args '{"path":"OpenCore.boot.log"}' --root /path/to/EFI

# 查看硬件信息
node src/index.js run run_command --args '{"command":"systeminfo | findstr \"Processor\""}' --root /path/to/EFI

# 检查 git 变更
node src/index.js run run_command --args '{"command":"git status --short"}' --root /path/to/EFI
```

### 查找特定文件

```bash
# 找所有 SSDT 文件
node src/index.js run file_search --args '{"pattern":"SSDT*.aml"}' --root /path/to/EFI

# 找驱动文件
node src/index.js run file_search --args '{"pattern":"*.efi"}' --root /path/to/EFI

# 找特定 kext
node src/index.js run file_search --args '{"pattern":"Lilu*"}' --root /path/to/EFI
```

---

## 项目结构

```
hec-ai/
├── package.json          # 零依赖
├── README.md
├── src/
│   ├── index.js          # CLI 入口
│   ├── tools.js          # 工具定义 + 执行逻辑
│   └── commands.js       # 元数据导出
└── test/
    ├── tools.test.js     # 24 个工具逻辑测试
    └── cli.test.js       # 14 个 CLI 接口测试
```

---

## 常见问题

**Q: 提示 `node_modules` 不存在？**
A: 运行 `npm install` 安装依赖。

**Q: 提示路径越界？**
A: 路径不能包含 `../`，只能操作项目目录内的文件。

**Q: 命令被拒绝？**
A: 命令命中黑名单（rm/format/diskpart 等）。请改用其他命令。

**Q: 文件过大无法读取？**
A: 单文件超过 256KB 会被拒绝。可以分段读取或使用 `list_dir` 了解结构。
