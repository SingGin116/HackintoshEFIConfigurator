#!/usr/bin/env bash
# ==============================================================================
#  Hackintosh EFI Configurator - 一键安装脚本 (macOS / Linux)
#
#  一行安装（GitHub）:
#    curl -fsSL https://raw.githubusercontent.com/SingGin116/HackintoshEFIConfigurator/main/install.sh | bash
#  一行安装（CNB）:
#    curl -fsSL https://cnb.cool/Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator/-/git/raw/main/install.sh | bash
#
#  可选参数（也可用 HEC_SOURCE / HEC_DIR / HEC_REF 环境变量）:
#    --source=auto|github|cnb   下载源，默认 auto（先 CNB 后 GitHub）
#    --dir=PATH                 安装目录，默认 ./HackintoshEFIConfigurator
#    --ref=REF                  raw 兜底时使用的分支/标签，默认 main
#    --tag=TAG                  zip 下载使用的 Release 标签，默认 v2.0
#    --launch                   安装后直接启动
#    --help                     显示帮助
#
#  只安装源文件，不预置 HackintoshEFI 工作目录（首次运行时自动生成）。
#  零第三方依赖：curl/wget + Python 3.8+（Python 仅用于解压 zip）。
# ==============================================================================

set -u

REPO_GH="SingGin116/HackintoshEFIConfigurator"
SLUG_CNB="Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator"
ASSET="Hackintosh.EFI.Configurator.Public.v2.0.zip"

SOURCE="${HEC_SOURCE:-auto}"
DIR="${HEC_DIR:-}"
REF="${HEC_REF:-main}"
TAG="${HEC_TAG:-v2.0}"
LAUNCH=0

step()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
ok()    { printf '\033[1;32m[OK]\033[0m %s\n' "$*"; }
warn()  { printf '\033[1;33m[!!]\033[0m %s\n' "$*"; }
die()   { printf '\033[1;31m[XX]\033[0m %s\n' "$*" >&2; exit 1; }

usage() {
  sed -n '2,24p' "$0" 2>/dev/null || true
  exit 0
}

while [ $# -gt 0 ]; do
  case "$1" in
    --source=*) SOURCE="${1#*=}" ;;
    --dir=*)    DIR="${1#*=}" ;;
    --ref=*)    REF="${1#*=}" ;;
    --tag=*)    TAG="${1#*=}" ;;
    --launch)   LAUNCH=1 ;;
    --help|-h)  usage ;;
    *) die "未知参数: $1（用 --help 查看用法）" ;;
  esac
  shift
done

case "$SOURCE" in auto|github|cnb) ;; *) die "--source 只能是 auto / github / cnb" ;; esac
[ -n "$DIR" ] || DIR="$PWD/HackintoshEFIConfigurator"

raw_base() {
  case "$1" in
    github) printf '%s' "https://raw.githubusercontent.com/$REPO_GH/$REF" ;;
    cnb)    printf '%s' "https://cnb.cool/$SLUG_CNB/-/git/raw/$REF" ;;
  esac
}

zip_url() {
  case "$1" in
    github) printf '%s' "https://github.com/$REPO_GH/releases/download/$TAG/$ASSET" ;;
    cnb)    printf '%s' "https://cnb.cool/$SLUG_CNB/-/releases/download/$TAG/$ASSET" ;;
  esac
}

# 下载单个文件，支持 curl / wget
# Windows 的 curl.exe 基于 schannel，校验证书吊销会失败，需附加 --ssl-no-revoke
CURL_EXTRA=""
if command -v curl >/dev/null 2>&1 && curl --version 2>/dev/null | grep -qi 'schannel'; then
  CURL_EXTRA="--ssl-no-revoke"
fi

fetch() {
  local url="$1" out="$2"
  mkdir -p "$(dirname "$out")"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL $CURL_EXTRA --retry 2 --connect-timeout 12 --max-time 240 -o "$out" "$url" && [ -s "$out" ] && return 0
  fi
  if command -v wget >/dev/null 2>&1; then
    wget -q -T 240 -O "$out" "$url" && [ -s "$out" ] && return 0
  fi
  rm -f "$out"
  return 1
}

TMP="$(mktemp -d "${TMPDIR:-/tmp}/hec-install.XXXXXX")" || die "无法创建临时目录"
trap 'rm -rf "$TMP" 2>/dev/null || true' EXIT

# Python 检测（工具本身要求 3.8+；zip 解压也会复用它）
PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys;sys.exit(0 if sys.version_info >= (3,8) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -n "$PY" ]; then
  ok "检测到 Python: $PY ($("$PY" --version 2>&1 | awk '{print $2}'))"
