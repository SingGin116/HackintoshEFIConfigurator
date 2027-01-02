# ==============================================================================
#  Hackintosh EFI Configurator - 一键安装脚本 (Windows PowerShell)
#
#  一行安装（GitHub）:
#    irm https://raw.githubusercontent.com/SingGin116/HackintoshEFIConfigurator/main/install.ps1 | iex
#  一行安装（CNB）:
#    irm https://cnb.cool/Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator/-/git/raw/main/install.ps1 | iex
#
#  参数（也可设 $env:HEC_SOURCE / HEC_DIR / HEC_REF / HEC_TAG 环境变量）:
#    -Source auto|github|cnb   下载源，默认 auto（先 CNB 后 GitHub）
#    -Dir PATH                 安装目录，默认 .\HackintoshEFIConfigurator
#    -Ref REF                  raw 兜底时使用的分支/标签，默认 main
#    -Tag TAG                  zip 下载使用的 Release 标签，默认 v2.0
#    -Launch                   安装后直接启动
#
#  只安装源文件，不预置 HackintoshEFI 工作目录（首次运行时自动生成）。
#  零第三方依赖：PowerShell 5.1+ 内置下载 + Python 3.8+（仅用于解压 zip）。
# ==============================================================================

# 不使用 param 块：保证 irm ... | iex 与 & { irm ... } -Source cnb 两种形式都能执行
$Source = ''
$Dir = ''
$Ref = 'main'
$Tag = 'v2.0'
$Launch = $false

for ($i = 0; $i -lt $args.Count; $i++) {
    switch ($args[$i].ToString().ToLower()) {
        '-source' { if ($i + 1 -lt $args.Count) { $Source = [string]$args[++$i] } }
        '-dir'    { if ($i + 1 -lt $args.Count) { $Dir    = [string]$args[++$i] } }
        '-ref'    { if ($i + 1 -lt $args.Count) { $Ref    = [string]$args[++$i] } }
        '-tag'    { if ($i + 1 -lt $args.Count) { $Tag    = [string]$args[++$i] } }
        '-launch' { $Launch = $true }
        default   { }
    }
}

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$REPO_GH = 'SingGin116/HackintoshEFIConfigurator'
$SLUG_CNB = 'Pytools.com-2026/HackintoshEFIConfiguratorTeam/HackintoshEFIConfigurator'
$ASSET = 'Hackintosh.EFI.Configurator.Public.v2.0.zip'

if (-not $Source) { $Source = if ($env:HEC_SOURCE) { $env:HEC_SOURCE } else { 'auto' } }
if (-not $Dir)    { $Dir    = if ($env:HEC_DIR)    { $env:HEC_DIR }    else { Join-Path (Get-Location).Path 'HackintoshEFIConfigurator' } }
if ($env:HEC_REF) { $Ref = $env:HEC_REF }
if ($env:HEC_TAG) { $Tag = $env:HEC_TAG }
if ($Source -notin @('auto', 'github', 'cnb')) { throw '-Source 只能是 auto / github / cnb' }

function Step([string]$m) { Write-Host "==> $m" -ForegroundColor Cyan }
function Okay([string]$m) { Write-Host "[OK] $m" -ForegroundColor Green }
function Warn([string]$m) { Write-Host "[!!] $m" -ForegroundColor Yellow }
function Die([string]$m)  { Write-Host "[XX] $m" -ForegroundColor Red; exit 1 }

function Get-RawBase([string]$s) {
    if ($s -eq 'github') { return "https://raw.githubusercontent.com/$REPO_GH/$Ref" }
    return "https://cnb.cool/$SLUG_CNB/-/git/raw/$Ref"
}
function Get-ZipUrl([string]$s) {
    if ($s -eq 'github') { return "https://github.com/$REPO_GH/releases/download/$Tag/$ASSET" }
    return "https://cnb.cool/$SLUG_CNB/-/releases/download/$Tag/$ASSET"
}

function Get-Fetch([string]$Url, [string]$Out) {
    try {
        $parent = Split-Path -Parent $Out
        if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
        Invoke-WebRequest -Uri $Url -OutFile $Out -UseBasicParsing -TimeoutSec 240 -ErrorAction Stop
        return ((Test-Path -LiteralPath $Out -PathType Leaf) -and ((Get-Item -LiteralPath $Out).Length -gt 0))
    } catch {
        if (Test-Path -LiteralPath $Out) { Remove-Item -LiteralPath $Out -Force -ErrorAction SilentlyContinue }
        return $false
    }
}

