#!/bin/bash
# ============================================================
#  Hackintosh EFI Configurator — macOS 启动脚本
#  文件名: hackintosh_efi_configurator.command
#  使用方法: 双击即可在 Finder 中运行
# ============================================================

# 切换到脚本所在目录
cd "$(dirname "$0")"

# ── 颜色定义 ──────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

echo ""
echo -e "${CYAN}${BOLD}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}${BOLD}║     Hackintosh EFI Configurator Launcher     ║${RESET}"
echo -e "${CYAN}${BOLD}╚══════════════════════════════════════════════╝${RESET}"
echo ""

# ── 检测 Python ───────────────────────────────────────────
PYTHON_BIN=""

# 优先检测 python3
if command -v python3 &>/dev/null; then
    PYTHON_BIN="python3"
# 其次检测 python
elif command -v python &>/dev/null; then
    PY_VER=$(python --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
    PY_MAJOR=$(echo "$PY_VER" | cut -d. -f1)
    if [ "$PY_MAJOR" -ge 3 ]; then
        PYTHON_BIN="python"
    fi
fi

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}${BOLD}✗ 未检测到 Python 3！${RESET}"
    echo ""
    echo -e "${YELLOW}请先安装 Python 3，安装方式：${RESET}"
    echo -e "  1. 官网下载：${CYAN}https://www.python.org/downloads/macos/${RESET}"
    echo -e "  2. Homebrew： ${CYAN}brew install python3${RESET}"
    echo ""
    echo -e "${YELLOW}安装完成后，请重新双击本脚本启动。${RESET}"
    echo ""
    # 在终端关闭前暂停
    read -n 1 -s -r -p "按任意键退出..."
    echo ""
    exit 1
fi

# ── 检测 Python 版本 ──────────────────────────────────────
PY_VERSION=$($PYTHON_BIN --version 2>&1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
PY_MAJOR=$(echo "$PY_VERSION" | cut -d. -f1)
PY_MINOR=$(echo "$PY_VERSION" | cut -d. -f2)

echo -e "${GREEN}✓ 检测到 Python：${PYTHON_BIN} (${PY_VERSION})${RESET}"

# 要求 Python 3.8+
if [ "$PY_MAJOR" -lt 3 ] || { [ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 8 ]; }; then
    echo ""
    echo -e "${RED}${BOLD}✗ Python 版本过低（需要 3.8 或更高）${RESET}"
    echo -e "${YELLOW}当前版本：${PY_VERSION}，请升级后再运行。${RESET}"
    echo ""
    read -n 1 -s -r -p "按任意键退出..."
    echo ""
    exit 1
fi

# ── 检测主脚本 ────────────────────────────────────────────
SCRIPT_PATH="$(dirname "$0")/hackintosh_efi_configurator.py"

if [ ! -f "$SCRIPT_PATH" ]; then
    echo ""
    echo -e "${RED}${BOLD}✗ 未找到主程序文件：hackintosh_efi_configurator.py${RESET}"
    echo -e "${YELLOW}请确保本启动脚本与 hackintosh_efi_configurator.py 在同一目录下。${RESET}"
    echo ""
    read -n 1 -s -r -p "按任意键退出..."
    echo ""
    exit 1
fi

echo -e "${GREEN}✓ 主程序文件检测正常${RESET}"
echo ""
echo -e "${BOLD}正在启动 Hackintosh EFI Configurator...${RESET}"
echo -e "${YELLOW}（工具启动后会自动在浏览器中打开，请勿关闭此终端窗口）${RESET}"
echo ""

# ── 启动工具 ──────────────────────────────────────────────
exec "$PYTHON_BIN" "$SCRIPT_PATH"