else
  warn "未检测到 Python 3.8+，将改用逐文件下载（不依赖解压工具）"
  warn "运行本工具仍需 Python 3.8+：https://www.python.org/downloads/"
fi

# 选择下载源
if [ "$SOURCE" = "auto" ]; then
  step "自动探测可用的下载源..."
  for s in cnb github; do
    if fetch "$(raw_base "$s")/.gitignore" "$TMP/probe"; then SOURCE="$s"; break; fi
    warn "$s 不可达，尝试下一个"
  done
  [ "$SOURCE" = "auto" ] && die "GitHub 与 CNB 均不可达，请检查网络后用 --source 指定"
fi
ok "下载源: $SOURCE"

# 只安装源文件；zip 优先，失败则逐文件 raw 下载
FILES=(
  "README.md" ".gitignore"
  "install.sh" "install.ps1"
  "hackintosh_efi_configurator.py" "hackintosh_efi_configurator.bat" "hackintosh_efi_configurator.command"
  "efi_data.py" "efi_frontend.py" "efi_editor_page.py" "tui_settings.py"
  "Image/0.jpg" "Image/1.webp" "Image/2.jpg" "Image/3.jpg" "Image/4.jpg"
  "Image/5.jpg" "Image/6.jpg" "Image/7.jpg"
  "Image/logo-64.png" "Image/logo-256.png"
)

install_from_zip() {
  local zurl="$1" zfile="$TMP/HEC.zip"
  step "下载发布包: $zurl"
  fetch "$zurl" "$zfile" || return 1
  cat > "$TMP/hec_extract.py" <<'PYEOF'
import os, sys, zipfile
zp, dst = sys.argv[1], sys.argv[2]
SKIP = {"HackintoshEFI", ".git", "__pycache__", "node_modules", ".workbuddy", "src"}
count = 0
with zipfile.ZipFile(zp) as z:
    names = [n for n in z.namelist() if not n.endswith("/")]
    tops = set(n.split("/")[0] for n in names)
    strip = 1 if len(tops) == 1 and all("/" in n for n in names) else 0
    for n in names:
        parts = n.split("/")[strip:]
        if not parts or any(p in SKIP for p in parts):
            continue
        if parts[-1].endswith(".pyc") or parts[-1] == ".DS_Store":
            continue
        if parts[-1] == "package-lock.json":
            continue
        if len(parts) == 1 and parts[0] == "package.json":
            continue
        rel = os.path.normpath(os.path.join(*parts))
        if rel.startswith("..") or os.path.isabs(rel):
            continue
        out = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(z.read(n))
        count += 1
print("INSTALLED %d" % count)
PYEOF
  local res
  res=$("$PY" "$TMP/hec_extract.py" "$zfile" "$DIR") || return 1
  ok "解压完成 ($res)，已排除工作目录 / .git / 缓存"
  return 0
}

install_from_raw() {
  local base; base="$(raw_base "$SOURCE")"
  step "逐文件下载源文件（$base）"
  local n=0 f
  for f in "${FILES[@]}"; do
    if ! fetch "$base/$f" "$DIR/$f"; then
      warn "跳过未找到的文件: $f"
      continue
    fi
    n=$((n + 1))
  done
  [ "$n" -ge 10 ] || die "下载到的源文件过少（$n 个），请检查 --ref 或改用 --source"
  ok "已下载 $n 个源文件"
}

step "安装目录: $DIR"
if [ -e "$DIR" ]; then
  warn "目录已存在：只覆盖同名源文件，不会删除任何已有内容（含 HackintoshEFI）"
fi
mkdir -p "$DIR" || die "无法创建安装目录: $DIR"

USED="zip"
if [ -n "$PY" ] && install_from_zip "$(zip_url "$SOURCE")"; then
  :
else
  warn "发布包下载/解压失败，改用逐文件下载"
  install_from_raw || die "安装失败，请检查网络或换用 --source 指定另一端"
  USED="raw"
fi

[ -s "$DIR/hackintosh_efi_configurator.py" ] || die "安装不完整：缺少 hackintosh_efi_configurator.py"
chmod +x "$DIR/hackintosh_efi_configurator.command" "$DIR/install.sh" 2>/dev/null || true

echo ""
ok "安装完成（$USED / $SOURCE）"
echo "   启动:  cd \"$DIR\" && python3 hackintosh_efi_configurator.py"
echo "   Windows 也可双击 hackintosh_efi_configurator.bat；macOS 双击 .command"
echo "   工作目录 $DIR/HackintoshEFI 未预置，首次运行时自动生成"
echo ""

if [ "$LAUNCH" -eq 1 ]; then
  [ -n "$PY" ] || die "未检测到 Python 3.8+，无法启动"
  step "正在启动..."
  exec "$PY" "$DIR/hackintosh_efi_configurator.py"
fi