$Tmp = Join-Path $env:TEMP ("hec-install-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory -Path $Tmp -Force | Out-Null

# Python 检测（工具本身要求 3.8+；zip 解压也会复用它）
$Py = $null
foreach ($c in @('python', 'python3', 'py')) {
    try {
        if ($c -eq 'py') {
            $v = & $c -3 -c 'import sys;print(sys.version_info[0],sys.version_info[1])' 2>$null
        } else {
            $v = & $c -c 'import sys;print(sys.version_info[0],sys.version_info[1])' 2>$null
        }
        if ($LASTEXITCODE -eq 0 -and $v) {
            $parts = ($v | Out-String).Trim().Split(' ')
            if ([int]$parts[0] -gt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -ge 8)) { $Py = $c; break }
        }
    } catch { }
}
if ($Py) { Okay "检测到 Python: $Py" } else { Warn '未检测到 Python 3.8+，将改用逐文件下载（不依赖解压工具）'; Warn '运行本工具仍需 Python 3.8+：https://www.python.org/downloads/' }

# 选择下载源
if ($Source -eq 'auto') {
    Step '自动探测可用的下载源...'
    foreach ($s in @('cnb', 'github')) {
        if (Get-Fetch "$(Get-RawBase $s)/.gitignore" (Join-Path $Tmp 'probe')) { $Source = $s; break }
        Warn "$s 不可达，尝试下一个"
    }
    if ($Source -eq 'auto') { Die 'GitHub 与 CNB 均不可达，请检查网络后用 -Source 指定' }
}
Okay "下载源: $Source"

$Files = @(
    'README.md', '.gitignore',
    'install.sh', 'install.ps1',
    'hackintosh_efi_configurator.py', 'hackintosh_efi_configurator.bat', 'hackintosh_efi_configurator.command',
    'efi_data.py', 'efi_frontend.py', 'efi_editor_page.py', 'tui_settings.py',
    'Image/0.jpg', 'Image/1.webp', 'Image/2.jpg', 'Image/3.jpg', 'Image/4.jpg',
    'Image/5.jpg', 'Image/6.jpg', 'Image/7.jpg',
    'Image/logo-64.png', 'Image/logo-256.png'
)

$ExtractPy = @'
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
'@

function Install-FromZip([string]$Url) {
    $zf = Join-Path $Tmp 'HEC.zip'
    Step "下载发布包: $Url"
    if (-not (Get-Fetch $Url $zf)) { return $false }
    $ep = Join-Path $Tmp 'hec_extract.py'
    [IO.File]::WriteAllText($ep, $ExtractPy, (New-Object Text.UTF8Encoding $false))
    try {
        if ($Py -eq 'py') { $res = & $Py -3 $ep $zf $Dir } else { $res = & $Py $ep $zf $Dir }
        if ($LASTEXITCODE -ne 0) { return $false }
        Okay "解压完成 ($res)，已排除工作目录 / .git / 缓存"
        return $true
    } catch { return $false }
}

function Install-FromRaw {
    $base = Get-RawBase $Source
    Step "逐文件下载源文件（$base）"
    $n = 0
    foreach ($f in $Files) {
        if (-not (Get-Fetch "$base/$f" (Join-Path $Dir ($f -replace '/', '\')))) { Warn "跳过未找到的文件: $f"; continue }
        $n++
    }
    if ($n -lt 10) { Die "下载到的源文件过少（$n 个），请检查 -Ref 或改用 -Source 指定另一端" }
    Okay "已下载 $n 个源文件"
}

Step "安装目录: $Dir"
if (Test-Path -LiteralPath $Dir) { Warn '目录已存在：只覆盖同名源文件，不会删除任何已有内容（含 HackintoshEFI）' }
New-Item -ItemType Directory -Path $Dir -Force | Out-Null

$Used = 'zip'
if ($Py -and (Install-FromZip (Get-ZipUrl $Source))) {
    # zip 路径成功
} else {
    Warn '发布包下载/解压失败，改用逐文件下载'
    Install-FromRaw
    $Used = 'raw'
}

if (-not (Test-Path -LiteralPath (Join-Path $Dir 'hackintosh_efi_configurator.py'))) { Die '安装不完整：缺少 hackintosh_efi_configurator.py' }

Write-Host ''
Okay "安装完成（$Used / $Source）"
Write-Host "   启动:  cd `"$Dir`"; python hackintosh_efi_configurator.py"
Write-Host '   也可双击 hackintosh_efi_configurator.bat'
Write-Host "   工作目录 $Dir\HackintoshEFI 未预置，首次运行时自动生成"
Write-Host ''

if ($Launch) {
    if (-not $Py) { Die '未检测到 Python 3.8+，无法启动' }
    Step '正在启动...'
    if ($Py -eq 'py') { & $Py -3 (Join-Path $Dir 'hackintosh_efi_configurator.py') }
    else { & $Py (Join-Path $Dir 'hackintosh_efi_configurator.py') }
}

if (Test-Path -LiteralPath $Tmp) { Remove-Item -LiteralPath $Tmp -Recurse -Force -ErrorAction SilentlyContinue }
