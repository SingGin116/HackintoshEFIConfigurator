#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hackintosh EFI Configurator  v2.0
"""

import http.server
import json
import os
import sys
import threading
import urllib.request
import urllib.error
import urllib.parse
import plistlib
import shutil
import time
import queue
import traceback
import socket
import zipfile
import re
import shlex
import hashlib
import struct
import random
import string
import ctypes
from pathlib import Path
from datetime import datetime
try:
    from urllib.request import Request, HTTPError, urlopen
    from urllib.parse import urlparse
except ImportError:
    print('ERROR: Python 2 is not supported, please use Python 3')
    sys.exit(1)

# 导入数据模块
from efi_data import (
    ACPI_CATALOG, OC_DRIVERS, OC_TOOLS,
    PLATFORM_GUIDE, SMBIOS_MODELS, MACOS_VERSIONS,
)

# ─────────────────────────────────────────────
#  GitHub 代理加速配置
# ─────────────────────────────────────────────
# 代理节点列表
#  gh.llkk.cc 
#  gh-proxy.com 全不可用（2026-05-22）
GH_PROXY_NODES = {
    "gh.llkk.cc（推荐/Cloudflare）": "https://gh.llkk.cc/",
    "ghfast.top（备用/多节点）":      "https://ghfast.top/",
    "gh-proxy.com（备用）":           "https://gh-proxy.com/",
    "ghproxy.net（备用）":           "https://ghproxy.net/",
    "关闭（直连 GitHub）":            "",
}

# 当前使用的节点前缀，默认 gh.llkk.cc
# 下载时只使用选定节点，不再自动轮询备用镜像或回退直连
_gh_proxy_prefix: str = "https://gh.llkk.cc/"

def proxy_url(url: str) -> str:
    """给 GitHub / githubusercontent / api.github.com 链接加上代理前缀。
    如果 _gh_proxy_prefix 为空则直连。"""
    if not _gh_proxy_prefix:
        return url
    github_hosts = (
        "https://github.com/",
        "https://raw.githubusercontent.com/",
        "https://api.github.com/",
        "https://objects.githubusercontent.com/",
        "https://codeload.github.com/",
        "https://gist.githubusercontent.com/",
    )
    for host in github_hosts:
        if url.startswith(host):
            return _gh_proxy_prefix + url
    return url  # 非 GitHub 链接不处理

# ─────────────────────────────────────────────
#  全局目录
# ─────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent / "HackintoshEFI"
KEXT_DIR  = BASE_DIR / "Kexts"
EFI_DIR   = BASE_DIR / "EFI"
ACPI_DIR  = BASE_DIR / "ACPI"
TOOLS_DIR = BASE_DIR / "Tools"
MACOS_DIR = BASE_DIR / "macOS"
OC_DIR    = BASE_DIR / "OpenCore"
LOG_FILE  = BASE_DIR / "efi_tool.log"
BACKUP_DIR = BASE_DIR / "Backups"

# ─────────────────────────────────────────────
#  本地安全 Token随机生成，仅本次运行有效
# ─────────────────────────────────────────────
_SESSION_TOKEN = "".join(random.choices(string.ascii_letters + string.digits, k=32))


# 当前已挂载的 EFI 分区挂载点（供文件浏览器使用）
_EFI_MOUNT_POINT = None


def _win_efi_drive_exists(drive_letter):
    """检查 Windows 盘符是否仍被挂载。drive_letter 不含冒号，如 'Z'。"""
    import subprocess
    dl = str(drive_letter).strip().strip(":")
    try:
        ps = (f"Get-Partition -DriveLetter {dl} -ErrorAction SilentlyContinue | "
              "Measure-Object | Select-Object -ExpandProperty Count")
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", ps],
            text=True, timeout=30, errors="ignore").strip()
        if out in ("0", "1"):
            return out == "1"
    except Exception:
        pass
    try:
        return os.path.exists(f"{dl}:\\")
    except Exception:
        return False


def _win_efi_take_acl(drive_letter):
    """Windows 挂载 EFI 后强制授权当前用户 F（icacls + takeown 兜底）。"""
    import subprocess
    user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    if not user:
        return True, ["无法获取当前用户名，跳过授权"]
    path = f"{drive_letter}:\\"
    msgs = []
    try:
        subprocess.run(
            ["icacls", path, "/grant", f"{user}:F", "/T", "/C"],
            check=True, timeout=60, capture_output=True,
        )
        return True, [f"icacls 已授予 {user}:F"]
    except subprocess.CalledProcessError as e:
        msgs.append(f"icacls 失败: {(e.stderr or b'').decode('utf-8', 'ignore').strip() or e.returncode}")
    except Exception as e:
        msgs.append(f"icacls 异常: {e}")
    try:
        subprocess.run(
            ["takeown", "/F", path, "/R", "/D", "Y"],
            check=True, timeout=60, capture_output=True,
        )
        subprocess.run(
            ["icacls", path, "/grant", f"{user}:F", "/T", "/C"],
            check=True, timeout=60, capture_output=True,
        )
        return True, msgs + [f"takeown + icacls 已授予 {user}:F"]
    except subprocess.CalledProcessError as e:
        msgs.append(f"takeown 失败: {(e.stderr or b'').decode('utf-8', 'ignore').strip() or e.returncode}")
        return False, msgs
    except Exception as e:
        msgs.append(f"takeown 异常: {e}")
        return False, msgs


def _is_admin():
    """检测是否以管理员权限运行(Windows)"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

def _relaunch_as_admin():
    """UAC弹窗提权重启当前脚本"""
    try:
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas",
            sys.executable,
            f'"{os.path.abspath(__file__)}"',
            None, 1
        )
        return True
    except Exception:
        return False

def _init_dirs():
    _dirs = [BASE_DIR, KEXT_DIR, EFI_DIR, ACPI_DIR, TOOLS_DIR, MACOS_DIR, OC_DIR, BACKUP_DIR]
    for _d in _dirs:
        try:
            _d.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            # 自动 UAC 提权
            if not _is_admin():
                print("\n需要管理员权限来创建工作目录,正在请求提权...\n")
                if _relaunch_as_admin():
                    print("""已弹出 UAC 窗口，请点击"是"后在新窗口继续运行。\n""")
                    sys.exit(0)
                else:
                    print("自动提权失败，请右键 -> 以管理员身份运行本工具。\n")
            # 已经是管理员还报错 -> MS Store Python
            print("\n" + "="*60)
            print("【错误】创建工作目录失败,权限被拒绝！")
            print(f"  目标路径: {_d}")
            print()
            print("【原因】你很可能使用了Microsoft Store安装的Python。")
            print("  Store 版 Python 对用户目录有虚拟文件系统限制，")
            print("  导致无法在真实路径下创建文件夹。")
            print()
            print("【解决方法】请使用官方Python:")
            print("  1. 打开浏览器,访问 https://www.python.org/downloads/")
            print("  2. 下载并安装Windows installer (64-bit)")
            print("  3. 安装时勾选 'Add Python to PATH'")
            print("  4. 重新打开终端运行本工具")
            print()
            print("  或者在 Windows 设置 → 应用 → 应用执行别名，")
            print("  关闭 python.exe / python3.exe 的'应用安装程序'别名，")
            print("  再重新安装官方 Python。")
            print("="*60 + "\n")
            sys.exit(1)
        except OSError as e:
            print(f"\n【错误】无法创建目录 {_d}：{e}")
            print("请检查磁盘空间或手动创建该目录后重试。\n")
            sys.exit(1)

_init_dirs()

sse_clients: dict = {}
sse_lock = threading.Lock()
download_tasks: dict = {}
task_lock = threading.Lock()

# ── macOS 下载冷却机制 ──
# Apple osrecovery 服务器对短时间内连续请求会限流，
# 需要保证同一时间只有一个下载任务，且两次下载之间有冷却间隔。
_MACOS_COOLDOWN_SEC = 60      # 下载结束后冷却 60 秒
_macos_dl_lock = threading.Lock()        # 互斥锁：同一时间只允许一个 macOS 下载
_macos_dl_in_progress = False            # 是否有下载正在进行
_macos_dl_last_finish_time = 0.0         # 上次下载结束的时间戳

# ─────────────────────────────────────────────
#  日志 & SSE
# ─────────────────────────────────────────────
def log(msg: str, level: str = "INFO"):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] [{level}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    broadcast_event("log", {"level": level, "message": msg, "time": ts})

def broadcast_event(event_type: str, data: dict):
    payload = json.dumps(data, ensure_ascii=False)
    msg = f"event: {event_type}\ndata: {payload}\n\n"
    with sse_lock:
        dead = []
        for cid, q in sse_clients.items():
            try:
                q.put_nowait(msg)
            except queue.Full:
                dead.append(cid)
        for cid in dead:
            del sse_clients[cid]

def push_progress(task_id: str, progress: int, status: str, detail: str = ""):
    with task_lock:
        download_tasks[task_id] = {"progress": progress, "status": status, "detail": detail}
    broadcast_event("progress", {
        "task_id": task_id, "progress": progress, "status": status, "detail": detail
    })

# ─────────────────────────────────────────────
#  Kext 目录
# ─────────────────────────────────────────────
KEXT_CATALOG = {
    "Lilu":            {"desc": "基础插件框架（几乎所有 Kext 依赖）",         "repo": "acidanthera/Lilu",            "pattern": r"Lilu-[\d\.]+-RELEASE\.zip"},
    "VirtualSMC":      {"desc": "SMC 模拟器（必装）",                         "repo": "acidanthera/VirtualSMC",      "pattern": r"VirtualSMC-[\d\.]+-RELEASE\.zip"},
    "WhateverGreen":   {"desc": "GPU 补丁（显卡必装）",                       "repo": "acidanthera/WhateverGreen",   "pattern": r"WhateverGreen-[\d\.]+-RELEASE\.zip"},
    "AppleALC":        {"desc": "仿冒声卡驱动",                               "repo": "acidanthera/AppleALC",        "pattern": r"AppleALC-[\d\.]+-RELEASE\.zip"},
    "IntelMausi":      {"desc": "Intel 有线网卡",                             "repo": "acidanthera/IntelMausi",      "pattern": r"IntelMausi-[\d\.]+-RELEASE\.zip"},
    "NVMeFix":         {"desc": "NVMe SSD 电源管理修复",                      "repo": "acidanthera/NVMeFix",         "pattern": r"NVMeFix-[\d\.]+-RELEASE\.zip"},
    "RestrictEvents":  {"desc": "限制系统事件（CPU 品牌字符串等）",            "repo": "acidanthera/RestrictEvents",  "pattern": r"RestrictEvents-[\d\.]+-RELEASE\.zip"},
    "FeatureUnlock":   {"desc": "解锁 Sidecar / AirPlay 等功能",              "repo": "acidanthera/FeatureUnlock",   "pattern": r"FeatureUnlock-[\d\.]+-RELEASE\.zip"},
    "CpuTscSync":      {"desc": "修复 TSC 不同步（多路/HEDT）",               "repo": "acidanthera/CpuTscSync",      "pattern": r"CpuTscSync-[\d\.]+-RELEASE\.zip"},
    "CPUFriend":       {"desc": "CPU 电源管理定制",                           "repo": "acidanthera/CPUFriend",       "pattern": r"CPUFriend-[\d\.]+-RELEASE\.zip"},
    "AirportItlwm":    {"desc": "Intel 无线网卡驱动",                         "repo": "OpenIntelWireless/itlwm",     "pattern": r"AirportItlwm_v[\d\.]+_stable_[\w]+\.zip"},
    "BrcmPatchRAM":    {"desc": "博通蓝牙驱动",                               "repo": "acidanthera/BrcmPatchRAM",    "pattern": r"BrcmPatchRAM-[\d\.]+-RELEASE\.zip"},
    "VoodooPS2":       {"desc": "PS/2 键鼠触控板（笔记本）",                  "repo": "acidanthera/VoodooPS2",       "pattern": r"VoodooPS2Controller-[\d\.]+-RELEASE\.zip"},
    "VoodooI2C":       {"desc": "I2C 触控板（笔记本）",                       "repo": "VoodooI2C/VoodooI2C",         "pattern": r"VoodooI2C-[\d\.]+-attached\.zip"},
    "ECEnabler":       {"desc": "电池状态读取（笔记本）",                     "repo": "1Revenger1/ECEnabler",        "pattern": r"ECEnabler-[\d\.]+-RELEASE\.zip"},
    "BrightnessKeys":  {"desc": "亮度快捷键（笔记本）",                       "repo": "acidanthera/BrightnessKeys",  "pattern": r"BrightnessKeys-[\d\.]+-RELEASE\.zip"},
    "HibernationFixup":{"desc": "休眠修复",                                   "repo": "acidanthera/HibernationFixup","pattern": r"HibernationFixup-[\d\.]+-RELEASE\.zip"},
}

# Kext 依赖 & 冲突表（用于健康检查）
KEXT_DEPS = {
    "VirtualSMC":      {"deps": ["Lilu"]},
    "WhateverGreen":   {"deps": ["Lilu"]},
    "AppleALC":        {"deps": ["Lilu"]},
    "RestrictEvents":  {"deps": ["Lilu"]},
    "FeatureUnlock":   {"deps": ["Lilu"]},
    "CpuTscSync":      {"deps": ["Lilu"]},
    "CPUFriend":       {"deps": ["Lilu"]},
    "VoodooPS2":       {"deps": ["Lilu"]},
    "BrightnessKeys":  {"deps": ["Lilu"]},
    "HibernationFixup":{"deps": ["Lilu"]},
}

# ─────────────────────────────────────────────
#  GPU DeviceProperties 查找表
# ─────────────────────────────────────────────
GPU_INTEL_IGPU_TABLE = {
    "desktop_intel_4_5": {
        "label": "Intel 4/5代 核显 (Haswell/Broadwell)",
        "device_id": "0x0d220003",
        "ig_platform_id": "0x0d220003",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "Broadwell (5代) 换为 0x16220007",
    },
    "desktop_intel_6_7": {
        "label": "Intel 6/7代 核显 (Skylake/Kaby Lake)",
        "device_id": "0x59120001",
        "ig_platform_id": "0x59120001",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "6代 Skylake 使用 0x19120001",
    },
    "desktop_intel_8_9": {
        "label": "Intel 8/9代 核显 (Coffee Lake/Comet Lake)",
        "device_id": "0x3e9b0007",
        "ig_platform_id": "0x3e9b0007",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "有独显时用 0x3e920003 (headless)",
    },
    "desktop_intel_10": {
        "label": "Intel 10/11代 核显 (Comet/Rocket Lake)",
        "device_id": "0x9bc80003",
        "ig_platform_id": "0x9bc80003",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "有独显时用 0x9bc80002 (headless)",
    },
    "desktop_intel_12_13": {
        "label": "Intel 12-14代 核显 (Alder/Raptor Lake)",
        "device_id": "0x46800003",
        "ig_platform_id": "0x00030003",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "12代桌面有独显时用 0x46800004 (headless)",
    },
    "laptop_intel_6_7": {
        "label": "Intel 6/7代 核显 笔记本 (Skylake/Kaby Lake)",
        "device_id": "0x19160001",
        "ig_platform_id": "0x19160001",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "",
    },
    "laptop_intel_8_9": {
        "label": "Intel 8/9代 核显 笔记本 (Coffee Lake/Whiskey Lake)",
        "device_id": "0x3ea50001",
        "ig_platform_id": "0x3ea50001",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "",
    },
    "laptop_intel_10_11": {
        "label": "Intel 10/11代 核显 笔记本 (Ice/Tiger Lake)",
        "device_id": "0x9bc40003",
        "ig_platform_id": "0x0000169a",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "Ice Lake (10代移动) 使用 0x8a520000",
    },
    "laptop_intel_12_13": {
        "label": "Intel 12-14代 核显 笔记本 (Alder/Raptor Lake)",
        "device_id": "0x46a60001",
        "ig_platform_id": "0x00002002",
        "device_path": "PciRoot(0x0)/Pci(0x2,0x0)",
        "notes": "",
    },
}

GPU_DISCRETE_TABLE = {
    "amd_rx_580":      {"label": "AMD RX 580 (Polaris20)",       "device_id": "0x67df", "model": "AMD Radeon RX 580"},
    "amd_rx_5700xt":   {"label": "AMD RX 5700 XT (Navi10)",      "device_id": "0x731f", "model": "AMD Radeon RX 5700 XT"},
    "amd_rx_6600":     {"label": "AMD RX 6600 (Navi23)",         "device_id": "0x73ff", "model": "AMD Radeon RX 6600"},
    "amd_rx_6700xt":   {"label": "AMD RX 6700 XT (Navi22)",      "device_id": "0x73df", "model": "AMD Radeon RX 6700 XT"},
    "amd_rx_6800xt":   {"label": "AMD RX 6800 XT (Navi21)",      "device_id": "0x73bf", "model": "AMD Radeon RX 6800 XT"},
    "amd_rx_7900xt":   {"label": "AMD RX 7900 XT (Navi31)",      "device_id": "0x744c", "model": "AMD Radeon RX 7900 XT"},
    "amd_vega_64":     {"label": "AMD Vega 64 (Vega20)",         "device_id": "0x66af", "model": "AMD Radeon RX Vega 64"},
    "nvidia_disabled": {"label": "NVIDIA 独显（禁用，用核显）",   "device_id": "",      "model": "NVIDIA（需 -wegnoegpu 禁用）"},
}

# ─────────────────────────────────────────────
#  EFI 目录结构 & 默认 config.plist
# ─────────────────────────────────────────────
OC_STRUCTURE = [
    "EFI/BOOT", "EFI/OC", "EFI/OC/ACPI", "EFI/OC/Drivers",
    "EFI/OC/Kexts", "EFI/OC/Resources/Audio", "EFI/OC/Resources/Font",
    "EFI/OC/Resources/Image", "EFI/OC/Resources/Label", "EFI/OC/Tools",
]

DEFAULT_CONFIG = {
    "ACPI": {"Add": [], "Delete": [], "Patch": [],
             "Quirks": {"FadtEnableReset": False, "NormalizeHeaders": False,
                        "RebaseRegions": False, "ResetHwSig": False,
                        "ResetLogoStatus": True, "SyncTableIds": False}},
    "Booter": {"MmioWhitelist": [], "Patch": [],
               "Quirks": {
                   "AllowRelocationBlock": False, "AvoidRuntimeDefrag": True,
                   "DevirtualiseMmio": False, "DisableSingleUser": False,
                   "DisableVariableWrite": False, "DiscardHibernateMap": False,
                   "EnableSafeModeSlide": True, "EnableWriteUnprotector": False,
                   "ForceBooterSignature": False, "ForceExitBootServices": False,
                   "ProtectMemoryRegions": False, "ProtectSecureBoot": False,
                   "ProtectUefiServices": False, "ProvideCustomSlide": True,
                   "ProvideMaxSlide": 0, "RebuildAppleMemoryMap": True,
                   "ResizeAppleGpuBars": -1, "SetupVirtualMap": True,
                   "SignalAppleOS": False, "SyncRuntimePermissions": True}},
    "DeviceProperties": {"Add": {}, "Delete": {}},
    "Kernel": {
        "Add": [], "Block": [], "Force": [], "Patch": [],
        "Emulate": {"Cpuid1Data": b"", "Cpuid1Mask": b"",
                    "DummyPowerManagement": False, "MaxKernel": "", "MinKernel": ""},
        "Quirks": {
            "AppleCpuPmCfgLock": False, "AppleXcpmCfgLock": False,
            "AppleXcpmExtraMsrs": False, "AppleXcpmForceBoost": False,
            "CustomSMBIOSGuid": False, "DisableIoMapper": True,
            "DisableIoMapperMapping": False, "DisableLinkeditJettison": True,
            "DisableRtcChecksum": False, "ExtendBTFeatureFlags": False,
            "ForceAquantiaEthernet": False, "ForceSecureBootScheme": False,
            "IncreasePciBarSize": False, "LapicKernelPanic": False,
            "LegacyCommpage": False, "PanicNoKextDump": True,
            "PowerTimeoutKernelPanic": True, "ProvideCurrentCpuInfo": False,
            "SetApfsTrimTimeout": -1, "ThirdPartyDrives": False,
            "XhciPortLimit": False},
        "Scheme": {"CustomKernel": False, "FuzzyMatch": True,
                   "KernelArch": "Auto", "KernelCache": "Auto"}},
    "Misc": {
        "BlessOverride": [], "Entries": [], "Tools": [],
        "Boot": {
            "ConsoleAttributes": 0, "HibernateMode": "None",
            "HibernateSkipsPicker": True, "HideAuxiliary": True,
            "LauncherOption": "Disabled", "LauncherPath": "Default",
            "PickerAttributes": 17, "PickerAudioAssist": False,
            "PickerMode": "External", "PickerVariant": "Auto",
            "PollAppleHotKeys": False, "ShowPicker": True,
            "TakeoffDelay": 0, "Timeout": 5},
        "Debug": {
            "AppleDebug": False, "ApplePanic": True, "DisableWatchDog": True,
            "DisplayDelay": 0, "DisplayLevel": 2147483650,
            "LogModules": "*", "SysReport": False, "Target": 3},
        "Security": {
            "AllowSetDefault": True, "ApECID": 0, "AuthRestart": False,
            "BlacklistAppleUpdate": True, "DmgLoading": "Signed",
            "EnablePassword": False, "ExposeSensitiveData": 6,
            "HaltLevel": 2147483648, "Password": b"",
            "ScanPolicy": 0, "SecureBootModel": "Disabled", "Vault": "Optional"}},
    "NVRAM": {
        "Add": {
            "4D1EDE05-38C7-4A6A-9CC6-4BCCA8B38C14": {
                "DefaultBackgroundColor": b"\x00\x00\x00\x00", "UIScale": b"\x01"},
            "7C436110-AB2A-4BBB-A880-FE41995C9F82": {
                "boot-args": "-v keepsyms=1",
                "csr-active-config": b"\x00\x00\x00\x00",
                "prev-lang:kbd": "en-US:0", "run-efi-updater": "No"}},
        "Delete": {}, "LegacyOverwrite": False,
        "LegacySchema": {}, "WriteFlash": True},
    "PlatformInfo": {
        "Automatic": True, "CustomMemory": False,
        "Generic": {
            "AdviseFeatures": False, "MLB": "00000000000000000",
            "MaxBIOSVersion": False, "ProcessorType": 0,
            "ROM": b"\x11\x22\x33\x44\x55\x66", "SpoofVendor": True,
            "SystemMemoryStatus": "Auto", "SystemProductName": "iMacPro1,1",
            "SystemSerialNumber": "XXXXXXXXXXXX",
            "SystemUUID": "00000000-0000-0000-0000-000000000000"},
        "UpdateDataHub": True, "UpdateNVRAM": True, "UpdateSMBIOS": True,
        "UpdateSMBIOSMode": "Create", "UseRawUuidEncoding": False},
    "UEFI": {
        "APFS": {"EnableJumpstart": True, "GlobalConnect": False, "HideVerbose": True,
                 "JumpstartHotPlug": False, "MinDate": 0, "MinVersion": 0},
        "ConnectDrivers": True, "Drivers": [],
        "Input": {
            "KeyFiltering": False, "KeyForgetThreshold": 5, "KeySupport": True,
            "KeySupportMode": "Auto", "KeySwap": False, "PointerSupport": False,
            "PointerSupportMode": "ASUS", "TimerResolution": 50000},
        "Output": {
            "ClearScreenOnModeSwitch": False, "ConsoleMode": "",
            "DirectGopRendering": False, "ForceResolution": False,
            "GopPassThrough": "Disabled", "IgnoreTextInGraphics": False,
            "InitialMode": "Text", "ProvideConsoleGop": True,
            "ReplaceTabWithSpace": False, "Resolution": "Max",
            "SanitiseClearScreen": False, "TextRenderer": "BuiltinGraphics",
            "UIScale": -1, "UgaPassThrough": False},
        "ProtocolOverrides": {
            "AppleAudio": False, "AppleBootPolicy": False, "AppleDebugLog": False,
            "AppleEg2Info": False, "AppleFramebufferInfo": False,
            "AppleImageConversion": False, "AppleImg4Verification": False,
            "AppleKeyMap": False, "AppleRtcRam": False, "AppleSecureBoot": False,
            "AppleSmcIo": False, "AppleUserInterfaceTheme": False,
            "DataHub": False, "DeviceProperties": False, "FirmwareVolume": False,
            "HashServices": False, "OSInfo": False, "PciIo": False,
            "UnicodeCollation": False},
        "Quirks": {
            "ActivateHpetSupport": False, "DisableSecurityPolicy": False,
            "EnableVectorAcceleration": True, "EnableVmx": False,
            "ExitBootServicesDelay": 0, "ForceOcWriteFlash": False,
            "ForgeUefiSupport": False, "IgnoreInvalidFlexRatio": False,
            "ReleaseUsbOwnership": False, "ReloadOptionRoms": False,
            "RequestBootVarRouting": True, "ResizeGpuBars": -1,
            "ShimRetainProtocol": False, "TscSyncTimeout": 0,
            "UnblockFsConnect": False},
        "ReservedMemory": []}
}


# ─────────────────────────────────────────────
#  工具函数
# ─────────────────────────────────────────────
# GitHub Release 信息缓存：cache_key -> (写入时间, 数据)，TTL 10 分钟
# 只缓存成功结果；失败原因单独记录，供前端展示并支持重试
_github_release_cache: dict = {}
_github_release_last_error: dict = {}
_GITHUB_RELEASE_TTL = 600

# OpenCore Release 资源名匹配（获取版本信息与下载共用）
OC_RELEASE_PATTERN = r"OpenCore-[\d\.]+-RELEASE\.zip"

# HTML 抓取用的版本号正则
_re_tag_pattern = re.compile(r'/releases/tag/([^/"&\'<>\s]+)')
_re_valid_tag = re.compile(r'\d')  # 版本号

def _scrape_github_tag(repo: str, page_url: str | None = None) -> str | None:
    # 默认走当前选定节点；可传入直连 URL 作为兜底
    page_url = page_url or proxy_url(f"https://github.com/{repo}/releases/latest")
    try:
        req = urllib.request.Request(page_url, headers={
            "User-Agent": "HackEFITool/2.0",
            "Accept": "text/html",
        })
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", errors="replace")
    except Exception as e:
        log(f"HTML 抓取失败 [{repo}]: {e}", "WARN")
        return None

    # 从 HTML 中提取版本 tag
    for match in _re_tag_pattern.finditer(html):
        tag = match.group(1)
        if _re_valid_tag.search(tag):   # 必须包含数字
            log(f"HTML 抓取成功 [{repo}] → tag={tag}")
            return tag
    log(f"HTML 抓取 [{repo}] 未找到版本 tag", "WARN")
    return None

def _build_release_from_tag(repo: str, tag: str, pattern: str | None = None) -> dict:
    assets = []
    if pattern:
        # 匹配 [...] 
        vp = re.search(r'\[[^\]]+\][+*?](?:\{[^}]*\})?', pattern)
        if not vp:
            vp = re.search(r'\[[^\]]+\]', pattern)
        if vp:
            filename = pattern[:vp.start()] + tag + pattern[vp.end():]
            filename = filename.replace(r'\.', '.').replace(r'\d', '')
        else:
            filename = None
        if not filename:
            name = repo.split("/")[-1]
            filename = f"{name}-{tag}-RELEASE.zip"

        download_url = f"https://github.com/{repo}/releases/download/{tag}/{filename}"
        assets.append({
            "name": filename,
            "browser_download_url": download_url,
        })

    return {
        "tag_name": tag,
        "html_fallback": True,
        "assets": assets,
    }

def get_github_latest_release(repo: str, pattern: str | None = None,
                              force: bool = False):
    """获取 GitHub 最新 Release；缓存 TTL 内复用，force=True 时强制重新获取。

    失败结果不写入缓存，下次调用（或点「重新获取」）会立刻重试，不会卡在失败态。
    """
    cache_key = f"{repo}:{pattern or ''}"
    hit = _github_release_cache.get(cache_key)
    if force:
        _github_release_cache.pop(cache_key, None)
        log(f"GitHub Release 强制刷新: {repo}")
    elif hit and time.time() - hit[0] < _GITHUB_RELEASE_TTL:
        log(f"GitHub Release 缓存命中: {repo}")
        return hit[1]

    errors = []
    api_raw = f"https://api.github.com/repos/{repo}/releases/latest"
    html_raw = f"https://github.com/{repo}/releases/latest"
    # 版本信息获取：先按选定节点，失败再直连兜底（下载仍只走选定节点）
    api_urls = list(dict.fromkeys([proxy_url(api_raw), api_raw]))
    html_urls = list(dict.fromkeys([proxy_url(html_raw), html_raw]))
    headers = {
        "User-Agent": "HackEFITool/2.0",
        "Accept": "application/vnd.github+json",
    }

    # ── 方式1: GitHub API（信息最完整，含发布时间与完整资源列表）──
    for url in api_urls:
        log(f"GitHub [{repo}] 尝试 API: {url[:70]}")
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as r:
                remaining = r.headers.get("X-RateLimit-Remaining", "?")
                log(f"GitHub API [{repo}] 成功，剩余配额: {remaining}")
                data = json.loads(r.read().decode())
                _github_release_cache[cache_key] = (time.time(), data)
                _github_release_last_error.pop(cache_key, None)
                return data
        except urllib.error.HTTPError as e:
            log(f"GitHub API HTTP错误 [{repo}]: {e.code}", "WARN")
            errors.append(f"API HTTP {e.code}")
        except Exception as e:
            log(f"GitHub API 错误 [{repo}]: {e}", "WARN")
            errors.append(f"API 请求失败: {type(e).__name__}")

    # ── 方式2: HTML 抓取兜底 ──
    for url in html_urls:
        log(f"GitHub [{repo}] 尝试 HTML 抓取: {url[:70]}")
        tag = _scrape_github_tag(repo, url)
        if tag:
            data = _build_release_from_tag(repo, tag, pattern)
            _github_release_cache[cache_key] = (time.time(), data)
            _github_release_last_error.pop(cache_key, None)
            return data
    errors.append("HTML 抓取失败")

    # 不缓存失败，保留原因供前端提示；下次调用会立刻重试
    _github_release_last_error[cache_key] = "；".join(dict.fromkeys(errors))
    return None

def _build_download_candidates(url: str):
    """把一个 GitHub 原始链接展开成 [(下载地址, 标签), ...] 候选列表。

    只使用当前选定的节点：选定代理时仅返回代理地址；关闭（直连）时仅返回原始地址。
    不再自动轮询备用镜像，也不在代理失败后回退直连 —— 用户选了固定节点就只走那一个。
    非 GitHub 类链接不受代理影响，始终返回直连地址。"""
    proxied = proxy_url(url)
    if proxied != url:
        return [(proxied, "代理 " + urlparse(_gh_proxy_prefix).netloc)]
    return [(url, "直连")]


# ── 加速节点可用性探测 ─────────────────────────
# 用一个稳定的小文件做探针：能取回含 "OpenCore" 的内容即视为可用
_GH_PROXY_PROBE_URL = "https://raw.githubusercontent.com/acidanthera/OpenCorePkg/master/README.md"
_GH_PROXY_PROBE_TIMEOUT = 8


def _probe_gh_proxy_node(name: str, prefix: str) -> dict:
    """单独探测一个节点；直连节点用原始 URL，其余用 prefix + 原始 URL。"""
    url = (prefix + _GH_PROXY_PROBE_URL) if prefix else _GH_PROXY_PROBE_URL
    t0 = time.monotonic()
    out = {"name": name, "prefix": prefix, "ok": False,
           "status": 0, "latency_ms": 0, "error": ""}
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "HackEFITool/2.0",
            "Accept": "*/*",
            "Range": "bytes=0-1023",
        })
        with urllib.request.urlopen(req, timeout=_GH_PROXY_PROBE_TIMEOUT) as r:
            chunk = r.read(1024)
            out["status"] = getattr(r, "status", 200) or 200
            if out["status"] < 400:
                out["ok"] = b"opencore" in chunk.lower()
                if not out["ok"]:
                    out["error"] = "响应内容不是目标文件"
            else:
                out["error"] = f"HTTP {out['status']}"
    except urllib.error.HTTPError as e:
        out["status"] = e.code
        out["error"] = f"HTTP {e.code}"
    except Exception as e:
        msg = str(e)
        out["error"] = "连接超时" if "timed out" in msg.lower() else f"{type(e).__name__}: {msg[:60]}"
    out["latency_ms"] = int((time.monotonic() - t0) * 1000)
    return out


def probe_gh_proxy_nodes() -> dict:
    """并发探测全部内置节点，返回可用性、延迟与当前节点标记。"""
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.monotonic()
    items = list(GH_PROXY_NODES.items())
    with ThreadPoolExecutor(max_workers=max(1, len(items))) as ex:
        nodes = list(ex.map(lambda kv: _probe_gh_proxy_node(kv[0], kv[1]), items))
    cur = next((k for k, v in items if v == _gh_proxy_prefix), "关闭（直连 GitHub）")
    for n in nodes:
        n["current"] = n["name"] == cur
    return {
        "probe_url": _GH_PROXY_PROBE_URL,
        "timeout": _GH_PROXY_PROBE_TIMEOUT,
        "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_ms": int((time.monotonic() - t0) * 1000),
        "current": cur,
        "available": sum(1 for n in nodes if n["ok"]),
        "total": len(nodes),
        "nodes": nodes,
    }


def download_file(url: str, dest: Path, task_id: str, expected_sha256: str = "") -> bool:
    candidates = _build_download_candidates(url)

    for dl_url, label in candidates:
        push_progress(task_id, 0, "downloading",
                      f"正在下载 {dest.name}（{label}）")
        try:
            req = urllib.request.Request(dl_url,
                                         headers={"User-Agent": "HackEFITool/2.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                total      = int(r.headers.get("Content-Length", 0))
                downloaded = 0
                sha256_ctx = hashlib.sha256()
                with open(dest, "wb") as f:
                    while True:
                        buf = r.read(65536)
                        if not buf:
                            break
                        f.write(buf)
                        sha256_ctx.update(buf)
                        downloaded += len(buf)
                        if total > 0:
                            pct = int(downloaded * 100 / total)
                            push_progress(task_id, pct, "downloading",
                                          f"{downloaded//1024} KB / {total//1024} KB ({label})")
            # SHA256 校验（有 expected_sha256 时）
            if expected_sha256:
                actual = sha256_ctx.hexdigest()
                if actual.lower() != expected_sha256.lower():
                    dest.unlink(missing_ok=True)
                    err_msg = f"⚠️ SHA256 校验失败！文件可能被篡改，已删除。\n  期望: {expected_sha256}\n  实际: {actual}"
                    push_progress(task_id, 0, "error", err_msg)
                    log(err_msg, "ERROR")
                    return False
                push_progress(task_id, 100, "done", f"下载完成（SHA256 校验通过）: {dest.name}（{label}）")
            else:
                push_progress(task_id, 100, "done", f"下载完成: {dest.name}（{label}）")
            return True
        except Exception as e:
            log(f"下载失败 [{label}] {dl_url}: {e}", "WARN")
            push_progress(task_id, 0, "error",
                          f"⚠️ {label}下载失败: {e}（可到设置里切换其他节点）")
            if dest.exists():
                dest.unlink(missing_ok=True)   # 清除不完整文件
    push_progress(task_id, 0, "error", f"下载失败（选定节点不可用，未自动尝试其他镜像）: {dest.name}")
    log(f"下载失败（选定节点）: {url}", "ERROR")
    return False

def extract_zip(src: Path, dest_dir: Path):
    """解压 ZIP 文件，逐条校验路径防止 ZIP Slip 漏洞（../../ 类路径穿越）"""
    dest_dir_resolved = dest_dir.resolve()
    with zipfile.ZipFile(src, "r") as z:
        for info in z.infolist():
            # 规范化条目名（Windows 反斜杠统一）
            safe_name = info.filename.replace("\\", "/")
            # 拼接并 resolve，检查是否在 dest_dir 内
            target = (dest_dir_resolved / safe_name).resolve()
            try:
                target.relative_to(dest_dir_resolved)
            except ValueError:
                log(f"ZIP Slip 检测到越界条目，已跳过: {info.filename}", "WARN")
                continue
            z.extract(info, dest_dir)

def _safe_path(path_str: str, must_exist: bool = False) -> Path:
    try:
        p = Path(path_str).resolve()
    except Exception:
        raise ValueError(f"无效路径: {path_str}")
    base = BASE_DIR.resolve()

    # 内部路径
    if base in p.parents or p == base:
        if must_exist and not p.exists():
            raise ValueError(f"文件不存在: {p}")
        return p

    # 外部路径：必须是绝对路径
    raw = str(path_str).replace('\\', '/')
    if not Path(path_str).is_absolute():
        raise ValueError(f"路径越界，必须在工作目录内: {p}")

    # UNC 路径（\\server\share）或 POSIX // 路径前置拒绝
    if raw.startswith('//'):
        raise ValueError(f"不允许 UNC / 网络路径: {p}")

    # 安全检查：禁止敏感系统目录
    sp = str(p).replace('\\', '/').lower()
    blocked = ['/system/', '/windows/', '/etc/', '/proc/', '/sys/', '/dev/']
    if any(sp.startswith(b) for b in blocked):
        raise ValueError(f"不允许访问系统目录: {p}")

    if must_exist and not p.exists():
        raise ValueError(f"文件不存在: {p}")
    return p

def read_plist(path: Path):
    import sys
    old_limit = sys.getrecursionlimit()
    try:
        sys.setrecursionlimit(2000)
        with open(path, "rb") as f:
            return plistlib.load(f)
    except RecursionError:
        raise ValueError("plist 嵌套层级过深，拒绝解析")
    except Exception:
        raise
    finally:
        sys.setrecursionlimit(old_limit)

def write_plist(path: Path, data: dict):
    with open(path, "wb") as f:
        plistlib.dump(data, f, fmt=plistlib.FMT_XML, sort_keys=True)

def plist_to_json_safe(obj):
    if isinstance(obj, dict):
        return {k: plist_to_json_safe(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [plist_to_json_safe(i) for i in obj]
    elif isinstance(obj, bytes):
        return {"__type": "data", "hex": obj.hex()}
    elif isinstance(obj, bool):
        return obj
    elif isinstance(obj, (int, float, str)):
        return obj
    elif isinstance(obj, datetime):
        return {"__type": "date", "value": obj.isoformat()}
    return str(obj)

def json_safe_to_plist(obj):
    if isinstance(obj, dict):
        if obj.get("__type") == "data":
            return bytes.fromhex(obj["hex"])
        if obj.get("__type") == "date":
            return datetime.fromisoformat(obj["value"])
        return {k: json_safe_to_plist(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [json_safe_to_plist(i) for i in obj]
    return obj

def create_efi_structure(target_dir: Path):
    for folder in OC_STRUCTURE:
        (target_dir / folder).mkdir(parents=True, exist_ok=True)
    cfg = target_dir / "EFI" / "OC" / "config.plist"
    write_plist(cfg, DEFAULT_CONFIG)
    return cfg

def list_kexts_in_dir(directory: Path):
    return [str(p.relative_to(directory))
            for p in sorted(directory.rglob("*.kext")) if p.is_dir()]

def get_disk_info():
    info = {}
    try:
        total, used, free = shutil.disk_usage(str(BASE_DIR))
        info["base_dir"]      = str(BASE_DIR)
        # 使用 1024**3 (二进制 GiB) 而非 1e9 (十进制 GB)，与 Windows 资源管理器显示一致
        _GB = 1024 ** 3
        info["disk_total_gb"] = round(total / _GB, 2)
        info["disk_free_gb"]  = round(free  / _GB, 2)
        info["disk_used_gb"]  = round(used  / _GB, 2)
    except Exception:
        pass
    return info


# ─────────────────────────────────────────────
#  macrecovery 集成
# ─────────────────────────────────────────────

# macOS 版本 board-id / MLB 映射
MACOS_PRODUCTS = [
    {"name": "High Sierra (10.13)",          "b": "Mac-7BA5B2D9E42DDD94", "m": "00000000000J80300",  "os_type": "default"},
    {"name": "Mojave (10.14)",               "b": "Mac-7BA5B2DFE22DDD8C", "m": "00000000000KXPG00",  "os_type": "default"},
    {"name": "Catalina (10.15)",             "b": "Mac-00BE6ED71E35EB86", "m": "00000000000000000",  "os_type": "default"},
    {"name": "Big Sur (11)",                 "b": "Mac-2BD1B31983FE1663", "m": "00000000000000000",  "os_type": "default"},
    {"name": "Monterey (12)",                "b": "Mac-B809C3757DA9BB8D", "m": "00000000000000000",  "os_type": "latest"},
    {"name": "Ventura (13)",                 "b": "Mac-4B682C642B45593E", "m": "00000000000000000",  "os_type": "latest"},
    {"name": "Sonoma (14)",                  "b": "Mac-827FAC58A8FDFA22", "m": "00000000000000000",  "os_type": "default"},
    {"name": "Sequoia (15)",                 "b": "Mac-7BA5B2D9E42DDD94", "m": "00000000000000000",  "os_type": "latest"},
    {"name": "Tahoe (26)",                   "b": "Mac-CFF7D910A743CAAF", "m": "00000000000000000",  "os_type": "latest"},
]

# ─── 常量 ───
_MLB_ZERO    = "00000000000000000"
_TYPE_SID    = 16
_TYPE_K      = 64
_TYPE_FG     = 64
_INFO_PRODUCT    = "AP"
_INFO_IMAGE_LINK = "AU"
_INFO_IMAGE_HASH = "AH"
_INFO_IMAGE_SESS = "AT"
_INFO_SIGN_LINK  = "CU"
_INFO_SIGN_HASH  = "CH"
_INFO_SIGN_SESS  = "CT"
_INFO_REQUIRED   = [_INFO_PRODUCT, _INFO_IMAGE_LINK, _INFO_IMAGE_HASH,
                    _INFO_IMAGE_SESS, _INFO_SIGN_LINK, _INFO_SIGN_HASH, _INFO_SIGN_SESS]

_Apple_EFI_ROM_public_key_1 = 0xC3E748CAD9CD384329E10E25A91E43E1A762FF529ADE578C935BDDF9B13F2179D4855E6FC89E9E29CA12517D17DFA1EDCE0BEBF0EA7B461FFE61D94E2BDF72C196F89ACD3536B644064014DAE25A15DB6BB0852ECBD120916318D1CCDEA3C84C92ED743FC176D0BACA920D3FCF3158AFF731F88CE0623182A8ED67E650515F75745909F07D415F55FC15A35654D118C55A462D37A3ACDA08612F3F3F6571761EFCCBCC299AEE99B3A4FD6212CCFFF5EF37A2C334E871191F7E1C31960E010A54E86FA3F62E6D6905E1CD57732410A3EB0C6B4DEFDABE9F59BF1618758C751CD56CEF851D1C0EAA1C558E37AC108DA9089863D20E2E7E4BF475EC66FE6B3EFDCF

_ChunkListHeader = struct.Struct("<4sIBBBxQQQ")
_Chunk           = struct.Struct("<I32s")


def _mac_generate_id(id_type, id_value=None):
    return id_value or "".join(random.choices(string.hexdigits[:16].upper(), k=id_type))


def _mac_run_query(url, headers, post=None, raw=False, timeout=30):
    if post is not None:
        data = "\n".join(entry + "=" + post[entry] for entry in post).encode()
    else:
        data = None
    req = urllib.request.Request(url=url, headers=headers, data=data)
    try:
        response = urllib.request.urlopen(req, timeout=timeout)
        if raw:
            return response
        return dict(response.info()), response.read()
    except Exception as e:
        raise RuntimeError(f"网络请求失败: {e}  URL={url}") from e


def _mac_get_session():
    headers = {
        "Host": "osrecovery.apple.com",
        "Connection": "close",
        "User-Agent": "InternetRecovery/1.0",
    }
    hdrs, _ = _mac_run_query("https://osrecovery.apple.com/", headers)
    for header in hdrs:
        if header.lower() == "set-cookie":
            for cookie in hdrs[header].split("; "):
                if cookie.startswith("session="):
                    return cookie
    raise RuntimeError("未能从 Apple 服务器获取 session")


def _mac_get_image_info(session, bid, mlb=_MLB_ZERO, os_type="default"):
    headers = {
        "Host": "osrecovery.apple.com",
        "Connection": "close",
        "User-Agent": "InternetRecovery/1.0",
        "Cookie": session,
        "Content-Type": "text/plain",
    }
    post = {
        "cid": _mac_generate_id(_TYPE_SID),
        "sn":  mlb,
        "bid": bid,
        "k":   _mac_generate_id(_TYPE_K),
        "fg":  _mac_generate_id(_TYPE_FG),
        "os":  os_type,
    }
    url = "https://osrecovery.apple.com/InstallationPayload/RecoveryImage"
    _, output = _mac_run_query(url, headers, post)
    info = {}
    for line in output.decode("utf-8").split("\n"):
        try:
            k, v = line.split(": ", 1)
            info[k] = v
        except ValueError:
            continue
    for k in _INFO_REQUIRED:
        if k not in info:
            raise RuntimeError(f"Apple 服务器响应缺少字段: {k}")
    return info


def _mac_save_image(url, sess, outdir: Path, filename: str = "",
                    progress_cb=None, label: str = "文件"):
    from urllib.parse import urlparse as _urlparse
    purl = _urlparse(url)
    outdir.mkdir(parents=True, exist_ok=True)
    fname = filename or os.path.basename(purl.path)
    dest  = outdir / fname

    # 先做一次 HEAD 请求获取文件总大小
    def _make_headers(offset=0):
        h = {
            "Host":       purl.hostname,
            "User-Agent": "InternetRecovery/1.0",
            "Cookie":     "AssetToken=" + sess,
        }
        if offset > 0:
            h["Range"] = f"bytes={offset}-"
        return h

    # 获取总大小（允许失败）
    total = -1
    try:
        req_head = urllib.request.Request(url, headers=_make_headers(), method="HEAD")
        with urllib.request.urlopen(req_head, timeout=30) as r:
            cl = r.headers.get("Content-Length")
            if cl:
                total = int(cl)
    except Exception:
        pass

    if progress_cb:
        progress_cb(0, f"开始下载 {label}...")

    MAX_RETRIES = 5
    size = dest.stat().st_size if dest.exists() else 0  # 支持从断点继续

    for attempt in range(MAX_RETRIES):
        if size > 0 and total > 0 and size >= total:
            break  # 已完整
        try:
            hdrs = _make_headers(offset=size)
            response = _mac_run_query(url, hdrs, raw=True, timeout=300)
            # 检查是否支持续传：只有 206 才是从 Range 偏移处返回的部分内容
            status = getattr(response, "status", 200)
            if size > 0 and status != 206:
                size = 0  # 服务器未按 Range 返回，丢掉已下载的部分，重头写
                dest.unlink(missing_ok=True)
                if progress_cb:
                    progress_cb(-1, f"{label}: 服务器不支持断点续传，重新下载...")
            mode = "ab" if size > 0 else "wb"
            with open(dest, mode) as fh:
                while True:
                    chunk = response.read(1 << 20)  # 1 MB
                    if not chunk:
                        break
                    fh.write(chunk)
                    size += len(chunk)
                    if progress_cb and total > 0:
                        pct = min(99, int(size / total * 100))
                        mb_done  = size  / (1 << 20)
                        mb_total = total / (1 << 20)
                        progress_cb(pct, f"{label}: {mb_done:.1f}/{mb_total:.1f} MB ({pct}%)")
                    elif progress_cb:
                        mb_done = size / (1 << 20)
                        progress_cb(-1, f"{label}: {mb_done:.1f} MB 已下载...")
            # 判断是否下载完整
            if total > 0 and size >= total:
                break
            if total < 0:
                break  # 不知道总大小，当作完成
            # 未完整，准备重试
            if attempt < MAX_RETRIES - 1 and progress_cb:
                progress_cb(-1, f"{label}: 连接中断，第 {attempt+2} 次续传 ({size/(1<<20):.1f}/{total/(1<<20):.1f} MB)...")
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                if progress_cb:
                    progress_cb(-1, f"{label}: 第 {attempt+1} 次出错，正在重试... ({e})")
            else:
                raise

    if total > 0 and size < total:
        raise RuntimeError(f"{label} 下载不完整: {size/(1<<20):.1f}/{total/(1<<20):.1f} MB，已用尽 {MAX_RETRIES} 次重试")

    if progress_cb:
        progress_cb(100, f"{label} 下载完成 → {dest.name}")
    return dest


def _mac_verify_chunklist(cnkpath: Path):
    """校验 chunklist，返回 (chunk_size, sha256) 生成器"""
    with open(cnkpath, "rb") as f:
        hctx = hashlib.sha256()
        data = f.read(_ChunkListHeader.size)
        hctx.update(data)
        magic, header_size, file_ver, chunk_method, sig_method, \
            chunk_count, chunk_off, sig_off = _ChunkListHeader.unpack(data)
        assert magic == b"CNKL"
        assert file_ver == 1 and chunk_method == 1
        assert sig_method in [1, 2]
        for _ in range(chunk_count):
            d = f.read(_Chunk.size)
            hctx.update(d)
            csz, csha = _Chunk.unpack(d)
            yield csz, csha
        digest = hctx.digest()
        if sig_method == 1:
            raw = f.read(256)
            sig = int.from_bytes(raw, "little")
            plain = int(
                f'0x1{"f"*404}003031300d060960864801650304020105000420{"0"*64}', 16
            ) | int.from_bytes(digest, "big")
            assert pow(sig, 0x10001, _Apple_EFI_ROM_public_key_1) == plain
        elif sig_method == 2:
            raw = f.read(32)
            assert raw == digest


def _mac_verify_image(dmgpath: Path, cnkpath: Path, progress_cb=None):
    total_chunks = sum(1 for _ in _mac_verify_chunklist(cnkpath))
    with open(dmgpath, "rb") as dmgf:
        for idx, (csz, csha) in enumerate(_mac_verify_chunklist(cnkpath), 1):
            if progress_cb:
                pct = int(idx / total_chunks * 100)
                progress_cb(pct, f"校验块 {idx}/{total_chunks}")
            chunk = dmgf.read(csz)
            if len(chunk) != csz:
                raise RuntimeError(f"块 {idx} 大小不符")
            if hashlib.sha256(chunk).digest() != csha:
                raise RuntimeError(f"块 {idx} SHA256 校验失败")
        # 数据区之后可能还有 UDIF 尾部结构：嵌入 XML plist 元数据 + 末尾 512 字节 koly trailer。
        # chunklist 只描述数据区、不含这段结构，属正常情况，应放行。
        # 判定依据 UDIF 规范：文件末尾固定 512 字节以魔数 b"koly" 开头。
        # 若尾部不是合法 koly trailer（例如被拼接了额外数据），仍判定为异常。
        if dmgf.read(1) != b"":
            dmgf.seek(-512, 2)
            if dmgf.read(4) != b"koly":
                raise RuntimeError("镜像文件大于 chunklist 描述（且缺少 UDIF koly trailer）")


def macrecovery_download(board_id: str, mlb: str, os_type: str,
                         outdir: Path, progress_cb=None):
    if progress_cb:
        progress_cb(2, "正在连接 Apple 服务器...")
    session = _mac_get_session()

    if progress_cb:
        progress_cb(5, "正在获取镜像信息...")
    info = _mac_get_image_info(session, bid=board_id, mlb=mlb, os_type=os_type)

    product = info.get(_INFO_PRODUCT, "Unknown")
    if progress_cb:
        progress_cb(8, f"产品标识: {product}，开始下载 chunklist...")

    #下载 chunklist（小文件，0-20%）
    cnk_path = _mac_save_image(
        info[_INFO_SIGN_LINK], info[_INFO_SIGN_SESS],
        outdir, "",
        progress_cb=lambda p, d: progress_cb(8 + int(p * 0.12), d) if progress_cb else None,
        label="chunklist",
    )

    #下载 DMG（大文件，20-90%）
    dmg_path = _mac_save_image(
        info[_INFO_IMAGE_LINK], info[_INFO_IMAGE_SESS],
        outdir, "",
        progress_cb=lambda p, d: progress_cb(20 + int(p * 0.70), d) if progress_cb else None,
        label="BaseSystem.dmg",
    )

    #校验（90-99%）
    if progress_cb:
        progress_cb(91, "正在校验镜像完整性...")
    try:
        _mac_verify_image(dmg_path, cnk_path,
            progress_cb=lambda p, d: progress_cb(91 + int(p * 0.08), d) if progress_cb else None)
    except Exception as e:
        if progress_cb:
            progress_cb(95, f"⚠️ 校验警告（镜像已保存）: {e}")
        log(f"macOS 镜像校验警告: {e}", "WARN")

    return dmg_path, cnk_path


# ─────────────────────────────────────────────
#  Recovery 镜像使用说明（独立页面）
# ─────────────────────────────────────────────
_RECOVERY_GUIDE_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>macOS Recovery 镜像使用说明 — Hackintosh EFI Configurator</title>
<link rel="icon" type="image/png" href="/Image/logo-64.png">
<style>  /* ── 设计令牌（与主页面统一：emil-design-eng / apple-design） ── */
  :root{
    --ease-out:cubic-bezier(0.23,1,0.32,1);
    --ease-in-out:cubic-bezier(0.77,0,0.175,1);
    --dur-press:140ms;--dur-ui:180ms;
    --shadow-sm:0 1px 2px rgba(0,0,0,.28);
    --shadow-md:0 4px 14px rgba(0,0,0,.30);
    /* 中性 ramp（ink）：chrome 安静，丰富度留给目录树与步骤内容 */
    --bg:#0b0d14;--bg2:#11141c;--bg3:#07080d;--bg4:#1a1e28;
    --text:#eef0f5;--text2:#a3a9b8;--text3:#7a8296;
    --border:rgba(238,240,245,.08);
    --accent:#00d4aa;--on-accent:#07120e;
    --danger:#e5484d;--warn:#d6a94a;
    --hl:var(--accent);--hl2:var(--text2);
    --code-bg:var(--bg4);--pre-bg:var(--bg2);--pre-border:var(--border);
    --font-ui:"Noto Sans SC","PingFang SC","Microsoft YaHei",'Segoe UI',system-ui,sans-serif;
    --mono:"JetBrains Mono","Cascadia Code",Consolas,"Noto Sans SC",monospace;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:var(--font-ui);
       font-optical-sizing:auto;background:var(--bg);color:var(--text);line-height:1.7;letter-spacing:0;line-break:strict;
       font-variant-numeric:tabular-nums;padding:24px;max-width:896px;margin:0 auto}
  h1{text-align:center;color:var(--text);margin-bottom:8px;font-size:1.5rem;font-weight:600;line-height:1.3;letter-spacing:0;text-wrap:balance}
  h2{color:var(--text);margin-top:32px;margin-bottom:12px;font-size:1.125rem;font-weight:600;line-height:1.4;border-bottom:1px solid var(--border);padding-bottom:8px;letter-spacing:0;text-wrap:balance}
  h3{color:var(--text2);margin-top:16px;margin-bottom:8px;font-size:.875rem;font-weight:500;line-height:1.5}
  p{margin-bottom:12px;font-size:.875rem;color:var(--text2)}
  code{background:var(--code-bg);color:var(--accent);padding:2px 4px;border-radius:4px;font-size:.75rem;font-family:var(--mono)}
  pre{background:var(--pre-bg);border:1px solid var(--pre-border);border-radius:8px;padding:16px;overflow-x:auto;margin:12px 0;box-shadow:var(--shadow-sm)}
  pre code{background:none;color:var(--text2);padding:0;font-size:.75rem}
  .tip{background:var(--bg2);border:1px solid var(--border);border-left:3px solid var(--accent);border-radius:8px;padding:12px 16px;margin:12px 0}
  .tip-title{color:var(--accent);font-weight:500;font-size:.875rem;margin-bottom:4px}
  .warn{background:var(--bg2);border:1px solid var(--border);border-left:3px solid var(--warn);border-radius:8px;padding:12px 16px;margin:12px 0}
  .warn-title{color:var(--warn);font-weight:500;font-size:.875rem;margin-bottom:4px}
  .step{display:flex;gap:12px;margin:16px 0;align-items:flex-start}
  /* 签名细节：等宽 keycap 承载步骤号，与主页面键名样式一致 */
  .step-num{background:var(--bg4);color:var(--accent);border:1px solid var(--border);width:28px;height:28px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-weight:400;font-size:.875rem;flex-shrink:0;margin-top:4px}
  .step-body{flex:1}
  .tree{font-family:var(--mono);font-size:.75rem;color:var(--text2);line-height:1.8;white-space:pre}
  .tree .dir{color:var(--text);font-weight:500}
  .tree .file{color:var(--text2)}
  .tree .hl{color:var(--accent);font-weight:500}
  .back{text-align:center;margin-top:24px}
  /* 返回按钮：明确属性 + 按压反馈，动效可中断 */
  .back a{display:inline-block;background:var(--accent);color:var(--on-accent);text-decoration:none;padding:8px 20px;border-radius:8px;font-size:.875rem;font-weight:500;
    box-shadow:var(--shadow-sm);
    transition:transform var(--dur-press) var(--ease-out),opacity var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out)}
  .back a:active{transform:scale(.97)}
  @media (hover:hover) and (pointer:fine){
    .back a:hover{opacity:.85;box-shadow:var(--shadow-md)}
  }
  /* 减少动态效果：保留透明度过渡，去掉位移 */
  @media (prefers-reduced-motion:reduce){
    .back a:active{transform:none}
    .back a{transition-duration:.01ms}
  }
  /* ── Liquid Glass（说明页：柔和折射底 + 内容卡玻璃 + 圆滑控件） ── */
  :root{
    --glass-blur:blur(16px) saturate(150%);
    --glass-surface:rgba(22,26,36,.58);
    --glass-border:rgba(255,255,255,.11);
    --glass-hi:rgba(255,255,255,.11);
    --glass-hi-grad:rgba(255,255,255,.08);
    --glass-shadow:0 10px 28px rgba(0,0,0,.24);
    --glass-glow-a:rgba(0,212,170,.09);
    --glass-glow-b:rgba(94,124,226,.08);
  }
  body{background-image:radial-gradient(1000px 560px at 6% -10%,var(--glass-glow-a),transparent 62%),
                        radial-gradient(860px 660px at 100% 6%,var(--glass-glow-b),transparent 60%);
    background-attachment:fixed}
  pre,.tip,.warn{background:var(--glass-surface);border-color:var(--glass-border);border-radius:14px;
    box-shadow:inset 0 1px 0 var(--glass-hi),var(--glass-shadow);
    -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
  .step-num{border-radius:9px}
  /* 返回按钮是实色 accent 主按钮，只留 1px 细高光 */
  .back a{border-radius:999px;background-image:none;
    box-shadow:inset 0 1px 0 var(--glass-hi),var(--glass-shadow)}
/* ── unslop polish（第二轮：沿用既有方向，只收敛审计发现的离群处） ── */
/* Color：提示框彩色边改为 accent hairline，语义交给标题文字 */
.tip,.warn{border-left-width:1px}
</style>
</head>
<body>

<h1>macOS Recovery 镜像使用说明</h1>
<p style="text-align:center;color:var(--text3);font-size:.82rem">
  本工具下载的 Recovery 镜像可用于通过 OpenCore 引导安装 macOS
</p>

<h2>下载后的文件结构</h2>
<p>下载完成后，文件保存在工具目录下的 <code>macOS/</code> 文件夹中，结构如下：</p>
<pre class="tree"><span class="dir">HackintoshEFI/</span>
└── <span class="dir">macOS/</span>
    └── <span class="dir">macOS_Tahoe_(26)/</span>          <span style="color:var(--text3)">← 外层文件夹（区分版本）</span>
        └── <span class="dir hl">com.apple.recovery.boot/</span>  <span style="color:var(--text3)">← 恢复镜像文件夹</span>
            ├── <span class="file">BaseSystem.dmg</span>          <span style="color:var(--text3)">← Recovery 主镜像</span>
            └── <span class="file">BaseSystem.chunklist</span>    <span style="color:var(--text3)">← 校验文件</span></pre>

<div class="tip">
  <div class="tip-title">文件夹说明</div>
  <p style="margin:0">外层文件夹（如 <code>macOS_Tahoe_(26)</code>）仅用于在本地区分不同版本的镜像。<strong>实际需要使用的是里面的 <code>com.apple.recovery.boot</code> 文件夹</strong>。</p>
</div>

<h2>如何使用 Recovery 镜像</h2>

<div class="step">
  <div class="step-num">1</div>
  <div class="step-body">
    <h3>准备一个 FAT32 分区的 U 盘</h3>
    <p>你需要一个至少 <strong>4GB</strong> 的 U 盘，格式化为 <strong>FAT32</strong> 分区（在 Windows 上可用 <code>diskpart</code> 或磁盘管理工具格式化）。</p>
    <p>这个 U 盘上将同时存放 <strong>EFI 文件夹</strong>（OpenCore 引导）和 <strong>com.apple.recovery.boot 文件夹</strong>（恢复镜像）。</p>
  </div>
</div>

<div class="step">
  <div class="step-num">2</div>
  <div class="step-body">
    <h3>将 EFI 和恢复镜像放入 U 盘</h3>
    <p>U 盘根目录的结构应该如下：</p>
    <pre class="tree"><span class="dir">U盘根目录 (FAT32):</span>
├── <span class="dir">EFI/</span>
│   ├── <span class="dir">BOOT/</span>
│   │   └── <span class="file">BOOTX64.efi</span>
│   └── <span class="dir">OC/</span>
│       ├── <span class="file">OpenCore.efi</span>
│       ├── <span class="dir">Drivers/</span>
│       ├── <span class="dir">Kexts/</span>
│       ├── <span class="dir">ACPI/</span>
│       └── <span class="file">config.plist</span>
└── <span class="dir hl">com.apple.recovery.boot/</span>
    ├── <span class="file">BaseSystem.dmg</span>
    └── <span class="file">BaseSystem.chunklist</span></pre>
    <p>操作方式：</p>
    <p>① 将本工具配置好的 <code>EFI</code> 文件夹整个复制到 U 盘根目录<br>
    ② 将下载的 <code>com.apple.recovery.boot</code> 文件夹整个复制到 U 盘根目录（与 <code>EFI</code> 同级）</p>
  </div>
</div>

<div class="step">
  <div class="step-num">3</div>
  <div class="step-body">
    <h3>从 U 盘启动</h3>
    <p>将 U 盘插入目标电脑，进入 BIOS 设置 U 盘为第一启动项（或按启动菜单快捷键选择 U 盘）。</p>
    <p>OpenCore 引导菜单出现后，选择 <strong>"macOS Recovery"</strong> 或 <strong>"Recovery"</strong> 选项进入恢复环境。</p>
  </div>
</div>

<div class="step">
  <div class="step-num">4</div>
  <div class="step-body">
    <h3>在恢复环境中安装 macOS</h3>
    <p>进入 macOS 恢复环境后：</p>
    <p>① 选择 <strong>"磁盘工具"</strong>，将目标硬盘格式化为 <strong>APFS</strong>（macOS 10.15+）或 <strong>Mac OS 扩展（日志式）</strong>（macOS 10.14 及以下）<br>
    ② 退出磁盘工具，选择 <strong>"安装 macOS [版本名]"</strong><br>
    ③ 按提示完成安装</p>
  </div>
</div>

<div class="step">
  <div class="step-num">5</div>
  <div class="step-body">
    <h3>安装后迁移 EFI 到硬盘</h3>
    <p>macOS 安装完成后，系统会从 U 盘的 OpenCore 引导启动。确认系统能正常进入后，将 U 盘上的 <code>EFI</code> 文件夹复制到硬盘的 EFI 分区（ESP），即可脱离 U 盘使用。</p>
    <p>在 macOS 中可用以下命令挂载 ESP：</p>
    <pre><code>sudo diskutil mount disk0s1   # disk0s1 通常是硬盘的 ESP</code></pre>
  </div>
</div>

<h2>注意事项</h2>

<div class="warn">
  <div class="warn-title">FAT32 分区限制</div>
  <p style="margin:0">FAT32 单文件最大 4GB。Recovery 的 <code>BaseSystem.dmg</code> 通常在 2-3GB 左右，不会超限。但如果你要放完整 macOS 安装镜像（InstallAssistant.pkg），请使用 exFAT 或分两个分区。</p>
</div>

<div class="warn">
  <div class="warn-title">不要修改文件名</div>
  <p style="margin:0"><code>com.apple.recovery.boot</code> 文件夹名和里面的 <code>BaseSystem.dmg</code>、<code>BaseSystem.chunklist</code> 文件名不要修改，OpenCore 依赖这些名称来识别恢复镜像。</p>
</div>

<div class="warn">
  <div class="warn-title">config.plist 需开启 Recovery 支持</div>
  <p style="margin:0">确保 <code>config.plist</code> 中 <code>Booter</code> → <code>Patch</code> 和 <code>Misc</code> → <code>Security</code> → <code>ScanPolicy</code> 没有屏蔽 Recovery。默认配置通常不需要额外调整。</p>
</div>

<h2>相关链接</h2>
<p style="font-size:.82rem">
  • <a href="https://dortania.github.io/OpenCore-Install-Guide/" target="_blank" style="color:var(--accent)">OpenCore 安装指南（官方英文）</a><br>
  • <a href="https://dortania.github.io/OpenCore-Post-Install/" target="_blank" style="color:var(--accent)">OpenCore 安装后配置指南</a>
</p>

<div class="back">
  <a href="javascript:void(0)" onclick="goHome()">← 返回主界面</a>
</div>

<script>
function goHome(){
  if (window.opener) { window.opener.focus(); window.close(); }
  else { window.location.href = '/'; }
}
</script>
</body>
</html>"""


# ─────────────────────────────────────────────
#  HTTP 处理器
# ─────────────────────────────────────────────
class EFIHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass

    def _check_token(self):
        """校验请求头中的 X-EFI-Token，不通过返回 False 并已发送 403。
        Token 仅从 Header 读取，不支持 URL query 参数（防止 Referer/历史记录泄露）。
        """
        token = self.headers.get("X-EFI-Token", "")
        if token and token == _SESSION_TOKEN:
            return True
        self._json(403, {"error": "未授权：Token 无效"})
        return False

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path
        params = urllib.parse.parse_qs(parsed.query)
        # 豁免鉴权的路径：主页、token 获取端点、图片静态资源
        # SSE (/events) 不在豁免列表，改用 URL _t 参数（EventSource 不支持自定义 Header）
        EXEMPT = {"/", "/editor", "/recovery-guide", "/api/token"}
        if path in EXEMPT or path.startswith("/Image/"):
            pass   # 豁免
        elif path == "/events":
            # EventSource 无法加 Header，仅此接口允许 URL _t 参数传 Token
            sse_tok = params.get("_t", [""])[0]
            if not sse_tok or sse_tok != _SESSION_TOKEN:
                self._json(403, {"error": "未授权：Token 无效"})
                return
        else:
            if not self._check_token():
                return
        routes = {
            "/":                   self._page_index,
            "/editor":             self._page_editor,
            "/recovery-guide":     self._page_recovery_guide,
            "/api/token":          self._api_token,
            "/api/kext/list":      self._api_kext_list,
            "/api/kext/installed": self._api_kext_installed,
            "/api/efi/structure":  self._api_efi_structure,
            "/api/plist/read":     lambda: self._api_plist_read(params),
            "/api/plist/list":     lambda: self._api_plist_list(params),
            "/api/config/read":    self._api_config_read,
            "/api/system/info":    self._api_system_info,
            "/api/tasks":          self._api_tasks,
            "/api/log":            self._api_log,
            "/events":             self._sse_stream,
            "/api/smbios/models":  lambda: self._json(200, SMBIOS_MODELS),
            "/api/macos/versions": lambda: self._json(200, MACOS_VERSIONS),
            "/api/acpi/catalog":   self._api_acpi_catalog,
            "/api/acpi/installed": self._api_acpi_installed,
            "/api/oc/releases":    lambda: self._api_oc_releases(params),
            "/api/oc/drivers":     lambda: self._json(200, OC_DRIVERS),
            "/api/oc/tools":       lambda: self._json(200, OC_TOOLS),
            "/api/drivers/config": self._api_drivers_config,
            "/api/platform/guide": lambda: self._json(200, PLATFORM_GUIDE),
            "/api/settings":       self._api_settings_get,
            "/api/settings/probe-nodes": self._api_settings_probe_nodes,
            "/api/credits":        self._api_credits,
            "/api/backup/list":    self._api_backup_list,
            "/api/backup/download": lambda: self._api_backup_download(params),
            "/api/efi/projects":   self._api_efi_projects,
            "/api/hardware/detect": self._api_hardware_detect,
            "/api/health/check":   self._api_health_check,
            "/api/kext/check-updates": self._api_kext_check_updates,
            "/api/gpu/catalog":    lambda: self._json(200, {"intel_igpu": GPU_INTEL_IGPU_TABLE, "discrete": GPU_DISCRETE_TABLE}),
            "/api/config/diff":    lambda: self._api_config_diff(params),
            "/api/efi/disks":      self._api_efi_disks,
        }
        h = routes.get(path)
        if h:
            h()
        elif path.startswith("/Image/"):
            self._serve_image(path)
        else:
            self._json(404, {"error": "Not Found"})

    def do_POST(self):
        if not self._check_token():
            return
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path
        body   = self._read_body()
        if body is None:
            return   # _read_body 已发送 413
        routes = {
            "/api/kext/download":   lambda: self._api_kext_download(body),
            "/api/kext/delete":     lambda: self._api_kext_delete(body),
            "/api/kext/import":     lambda: self._api_kext_import(body),
            "/api/kext/deploy":     lambda: self._api_kext_deploy(body),
            "/api/efi/create":      lambda: self._api_efi_create(body),
            "/api/plist/write":     lambda: self._api_plist_write(body),
            "/api/plist/node/set":  lambda: self._api_plist_node_set(body),
            "/api/plist/node/add":  lambda: self._api_plist_node_add(body),
            "/api/plist/node/del":  lambda: self._api_plist_node_del(body),
            "/api/plist/node/move": lambda: self._api_plist_node_move(body),
            "/api/config/save":     lambda: self._api_config_save(body),
            "/api/bootargs/update": lambda: self._api_bootargs_update(body),
            "/api/smbios/apply":    lambda: self._api_smbios_apply(body),
            "/api/macos/download":  lambda: self._api_macos_download(body),
            "/api/acpi/download":   lambda: self._api_acpi_download(body),
            "/api/acpi/register":   lambda: self._api_acpi_register(body),
            "/api/acpi/delete":     lambda: self._api_acpi_delete(body),
            "/api/oc/download":     lambda: self._api_oc_download(body),
            "/api/oc/install":      lambda: self._api_oc_install(body),
            "/api/drivers/apply":   lambda: self._api_drivers_apply(body),
            "/api/platform/apply":  lambda: self._api_platform_apply(body),
            "/api/settings":        lambda: self._api_settings_set(body),
            "/api/tasks/clear":     self._api_tasks_clear,
            "/api/backup/create":   lambda: self._api_backup_create(body),
            "/api/backup/restore":  lambda: self._api_backup_restore(body),
            "/api/backup/delete":   lambda: self._api_backup_delete(body),
            "/api/efi/project/create": lambda: self._api_project_create(body),
            "/api/efi/project/rename": lambda: self._api_project_rename(body),
            "/api/efi/project/clone":  lambda: self._api_project_clone(body),
            "/api/efi/project/delete": lambda: self._api_project_delete(body),
            "/api/efi/project/switch": lambda: self._api_project_switch(body),
            "/api/plist/validate":  lambda: self._api_plist_validate(body),
            "/api/efi/export":      lambda: self._api_efi_export(body),
            "/api/efi/import":      lambda: self._api_efi_import(body),
            "/api/config/sanitize": lambda: self._api_config_sanitize(body),
            "/api/gpu/properties":  lambda: self._api_gpu_properties(body),
            "/api/efi/mount":       lambda: self._api_efi_mount(body),
            "/api/efi/unmount":     lambda: self._api_efi_unmount(body),
            "/api/bootlog/analyze": lambda: self._api_bootlog_analyze(body),
        }
        h = routes.get(path)
        if h:
            h()
        else:
            self._json(404, {"error": "Not Found"})

    # ── 辅助 ──────────────────────────────────
    _MAX_BODY = 10 * 1024 * 1024   # 10 MB 请求体上限

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > self._MAX_BODY:
            self._json(413, {"error": f"请求体过大（最大 {self._MAX_BODY // 1024 // 1024} MB）"})
            return None
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def _security_headers(self):
        """统一发送安全相关 HTTP 响应头"""
        # 拒绝任何跨域访问（只允许同源，即 localhost 本页面）
        self.send_header("Access-Control-Allow-Origin", "null")
        # 禁止被 iframe 嵌套（防点击劫持）
        self.send_header("X-Frame-Options", "DENY")
        # 禁止 MIME 嗅探
        self.send_header("X-Content-Type-Options", "nosniff")
        # 禁止缓存敏感 API 响应
        self.send_header("Cache-Control", "no-store, no-cache")
        # 内容安全策略：仅允许同源脚本/样式，禁止内联（对 /api/* 生效）
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                         "connect-src 'self'; frame-ancestors 'none'")

    def _json(self, code, data):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._security_headers()
        self.end_headers()
        self.wfile.write(body)

    def _html(self, html: str):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._security_headers()
        self.end_headers()
        self.wfile.write(body)

    # ── SSE ────────────────────────────────────
    def _sse_stream(self):
        import uuid
        cid = str(uuid.uuid4())
        q: queue.Queue = queue.Queue(maxsize=200)
        with sse_lock:
            sse_clients[cid] = q
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store, no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        # SSE 仅允许同源访问，不开放跨域
        self.send_header("Access-Control-Allow-Origin", "null")
        self.end_headers()
        try:
            self.wfile.write(b"event: connected\ndata: {}\n\n")
            self.wfile.flush()
        except Exception:
            return
        try:
            while True:
                try:
                    msg = q.get(timeout=25)
                    self.wfile.write(msg.encode("utf-8"))
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
        except Exception:
            pass
        finally:
            with sse_lock:
                sse_clients.pop(cid, None)

    # ── 页面 ──────────────────────────────────
    # 页面模块按源文件 mtime 热加载：改完 .py 直接刷新浏览器即可看到新版，
    # 不必重启服务（旧进程 sys.modules 会缓存 import 结果）。
    _page_cache_lock = threading.Lock()
    _page_cache = {}

    @classmethod
    def _page_html(cls, module_name, attr):
        import importlib
        import importlib.util
        with cls._page_cache_lock:
            mod = importlib.import_module(module_name)
            src = mod.__file__ or ""
            if src.endswith((".pyc", ".pyo")):
                try:
                    src = importlib.util.source_from_cache(src)
                except Exception:
                    pass
            try:
                mtime = os.path.getmtime(src)
            except OSError:
                return getattr(mod, attr)
            hit = cls._page_cache.get(module_name)
            if hit is not None and hit[0] == mtime:
                return hit[1]
            try:
                mod = importlib.reload(mod)
            except Exception as e:
                print("[hotreload] %s reload failed: %s" % (module_name, e), file=sys.stderr)
                return hit[1] if hit else getattr(mod, attr)
            cls._page_cache[module_name] = (mtime, getattr(mod, attr))
            return cls._page_cache[module_name][1]

    def _page_index(self):
        # Token 不再嵌入 HTML，由前端主动请求 /api/token（仅本机可访问）
        self._html(self._page_html("efi_frontend", "HTML_PAGE"))

    def _page_editor(self):
        self._html(self._page_html("efi_editor_page", "EDITOR_PAGE"))

    def _page_recovery_guide(self):
        self._html(_RECOVERY_GUIDE_HTML)

    def _api_token(self):
        """返回本次会话 Token（无需鉴权，但仅 127.0.0.1 可访问）。
        前端首次加载时请求此接口，将 Token 存入 sessionStorage，之后每次请求携带。
        """
        self._json(200, {"token": _SESSION_TOKEN})

    # ── Kext ──────────────────────────────────
    def _api_kext_list(self):
        out = []
        for name, info in KEXT_CATALOG.items():
            installed = any(
                p.name == f"{name}.kext"
                for p in KEXT_DIR.rglob("*.kext") if p.is_dir()
            )
            out.append({"name": name, "desc": info["desc"],
                        "repo": info["repo"], "installed": installed})
        self._json(200, out)

    def _api_kext_installed(self):
        self._json(200, {"kexts": list_kexts_in_dir(KEXT_DIR), "dir": str(KEXT_DIR)})

    def _api_kext_download(self, body):
        name = body.get("name", "")
        if name not in KEXT_CATALOG:
            return self._json(400, {"error": f"未知 Kext: {name}"})
        info    = KEXT_CATALOG[name]
        task_id = f"kext_{name}_{int(time.time())}"
        def worker():
            try:
                # ← 传入 pattern 以便 HTML 抓取时能构造下载 URL
                release = get_github_latest_release(info["repo"],
                                                     pattern=info.get("pattern"))
                if not release:
                    push_progress(task_id, 0, "error", "无法获取 Release"); return
                pattern = re.compile(info["pattern"], re.IGNORECASE)
                asset   = next((a for a in release.get("assets", [])
                                if pattern.search(a["name"])), None)
                if not asset:
                    asset = next((a for a in release.get("assets", [])
                                  if a["name"].endswith(".zip")), None)
                if not asset:
                    push_progress(task_id, 0, "error", "无可用 ZIP"); return
                zipname = KEXT_DIR / asset["name"]
                if download_file(asset["browser_download_url"], zipname, task_id):
                    dest = KEXT_DIR / name
                    dest.mkdir(exist_ok=True)
                    extract_zip(zipname, dest)
                    zipname.unlink(missing_ok=True)
                    log(f"Kext 安装完成: {name}")
                    broadcast_event("kext_installed", {"name": name})
            except Exception as e:
                push_progress(task_id, 0, "error", str(e))
                log(traceback.format_exc(), "ERROR")
        threading.Thread(target=worker, daemon=True).start()
        self._json(200, {"task_id": task_id})

    def _api_kext_delete(self, body):
        name = body.get("name", "").strip()
        if not name:
            return self._json(400, {"error": "缺少 name"})
        # 路径穿越防护：resolve 后必须在 KEXT_DIR 内
        target = (KEXT_DIR / name).resolve()
        try:
            target.relative_to(KEXT_DIR.resolve())
        except ValueError:
            return self._json(403, {"error": "路径越界，拒绝删除"})
        if target.exists():
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
            self._json(200, {"message": f"已删除 {target.name}"})
        else:
            self._json(404, {"error": "未找到"})

    def _api_kext_import(self, body):
        """将用户本地 .kext（路径）复制到工作目录 Kexts/（来源允许任意路径，目的地严格校验）"""
        src_path = body.get("path", "").strip()
        if not src_path:
            return self._json(400, {"error": "缺少 path"})
        src = Path(src_path).resolve()
        if not src.exists():
            return self._json(404, {"error": f"路径不存在: {src_path}"})
        if not src.name.lower().endswith(".kext"):
            return self._json(400, {"error": "请选择 .kext 文件夹"})
        # 目的地路径必须在 KEXT_DIR 内（防止路径穿越写入）
        dest = (KEXT_DIR / src.name).resolve()
        try:
            dest.relative_to(KEXT_DIR.resolve())
        except ValueError:
            return self._json(403, {"error": "目标路径越界，拒绝操作"})
        try:
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(str(src), str(dest))
            log(f"Kext 导入完成: {src.name} → {dest}")
            self._json(200, {"message": f"已导入 {src.name}", "name": src.name})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_kext_deploy(self, body):
        """将 Kexts/ 下的指定 kext 复制到 EFI/OC/Kexts/"""
        name = body.get("name", "").strip()
        if not name:
            return self._json(400, {"error": "缺少 name"})
        # list_kexts_in_dir() 返回 KEXT_DIR 内的相对路径（如 "Lilu/Lilu.kext"），
        # 这是批量部署/一键注册的正常入参，必须允许；只拒绝越界、绝对路径与盘符路径。
        norm = name.replace("\\", "/")
        if norm.startswith("/") or ".." in norm.split("/") or (len(norm) > 1 and norm[1] == ":"):
            return self._json(400, {"error": "name 包含非法路径字符"})
        src = (KEXT_DIR / norm).resolve()
        try:
            src.relative_to(KEXT_DIR.resolve())
        except ValueError:
            return self._json(403, {"error": "路径越界，拒绝部署"})

        # 精确路径不存在 → 模糊搜索（适配下载 vs 导入的不同目录层级）
        if not src.is_dir():
            key = norm.lower().rstrip("/")
            leaf = key.rsplit("/", 1)[-1]
            candidates = [p for p in KEXT_DIR.rglob("*.kext") if p.is_dir()
                          and (key in str(p.relative_to(KEXT_DIR)).replace("\\", "/").lower()
                               or p.name.lower() == leaf)]
            if candidates:
                src = candidates[0]
                log(f"Kext 部署模糊匹配: {name} → {src.relative_to(KEXT_DIR)}")
            else:
                return self._json(404, {"error": f"未找到: {name}"})
        # 找当前 EFI 项目
        efi_projects = [d for d in EFI_DIR.iterdir() if d.is_dir()] if EFI_DIR.exists() else []
        efi_target   = body.get("efi_target", "")
        if efi_target:
            dest_root = EFI_DIR / efi_target / "EFI" / "OC" / "Kexts"
        elif efi_projects:
            dest_root = efi_projects[0] / "EFI" / "OC" / "Kexts"
        else:
            return self._json(404, {"error": "未找到 EFI 项目，请先创建 EFI 结构"})
        dest_root.mkdir(parents=True, exist_ok=True)
        dest = dest_root / src.name
        try:
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(str(src), str(dest))
            log(f"Kext 部署完成: {src.name} → {dest}")
            self._json(200, {"message": f"已部署 {src.name} → {dest_root}", "dest": str(dest)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── EFI 结构 ──────────────────────────────
    def _api_efi_structure(self):
        entries = []
        if EFI_DIR.exists():
            for p in sorted(EFI_DIR.rglob("*")):
                entries.append({"path": str(p.relative_to(EFI_DIR)),
                                 "is_dir": p.is_dir(),
                                 "size": p.stat().st_size if p.is_file() else 0})
        self._json(200, {"entries": entries, "root": str(EFI_DIR)})

    def _api_efi_create(self, body):
        sub = body.get("name", "MyEFI").strip()
        # 不允许路径分隔符和点点，防止在 EFI_DIR 外创建目录
        if "/" in sub or "\\" in sub or ".." in sub:
            return self._json(400, {"error": "name 包含非法路径字符"})
        target = (EFI_DIR / sub).resolve()
        # 二次验证：必须在 EFI_DIR 内
        try:
            target.relative_to(EFI_DIR.resolve())
        except ValueError:
            return self._json(403, {"error": "目标路径越界，拒绝创建"})
        try:
            cfg = create_efi_structure(target)
            log(f"EFI 结构已创建: {target}")
            self._json(200, {"message": "EFI 结构已创建", "path": str(target),
                              "config_plist": str(cfg)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── Plist ─────────────────────────────────
    def _api_plist_read(self, params):
        path_str = params.get("path", [""])[0]
        if not path_str:
            return self._json(400, {"error": "缺少 path"})
        try:
            p = _safe_path(path_str, must_exist=True)
            self._json(200, {"path": str(p), "data": plist_to_json_safe(read_plist(p))})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_plist_write(self, body):
        path_str = body.get("path", "")
        data     = body.get("data")
        if not path_str or data is None:
            return self._json(400, {"error": "缺少参数"})
        try:
            p = _safe_path(path_str)
            write_plist(p, json_safe_to_plist(data))
            self._json(200, {"message": "保存成功"})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── Plist 列举 & 节点编辑 ─────────────────
    def _api_plist_list(self, params):
        """列出 .plist 文件。可选 dir 参数指定外部目录。"""
        dir_param = params.get("dir", "")
        if dir_param:
            try:
                target_dir = _safe_path(dir_param, must_exist=True)
                if not target_dir.is_dir():
                    return self._json(400, {"error": "路径不是目录"})
            except ValueError as e:
                return self._json(400, {"error": str(e)})
        else:
            target_dir = BASE_DIR
        plists = []
        for p in sorted(target_dir.rglob("*.plist")):
            try:
                if dir_param:
                    rel = str(p.relative_to(target_dir))
                else:
                    rel = str(p.relative_to(BASE_DIR))
                plists.append({"path": str(p), "rel": rel, "size": p.stat().st_size})
            except Exception:
                pass
        self._json(200, {"plists": plists, "base_dir": str(target_dir)})

    def _api_plist_node_set(self, body):
        """修改/新增 plist 中的节点值。
        body: {path, key_path: ["NVRAM","Add","...","boot-args"], type, value}
        type: string | integer | real | boolean | data | date | array | dict
        """
        path_str  = body.get("path", "")
        key_path  = body.get("key_path", [])
        node_type = body.get("type", "string")
        value_raw = body.get("value")
        if not path_str or not key_path:
            return self._json(400, {"error": "缺少 path 或 key_path"})
        try:
            p = _safe_path(path_str, must_exist=True)
            data = read_plist(p)
            node = data
            for k in key_path[:-1]:
                if isinstance(node, list):
                    k = int(k)
                node = node[k]
            last_key = key_path[-1]
            if isinstance(node, list):
                last_key = int(last_key)
            # 类型转换
            if node_type == "boolean":
                converted = bool(value_raw) if not isinstance(value_raw, bool) else value_raw
            elif node_type == "integer":
                converted = int(value_raw)
            elif node_type == "real":
                converted = float(value_raw)
            elif node_type == "data":
                converted = bytes.fromhex(str(value_raw).replace(" ", ""))
            elif node_type == "dict":
                converted = {} if value_raw is None else value_raw
            elif node_type == "array":
                converted = [] if value_raw is None else value_raw
            else:
                converted = str(value_raw) if value_raw is not None else ""
            node[last_key] = converted
            write_plist(p, data)
            self._json(200, {"message": "节点已更新"})
        except (ValueError, KeyError, IndexError, TypeError) as e:
            self._json(400, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_plist_node_add(self, body):
        """在 dict 或 array 中新增子节点。
        body: {path, key_path, new_key, type, value}
        key_path 指向父节点；new_key 在 dict 时为键名，array 时追加可为 null。
        """
        path_str  = body.get("path", "")
        key_path  = body.get("key_path", [])
        new_key   = body.get("new_key", "New Key")
        node_type = body.get("type", "string")
        value_raw = body.get("value", "")
        if not path_str:
            return self._json(400, {"error": "缺少 path"})
        try:
            p = _safe_path(path_str, must_exist=True)
            data = read_plist(p)
            node = data
            for k in key_path:
                if isinstance(node, list):
                    k = int(k)
                node = node[k]
            # 类型转换
            if node_type == "boolean":
                converted = bool(value_raw)
            elif node_type == "integer":
                converted = int(value_raw) if value_raw != "" else 0
            elif node_type == "real":
                converted = float(value_raw) if value_raw != "" else 0.0
            elif node_type == "data":
                converted = bytes.fromhex(str(value_raw).replace(" ", "")) if value_raw else b""
            elif node_type == "dict":
                converted = {}
            elif node_type == "array":
                converted = []
            else:
                converted = str(value_raw)
            if isinstance(node, dict):
                node[new_key] = converted
            elif isinstance(node, list):
                node.append(converted)
            else:
                return self._json(400, {"error": "父节点不是 dict 或 array"})
            write_plist(p, data)
            self._json(200, {"message": "节点已添加"})
        except (ValueError, KeyError, IndexError, TypeError) as e:
            self._json(400, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_plist_node_del(self, body):
        """删除 plist 中的节点。body: {path, key_path}"""
        path_str = body.get("path", "")
        key_path = body.get("key_path", [])
        if not path_str or not key_path:
            return self._json(400, {"error": "缺少 path 或 key_path"})
        try:
            p = _safe_path(path_str, must_exist=True)
            data = read_plist(p)
            node = data
            for k in key_path[:-1]:
                if isinstance(node, list):
                    k = int(k)
                node = node[k]
            last_key = key_path[-1]
            if isinstance(node, list):
                del node[int(last_key)]
            elif isinstance(node, dict):
                del node[last_key]
            else:
                return self._json(400, {"error": "父节点不可删除子项"})
            write_plist(p, data)
            self._json(200, {"message": "节点已删除"})
        except (ValueError, KeyError, IndexError, TypeError) as e:
            self._json(400, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_plist_node_move(self, body):
        """移动/重命名 dict 中的节点。body: {path, key_path, old_key, new_key}
        也可用于 array 中的排序（from_index -> to_index）。
        """
        path_str = body.get("path", "")
        key_path = body.get("key_path", [])    # 父节点路径
        old_key  = body.get("old_key", "")
        new_key  = body.get("new_key", "")
        if not path_str or (not old_key and old_key != 0):
            return self._json(400, {"error": "缺少参数"})
        try:
            p = _safe_path(path_str, must_exist=True)
            data = read_plist(p)
            node = data
            for k in key_path:
                if isinstance(node, list):
                    k = int(k)
                node = node[k]
            if isinstance(node, dict):
                if old_key not in node:
                    return self._json(400, {"error": f"键不存在: {old_key}"})
                val = node.pop(old_key)
                node[new_key] = val
            elif isinstance(node, list):
                fi, ti = int(old_key), int(new_key)
                item = node.pop(fi)
                node.insert(ti, item)
            else:
                return self._json(400, {"error": "父节点不支持重命名/移动"})
            write_plist(p, data)
            self._json(200, {"message": "节点已更新"})
        except (ValueError, KeyError, IndexError, TypeError) as e:
            self._json(400, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_config_read(self):
        configs = list(EFI_DIR.rglob("config.plist"))
        if not configs:
            return self._json(404, {"error": "未找到 config.plist，请先创建 EFI 结构"})
        p = configs[0]
        try:
            self._json(200, {"path": str(p), "data": plist_to_json_safe(read_plist(p))})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_config_save(self, body):
        path_str = body.get("path", "")
        data     = body.get("data")
        if not path_str or data is None:
            return self._json(400, {"error": "缺少参数"})
        try:
            p = _safe_path(path_str)
            write_plist(p, json_safe_to_plist(data))
            log(f"config.plist 已保存: {path_str}")
            self._json(200, {"message": "config.plist 保存成功"})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_bootargs_update(self, body):
        path_str = body.get("path", "")
        args     = body.get("args", "")
        try:
            p = _safe_path(path_str, must_exist=True)
            data = read_plist(p)
            guid = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
            data.setdefault("NVRAM", {}).setdefault("Add", {}).setdefault(guid, {})["boot-args"] = args
            write_plist(p, data)
            log(f"boot-args 已更新: {args}")
            self._json(200, {"message": "boot-args 已更新"})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_smbios_apply(self, body):
        try:
            p = _safe_path(body.get("path", ""), must_exist=True)
            data = read_plist(p)
            g = data.setdefault("PlatformInfo", {}).setdefault("Generic", {})
            g["SystemProductName"]  = body.get("model", "iMacPro1,1")
            g["MLB"]                = body.get("mlb", "00000000000000000")
            g["SystemSerialNumber"] = body.get("serial", "XXXXXXXXXXXX")
            g["ROM"] = bytes.fromhex(
                body.get("rom", "112233445566").replace(":", "").replace(" ", ""))
            g["SystemUUID"] = body.get("uuid", "00000000-0000-0000-0000-000000000000")
            write_plist(p, data)
            log(f"SMBIOS 已应用: {g['SystemProductName']}")
            self._json(200, {"message": f"SMBIOS 已设置为 {g['SystemProductName']}"})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── ACPI ─────────────────────────────────
    def _api_acpi_catalog(self):
        out = []
        oc_bin_dir = OC_DIR / "extracted" / "Docs" / "AcpiSamples" / "Binaries"
        for name, info in ACPI_CATALOG.items():
            installed = (ACPI_DIR / info["filename"]).exists()
            entry = {"name": name, "desc": info["desc"],
                     "filename": info["filename"],
                     "platforms": info["platforms"], "installed": installed,
                     "available": info.get("available", True),
                     "unavailable_reason": info.get("unavailable_reason", ""),
                     "source": info.get("source", "url")}
            # 标记是否可从 OpenCore Release 提取（避免走代理下载）
            oc_file = oc_bin_dir / info["filename"]
            entry["oc_release_available"] = oc_file.exists()
            if info.get("source") == "opencore_release":
                entry["oc_release_path"] = info["oc_path"]
            out.append(entry)
        self._json(200, out)

    def _api_acpi_installed(self):
        files = sorted([f.name for f in ACPI_DIR.glob("*.aml")])
        self._json(200, {"files": files, "dir": str(ACPI_DIR)})

    def _api_acpi_download(self, body):
        name = body.get("name", "")
        if name not in ACPI_CATALOG:
            return self._json(400, {"error": f"未知 SSDT: {name}"})
        info    = ACPI_CATALOG[name]
        if not info.get("available", True):
            reason = info.get("unavailable_reason", "该 SSDT 暂无可靠预编译下载源")
            return self._json(400, {"error": f"{name} 不可下载：{reason}"})
        # opencore_release 源：从本地已解压的 OC Release 复制，不走网络
        if info.get("source") == "opencore_release":
            oc_file = OC_DIR / "extracted" / info["oc_path"]
            if not oc_file.exists():
                return self._json(400, {"error": f"未找到 OpenCore Release 解压文件，请先在「OpenCore .efi」页面下载并安装 OpenCore Release"})
            return self._copy_ssdt_from_oc(oc_file, info, name, "从 OpenCore Release 提取")
        # url 源：先检查 OC Release 同名文件，命中则走本地（避免消耗代理次数）
        oc_bin_dir = OC_DIR / "extracted" / "Docs" / "AcpiSamples" / "Binaries"
        oc_cached  = oc_bin_dir / info["filename"]
        if oc_cached.exists():
            return self._copy_ssdt_from_oc(oc_cached, info, name, "从 OpenCore Release 提取（避免下载）")
        # 本地无缓存，走网络下载
        task_id = f"acpi_{name}_{int(time.time())}"
        def worker():
            dest = ACPI_DIR / info["filename"]
            if download_file(info["url"], dest, task_id):
                log(f"SSDT 下载完成: {info['filename']}")
                broadcast_event("acpi_installed", {"name": name, "filename": info["filename"]})
        threading.Thread(target=worker, daemon=True).start()
        self._json(200, {"task_id": task_id})

    def _copy_ssdt_from_oc(self, oc_file, info, display_name, action_label):
        """从已解压的 OpenCore Release 复制 SSDT 到 ACPI_DIR。"""
        dest = ACPI_DIR / info["filename"]
        try:
            shutil.copy2(oc_file, dest)
            log(f"SSDT {action_label}: {info['filename']}")
            broadcast_event("acpi_installed", {"name": display_name, "filename": info["filename"]})
            return self._json(200, {"message": f"{info['filename']} {action_label}完成"})
        except Exception as e:
            return self._json(500, {"error": str(e)})

    def _api_acpi_register(self, body):
        """将 SSDT .aml 注册到 ACPI.Add 并复制到 EFI/OC/ACPI/"""
        config_path = body.get("config_path", "")
        filenames   = body.get("filenames", [])
        if isinstance(filenames, str):
            filenames = [filenames]
        try:
            p = _safe_path(config_path, must_exist=True)
        except ValueError as e:
            return self._json(403, {"error": str(e)})
        try:
            data     = read_plist(p)
            acpi_add = data.setdefault("ACPI", {}).setdefault("Add", [])
            efi_acpi = p.parent / "ACPI"
            efi_acpi.mkdir(exist_ok=True)
            added = []
            for filename in filenames:
                # filename 只允许纯文件名，不允许路径分隔符
                if "/" in filename or "\\" in filename or ".." in filename:
                    log(f"SSDT 文件名非法，跳过: {filename}", "WARN")
                    continue
                src = (ACPI_DIR / filename).resolve()
                try:
                    src.relative_to(ACPI_DIR.resolve())
                except ValueError:
                    log(f"SSDT 路径越界，跳过: {filename}", "WARN")
                    continue
                if not src.exists():
                    log(f"SSDT 文件不存在，跳过: {filename}", "WARN")
                    continue
                shutil.copy2(src, efi_acpi / filename)
                if not any(e.get("Path") == filename for e in acpi_add):
                    comment = next((info.get("comment", "") for info in ACPI_CATALOG.values()
                                    if info["filename"] == filename), "")
                    acpi_add.append({"Comment": comment, "Enabled": True, "Path": filename})
                    added.append(filename)
            write_plist(p, data)
            log(f"ACPI.Add 已注册: {added}")
            self._json(200, {"message": f"已注册 {len(added)} 个 SSDT，已复制到 EFI/OC/ACPI/",
                              "added": added})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_acpi_delete(self, body):
        filename = body.get("filename", "").strip()
        if not filename:
            return self._json(400, {"error": "缺少 filename"})
        # 路径穿越防护：resolve 后必须在 ACPI_DIR 内
        target = (ACPI_DIR / filename).resolve()
        try:
            target.relative_to(ACPI_DIR.resolve())
        except ValueError:
            return self._json(403, {"error": "路径越界，拒绝删除"})
        if target.exists():
            target.unlink()
            log(f"SSDT 已删除: {target.name}")
            self._json(200, {"message": f"已删除 {target.name}"})
        else:
            self._json(404, {"error": "文件不存在"})

    # ── OpenCore .efi ─────────────────────────
    def _api_oc_releases(self, params=None):
        """返回 OpenCore 最新版本；?refresh=1 强制重新获取，不受缓存影响。"""
        params = params or {}
        refresh = params.get("refresh", [""])[0].lower() in ("1", "true", "yes")
        cache_key = f"acidanthera/OpenCorePkg:{OC_RELEASE_PATTERN}"
        cached = not refresh and cache_key in _github_release_cache and \
            time.time() - _github_release_cache[cache_key][0] < _GITHUB_RELEASE_TTL
        release = get_github_latest_release("acidanthera/OpenCorePkg",
                                            pattern=OC_RELEASE_PATTERN,
                                            force=refresh)
        if not release:
            return self._json(500, {
                "error": "无法获取 OpenCore Release",
                "detail": _github_release_last_error.get(cache_key, "未知原因"),
                "can_retry": True,
            })
        assets = [{"name": a["name"], "size": a.get("size", 0),
                   "url": a["browser_download_url"]}
                  for a in release.get("assets", [])
                  if a.get("name", "").endswith(".zip") and "RELEASE" in a.get("name", "")]
        self._json(200, {"tag": release.get("tag_name", ""),
                          "assets": assets,
                          "published_at": release.get("published_at", ""),
                          "cached": bool(cached),
                          "fetched_at": datetime.now().strftime("%H:%M:%S")})

    def _api_oc_download(self, body):
        """下载 OpenCore Release ZIP 并解压"""
        task_id = f"oc_dl_{int(time.time())}"
        def worker():
            push_progress(task_id, 0, "fetching", "正在获取 OpenCore 版本信息…")
            release = get_github_latest_release("acidanthera/OpenCorePkg",
                                                 pattern=OC_RELEASE_PATTERN)
            if not release:
                push_progress(task_id, 0, "error", "无法获取 Release"); return
            tag   = release.get("tag_name", "")
            asset = next((a for a in release.get("assets", [])
                          if "RELEASE" in a["name"] and a["name"].endswith(".zip")), None)
            if not asset:
                push_progress(task_id, 0, "error", "未找到 RELEASE ZIP"); return
            dest = OC_DIR / asset["name"]
            if download_file(asset["browser_download_url"], dest, task_id):
                push_progress(task_id, 95, "extracting", "正在解压…")
                ext_dir = OC_DIR / "extracted"
                if ext_dir.exists():
                    shutil.rmtree(ext_dir)
                extract_zip(dest, ext_dir)
                push_progress(task_id, 100, "done", f"OpenCore {tag} 已就绪")
                log(f"OpenCore {tag} 下载并解压完成")
                broadcast_event("oc_downloaded", {"tag": tag, "extracted_dir": str(ext_dir)})
        threading.Thread(target=worker, daemon=True).start()
        self._json(200, {"task_id": task_id})

    def _api_oc_install(self, body):
        """把解压好的 OC 文件安装到指定 EFI 目录"""
        efi_target  = body.get("efi_target", "")
        arch        = body.get("arch", "X64")
        drivers     = body.get("drivers", ["OpenRuntime.efi", "OpenHfsPlus.efi"])
        tools       = body.get("tools", ["OpenShell.efi"])
        include_res = body.get("resources", False)

        if not efi_target:
            return self._json(400, {"error": "缺少 efi_target"})
        # efi_target 必须在 EFI_DIR 内（防止任意位置写入）
        try:
            target_root = _safe_path(efi_target)
        except ValueError as e:
            return self._json(403, {"error": str(e)})
        # drivers / tools 文件名不允许含路径分隔符（防止 ../ 穿越）
        def _safe_filename(name: str) -> bool:
            return bool(name) and "/" not in name and "\\" not in name and ".." not in name
        if not all(_safe_filename(d) for d in drivers):
            return self._json(400, {"error": "drivers 包含非法文件名"})
        if not all(_safe_filename(t) for t in tools):
            return self._json(400, {"error": "tools 包含非法文件名"})
        ext_dir     = OC_DIR / "extracted"
        # 查找 arch/EFI
        src_efi = ext_dir / arch / "EFI"
        if not src_efi.exists():
            matches = list(ext_dir.rglob(f"{arch}/EFI"))
            if matches:
                src_efi = matches[0]
            else:
                return self._json(404, {"error": f"未找到解压的 {arch}/EFI，请先下载 OpenCore"})
        try:
            installed = []
            # BOOTx64.efi
            boot_src = src_efi / "BOOT" / f"BOOT{arch}.efi"
            boot_dst = target_root / "EFI" / "BOOT"
            boot_dst.mkdir(parents=True, exist_ok=True)
            if boot_src.exists():
                shutil.copy2(boot_src, boot_dst / f"BOOT{arch}.efi")
                installed.append(f"EFI/BOOT/BOOT{arch}.efi")
            # OpenCore.efi
            oc_src = src_efi / "OC" / "OpenCore.efi"
            oc_dst = target_root / "EFI" / "OC"
            oc_dst.mkdir(parents=True, exist_ok=True)
            if oc_src.exists():
                shutil.copy2(oc_src, oc_dst / "OpenCore.efi")
                installed.append("EFI/OC/OpenCore.efi")
            # Drivers
            drv_dst = target_root / "EFI" / "OC" / "Drivers"
            drv_dst.mkdir(exist_ok=True)
            for drv in drivers:
                src = src_efi / "OC" / "Drivers" / drv
                if src.exists():
                    shutil.copy2(src, drv_dst / drv)
                    installed.append(f"EFI/OC/Drivers/{drv}")
                else:
                    log(f"Driver 不存在于解压包: {drv}", "WARN")
            # Tools
            tool_dst = target_root / "EFI" / "OC" / "Tools"
            tool_dst.mkdir(exist_ok=True)
            for tool in tools:
                src = src_efi / "OC" / "Tools" / tool
                if src.exists():
                    shutil.copy2(src, tool_dst / tool)
                    installed.append(f"EFI/OC/Tools/{tool}")
            # Resources
            if include_res:
                res_src = src_efi / "OC" / "Resources"
                res_dst = target_root / "EFI" / "OC" / "Resources"
                if res_src.exists():
                    if res_dst.exists():
                        shutil.rmtree(res_dst)
                    shutil.copytree(res_src, res_dst)
                    installed.append("EFI/OC/Resources/")
            log(f"OpenCore 安装完成: {len(installed)} 个文件 → {target_root}")
            broadcast_event("efi_updated", {"path": str(target_root)})
            self._json(200, {"message": f"安装完成，{len(installed)} 个文件", "files": installed})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── Drivers 配置 ──────────────────────────
    def _api_drivers_config(self):
        configs = list(EFI_DIR.rglob("config.plist"))
        if not configs:
            return self._json(404, {"error": "未找到 config.plist"})
        cfg_path = configs[0]
        drv_dir  = cfg_path.parent / "Drivers"
        files    = sorted([f.name for f in drv_dir.glob("*.efi")]) if drv_dir.exists() else []
        try:
            data       = read_plist(cfg_path)
            registered = [e.get("Path", "") for e in data.get("UEFI", {}).get("Drivers", [])]
        except Exception:
            registered = []
        self._json(200, {"config_path": str(cfg_path), "driver_dir": str(drv_dir),
                          "files": files, "registered": registered,
                          "catalog": OC_DRIVERS})

    def _api_drivers_apply(self, body):
        config_path = body.get("config_path", "")
        drivers     = body.get("drivers", [])
        try:
            p = _safe_path(config_path, must_exist=True)
        except ValueError as e:
            return self._json(403, {"error": str(e)})
        try:
            data = read_plist(p)
            data.setdefault("UEFI", {})["Drivers"] = [
                {"Arguments": d.get("Arguments", ""), "Comment": d.get("Comment", ""),
                 "Enabled": bool(d.get("Enabled", True)), "LoadEarly": False,
                 "Path": d["Path"]}
                for d in drivers
                if d.get("Path") and "/" not in d["Path"] and "\\" not in d["Path"]
            ]
            write_plist(p, data)
            log(f"UEFI.Drivers 已写入 {len(drivers)} 条")
            self._json(200, {"message": f"Drivers 配置已保存（{len(drivers)} 条）"})
        except ValueError as e:
            self._json(403, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── 平台向导 ──────────────────────────────
    def _api_platform_apply(self, body):
        platform_key = body.get("platform", "")
        config_path  = body.get("config_path", "")
        if platform_key not in PLATFORM_GUIDE:
            return self._json(400, {"error": f"未知平台: {platform_key}"})
        try:
            p = _safe_path(config_path, must_exist=True)
        except ValueError as e:
            return self._json(403, {"error": str(e)})
        guide = PLATFORM_GUIDE[platform_key]
        try:
            data = read_plist(p)
            # SMBIOS
            data.setdefault("PlatformInfo", {}).setdefault("Generic", {})["SystemProductName"] = guide["smbios"]
            # Kernel Quirks
            kq = data.setdefault("Kernel", {}).setdefault("Quirks", {})
            kq.update(guide.get("kernel_quirks", {}))
            # Booter Quirks
            bq = data.setdefault("Booter", {}).setdefault("Quirks", {})
            bq.update(guide.get("booter_quirks", {}))
            # boot-args
            guid = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
            data.setdefault("NVRAM", {}).setdefault("Add", {}).setdefault(guid, {})["boot-args"] = guide.get("boot_args", "")
            write_plist(p, data)
            log(f"平台向导已应用: {guide['name']}")
            self._json(200, {
                "message": f"已应用平台配置: {guide['name']}",
                "smbios": guide["smbios"],
                "recommended_kexts":   guide.get("kexts", []),
                "recommended_ssdts":   guide.get("ssdts", []),
                "recommended_drivers": guide.get("drivers", []),
            })
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── 系统信息 / 任务 / 日志 ────────────────
    def _api_system_info(self):
        info = get_disk_info()
        info["python_version"] = sys.version
        info["platform"]       = sys.platform
        info["kext_count"]     = len(list_kexts_in_dir(KEXT_DIR))
        info["efi_count"]      = len([d for d in EFI_DIR.iterdir() if d.is_dir()]) if EFI_DIR.exists() else 0
        info["acpi_count"]     = len(list(ACPI_DIR.glob("*.aml")))
        self._json(200, info)

    def _api_health_check(self):
        """综合健康检查：config.plist 校验 + 文件系统状态，返回仪表盘数据。"""
        issues = []
        config_found = False
        config_data  = None

        # ── 1. 查找并读取 config.plist ──
        configs = list(EFI_DIR.rglob("config.plist"))
        if configs:
            config_found = True
            try:
                config_data = plist_to_json_safe(read_plist(configs[0]))
            except Exception as e:
                issues.append({"level": "error", "msg": f"config.plist 读取失败: {e}", "tab": "config"})
        else:
            # 检查是否已创建 EFI 结构
            if EFI_DIR.exists() and any(EFI_DIR.iterdir()):
                issues.append({"level": "error", "msg": "EFI 目录已有内容但缺少 config.plist", "tab": "config"})
            else:
                issues.append({"level": "warn", "msg": "尚未创建 EFI 目录结构", "tab": "efi"})

        # ── 2. config.plist 内容校验 ──
        if config_data and isinstance(config_data, dict):
            kexts_cfg  = config_data.get("Kernel", {}).get("Add", [])
            kext_names = [k.get("BundlePath", "") for k in kexts_cfg if isinstance(k, dict)]

            # 必装 Kext
            essential = ["Lilu.kext", "VirtualSMC.kext", "WhateverGreen.kext"]
            for ess in essential:
                if ess not in kext_names:
                    issues.append({"level": "error", "msg": f"缺少必装 Kext: {ess}", "tab": "kext"})

            # ACPI
            acpi_add = config_data.get("ACPI", {}).get("Add", [])
            if not acpi_add:
                issues.append({"level": "warn", "msg": "ACPI → Add 为空，至少应包含 SSDT-EC / SSDT-PLUG", "tab": "acpi"})

            # SMBIOS
            smbios = config_data.get("PlatformInfo", {}).get("Generic", {})
            if not smbios.get("MLB") or not smbios.get("SystemSerialNumber"):
                issues.append({"level": "warn", "msg": "SMBIOS 信息不完整（缺少 MLB 或序列号）", "tab": "smbios"})

            # UEFI Drivers
            drivers = config_data.get("UEFI", {}).get("Drivers", [])
            if not drivers:
                issues.append({"level": "error", "msg": "UEFI → Drivers 为空，OpenCore 无法启动", "tab": "drv"})

            # boot-args 提示
            boot_args = config_data.get("NVRAM", {}).get("Add", {}).get("7C436110-AB2A-4BBB-A880-FE41995C9F82", {}).get("boot-args", "")
            if isinstance(boot_args, str) and "-v" not in boot_args:
                issues.append({"level": "info", "msg": "boot-args 中未包含 -v（详细模式），排错时建议添加", "tab": "ba"})

        # ── 3. 文件系统检查 ──
        # OpenCore 安装状态
        oc_efi = EFI_DIR / "OC" / "OpenCore.efi"
        oc_boot = EFI_DIR / "BOOT" / "BOOTx64.efi"
        oc_extracted = OC_DIR / "extracted"
        oc_installed = oc_efi.exists() or oc_boot.exists()

        if not oc_installed:
            if oc_extracted.exists():
                issues.append({"level": "warn", "msg": "OpenCore 已下载但尚未安装到 EFI 目录", "tab": "oc"})
            else:
                issues.append({"level": "error", "msg": "OpenCore 未下载，无法启动黑苹果", "tab": "oc"})

        # Kext 文件实际存在性
        disk_kexts = set(list_kexts_in_dir(KEXT_DIR)) if KEXT_DIR.exists() else set()
        if config_data and isinstance(config_data, dict):
            for kn in kext_names:
                if kn and kn not in disk_kexts:
                    issues.append({"level": "warn", "msg": f"config.plist 引用了 {kn}，但 Kexts 目录中未找到", "tab": "kext"})

        # ACPI 文件实际存在性
        disk_acpi = set(f.name for f in ACPI_DIR.glob("*.aml")) if ACPI_DIR.exists() else set()
        if config_data and isinstance(config_data, dict):
            for a in acpi_add:
                if isinstance(a, dict):
                    af = a.get("Path", "")
                    if af and Path(af).name not in disk_acpi:
                        issues.append({"level": "warn", "msg": f"config.plist 引用了 {Path(af).name}，但 ACPI 目录中未找到", "tab": "acpi"})

        # Kext 依赖链检查
        if config_data and isinstance(config_data, dict):
            installed_kext_names = set()
            for kn in kext_names:
                if kn:
                    installed_kext_names.add(kn.replace(".kext", ""))
            for kname, dep_info in KEXT_DEPS.items():
                if kname in installed_kext_names:
                    for dep in dep_info.get("deps", []):
                        if dep not in installed_kext_names:
                            issues.append({"level": "error", "msg": f"{kname}.kext 依赖 {dep}.kext，但 {dep}.kext 未安装", "tab": "kext"})

        # ── 4. 汇总 ──
        errors   = [i for i in issues if i["level"] == "error"]
        warnings = [i for i in issues if i["level"] == "warn"]
        infos    = [i for i in issues if i["level"] == "info"]

        if errors:
            status = "error"
        elif warnings:
            status = "warning"
        elif issues:
            status = "info"
        else:
            status = "healthy"

        self._json(200, {
            "status":        status,
            "config_found":  config_found,
            "oc_installed":  oc_installed,
            "kext_count":    len(disk_kexts),
            "acpi_count":    len(disk_acpi),
            "summary": {
                "errors":   len(errors),
                "warnings": len(warnings),
                "info":     len(infos),
            },
            "issues": issues,
        })

    # ── Kext 更新检查 ──────────────────────────
    def _api_kext_check_updates(self):
        """检查已安装 Kext 是否有新版本可用。"""
        results = []
        if not KEXT_DIR.exists():
            return self._json(200, {"updates": [], "checked": 0})
        # 读取已安装 kext 的版本号
        installed_versions = {}
        for kext_dir in KEXT_DIR.iterdir():
            if not kext_dir.is_dir() or not kext_dir.name.endswith(".kext"):
                continue
            info_plist = kext_dir / "Contents" / "Info.plist"
            if not info_plist.exists():
                info_plist = kext_dir / "Info.plist"
            if info_plist.exists():
                try:
                    info = read_plist(info_plist)
                    ver = info.get("CFBundleShortVersionString", info.get("CFBundleVersion", ""))
                    installed_versions[kext_dir.name.replace(".kext", "")] = str(ver)
                except Exception:
                    pass

        if not installed_versions:
            return self._json(200, {"updates": [], "checked": 0, "message": "没有已安装的 Kext"})

        # 逐个对比 GitHub 最新版本
        for name, inst_ver in installed_versions.items():
            if name not in KEXT_CATALOG:
                continue
            repo = KEXT_CATALOG[name]["repo"]
            try:
                release = get_github_latest_release(repo)
                if release and release.get("tag_name"):
                    latest_tag = release["tag_name"].lstrip("v")
                    # 简单版本比较：去除非数字字符后比较
                    def _parse_ver(v):
                        import re as _re
                        nums = _re.findall(r"\d+", v)
                        return tuple(int(x) for x in nums[:3]) if nums else (0,)
                    if _parse_ver(latest_tag) > _parse_ver(inst_ver):
                        results.append({
                            "name": name,
                            "installed": inst_ver,
                            "latest": latest_tag,
                            "repo": repo,
                            "release_url": release.get("html_url", ""),
                        })
            except Exception as e:
                log(f"Kext 更新检查失败 [{name}]: {e}", "WARN")

        self._json(200, {
            "updates": results,
            "checked": len(installed_versions),
            "message": f"发现 {len(results)} 个可更新" if results else "所有 Kext 均为最新版本",
        })

    # ── config.plist 脱敏 ──────────────────────
    def _api_config_sanitize(self, body):
        """生成脱敏版 config.plist，替换序列号/MLB/UUID/ROM。"""
        config_path = body.get("path", "")
        if not config_path:
            # 自动检测
            configs = list(EFI_DIR.rglob("config.plist"))
            if not configs:
                return self._json(404, {"error": "未找到 config.plist"})
            config_path = str(configs[0])
        try:
            p = _safe_path(config_path, must_exist=True)
            data = read_plist(p)
        except ValueError as e:
            return self._json(403, {"error": str(e)})
        except Exception as e:
            return self._json(500, {"error": str(e)})

        # 脱敏 PlatformInfo
        generic = data.get("PlatformInfo", {}).get("Generic", {})
        generic["MLB"]                = "XXXXXXXXXXXXXXXXX"
        generic["SystemSerialNumber"] = "XXXXXXXXXXXX"
        generic["SystemUUID"]         = "00000000-0000-0000-0000-000000000000"
        generic["ROM"]                = b"\x00" * 6
        data.setdefault("PlatformInfo", {})["Generic"] = generic

        # 脱敏 NVRAM 中的可能包含序列号的变量
        nvram_add = data.get("NVRAM", {}).get("Add", {})
        for guid, vars_dict in nvram_add.items():
            if isinstance(vars_dict, dict):
                for key in list(vars_dict.keys()):
                    if "serial" in key.lower() or "mlb" in key.lower():
                        vars_dict[key] = "REDACTED"

        self._json(200, {
            "data": plist_to_json_safe(data),
            "path": config_path,
            "message": "已生成脱敏配置（序列号/MLB/UUID/ROM 已替换为占位符）",
        })

    # ── config.plist Diff 对比 ─────────────────
    def _api_config_diff(self, params):
        """对比两个备份 ZIP 中的 config.plist。"""
        zip1 = params.get("backup1", [""])[0] if isinstance(params.get("backup1"), list) else params.get("backup1", "")
        zip2 = params.get("backup2", [""])[0] if isinstance(params.get("backup2"), list) else params.get("backup2", "")
        if not zip1 or not zip2:
            return self._json(400, {"error": "需要 backup1 和 backup2 参数"})

        def _read_config_from_zip(zip_name):
            zip_path = (BACKUP_DIR / zip_name).resolve()
            try:
                zip_path.relative_to(BACKUP_DIR.resolve())
            except ValueError:
                return None, "ZIP 路径越界"
            if not zip_path.exists():
                return None, "备份文件不存在"
            try:
                with zipfile.ZipFile(zip_path, "r") as zf:
                    # 查找 config.plist
                    cfg_name = None
                    for name in zf.namelist():
                        if name.endswith("config.plist"):
                            cfg_name = name
                            break
                    if not cfg_name:
                        return None, "备份中未找到 config.plist"
                    raw = zf.read(cfg_name)
                    import io
                    data = plistlib.load(io.BytesIO(raw))
                    return plist_to_json_safe(data), None
            except Exception as e:
                return None, str(e)

        data1, err1 = _read_config_from_zip(zip1)
        if err1:
            return self._json(400, {"error": f"读取 {zip1} 失败: {err1}"})
        data2, err2 = _read_config_from_zip(zip2)
        if err2:
            return self._json(400, {"error": f"读取 {zip2} 失败: {err2}"})

        # 递归 diff
        diffs = []
        def _diff(d1, d2, path=""):
            if type(d1) != type(d2):
                diffs.append({"path": path, "old": d1, "new": d2, "action": "changed"})
                return
            if isinstance(d1, dict):
                all_keys = set(list(d1.keys()) + list(d2.keys()))
                for k in sorted(all_keys):
                    child_path = f"{path}.{k}" if path else k
                    if k not in d1:
                        diffs.append({"path": child_path, "old": None, "new": d2[k], "action": "added"})
                    elif k not in d2:
                        diffs.append({"path": child_path, "old": d1[k], "new": None, "action": "removed"})
                    elif d1[k] != d2[k]:
                        _diff(d1[k], d2[k], child_path)
            elif isinstance(d1, list):
                max_len = max(len(d1), len(d2))
                for i in range(max_len):
                    child_path = f"{path}[{i}]"
                    if i >= len(d1):
                        diffs.append({"path": child_path, "old": None, "new": d2[i], "action": "added"})
                    elif i >= len(d2):
                        diffs.append({"path": child_path, "old": d1[i], "new": None, "action": "removed"})
                    elif d1[i] != d2[i]:
                        _diff(d1[i], d2[i], child_path)
            else:
                if d1 != d2:
                    diffs.append({"path": path, "old": d1, "new": d2, "action": "changed"})

        _diff(data1, data2)
        added   = [d for d in diffs if d["action"] == "added"]
        removed = [d for d in diffs if d["action"] == "removed"]
        changed = [d for d in diffs if d["action"] == "changed"]

        self._json(200, {
            "backup1": zip1,
            "backup2": zip2,
            "diffs": diffs,
            "summary": {"added": len(added), "removed": len(removed), "changed": len(changed)},
        })

    # ── GPU DeviceProperties 生成 ──────────────
    def _api_gpu_properties(self, body):
        """根据 GPU 选择生成 DeviceProperties.Add 节点。"""
        gpu_key   = body.get("gpu_key", "")
        gpu_type  = body.get("gpu_type", "intel_igpu")  # intel_igpu | discrete
        config_path = body.get("config_path", "")
        headless  = body.get("headless", False)

        props = {}
        if gpu_type == "intel_igpu":
            entry = GPU_INTEL_IGPU_TABLE.get(gpu_key)
            if not entry:
                return self._json(400, {"error": f"未知 Intel iGPU 平台: {gpu_key}"})
            ig_platform_id = entry["ig_platform_id"]
            device_id = entry["device_id"]
            # 有独显时切换到 headless 模式
            if headless and "headless" not in entry.get("notes", "").lower():
                # 常见 headless id 规则
                ig_platform_id = ig_platform_id[:-1] + "3" if ig_platform_id.endswith("7") else ig_platform_id

            props["AAPL,ig-platform-id"] = {"__type": "data", "hex": bytes.fromhex(ig_platform_id.replace("0x", "")).hex()}
            props["device-id"] = {"__type": "data", "hex": bytes.fromhex(device_id.replace("0x", "")).hex()}
            props["framebuffer-patch-enable"] = {"__type": "data", "hex": "01000000"}
            props["framebuffer-stolenmem"] = {"__type": "data", "hex": "00003001"}

        elif gpu_type == "discrete":
            entry = GPU_DISCRETE_TABLE.get(gpu_key)
            if not entry:
                return self._json(400, {"error": f"未知独立显卡: {gpu_key}"})
            if entry["device_id"]:
                props["model"] = entry["model"]
                props["device-id"] = {"__type": "data", "hex": bytes.fromhex(entry["device_id"]).hex()}
            else:
                # NVIDIA 禁用场景
                return self._json(200, {
                    "properties": {},
                    "boot_args": "-wegnoegpu",
                    "message": "NVIDIA 独显已配置为禁用（通过 boot-args -wegnoegpu）",
                })
        else:
            return self._json(400, {"error": "未知 gpu_type"})

        device_path = entry.get("device_path", "PciRoot(0x0)/Pci(0x2,0x0)")

        # 如果提供了 config_path，直接写入
        if config_path:
            try:
                p = _safe_path(config_path, must_exist=True)
                data = read_plist(p)
                dp_add = data.setdefault("DeviceProperties", {}).setdefault("Add", {})
                dp_add[device_path] = json_safe_to_plist(props)
                write_plist(p, data)
                log(f"GPU DeviceProperties 已写入: {device_path}")
                self._json(200, {
                    "properties": props,
                    "device_path": device_path,
                    "message": f"已写入 DeviceProperties → {device_path}",
                })
            except ValueError as e:
                self._json(403, {"error": str(e)})
            except Exception as e:
                self._json(500, {"error": str(e)})
        else:
            self._json(200, {
                "properties": props,
                "device_path": device_path,
                "message": "已生成 DeviceProperties（未写入，请提供 config_path 以写入）",
            })

    # ── EFI 分区挂载助手 ──────────────────────
    def _api_efi_disks(self):
        """列出所有磁盘及其分区，标识 EFI 分区。"""
        import subprocess
        disks = []
        plat = sys.platform
        try:
            if plat == "darwin":
                # macOS: diskutil list
                out = subprocess.check_output(["diskutil", "list"], text=True, encoding="utf-8", errors="ignore", timeout=60)
                cur_disk = None
                for line in out.splitlines():
                    line_s = line.strip()
                    # /dev/disk0 (internal, physical):
                    m = re.match(r"/dev/(disk\d+)", line_s)
                    if m:
                        if cur_disk:
                            disks.append(cur_disk)
                        cur_disk = {"name": m.group(1), "device": f"/dev/{m.group(1)}", "partitions": []}
                        continue
                    # 0: GUID_partition_scheme *500.3 GB disk0
                    m2 = re.match(r"(\d+):\s+\S+\s+\*?([\d.]+)\s+(\S+)\s+(disk\d+)", line_s)
                    if m2 and cur_disk:
                        cur_disk["size"] = m2.group(2) + " " + m2.group(3)
                        continue
                    # 1: EFI EFI 209.7 MB disk0s1
                    m3 = re.match(r"(\d+):\s+(\S+)\s+(\S+)\s+([\d.]+\s+\S+)\s+(disk\d+s\d+)", line_s)
                    if m3 and cur_disk:
                        ptype = m3.group(3)
                        is_efi = (m3.group(2).upper() == "EFI" or ptype.upper() == "EFI")
                        cur_disk["partitions"].append({
                            "index": m3.group(1),
                            "name": m3.group(2),
                            "type": ptype,
                            "size": m3.group(4),
                            "device": f"/dev/{m3.group(5)}",
                            "is_efi": is_efi,
                        })
                if cur_disk:
                    disks.append(cur_disk)
            elif plat == "win32":
                # Windows: PowerShell Get-Partition + Get-Volume
                # 注意: PowerShell 首次启动需 5-10 秒 (.NET CLR 初始化), 即使热启动也需 1-2 秒
                # -NonInteractive: 避免提示挂起
                # -ErrorAction SilentlyContinue: 跳过无权限/损坏的磁盘, 不阻塞
                # 同时查询每个分区的卷 GUID (VolumePath), 供 mountvol 使用
                out = subprocess.check_output(
                    ["powershell", "-NoProfile", "-NonInteractive", "-Command",
                     "$OutputEncoding = [System.Text.Encoding]::UTF8; "
                     "Get-Partition -ErrorAction SilentlyContinue | ForEach-Object { "
                     "  $p = $_; "
                     "  $v = Get-Volume -Partition $p -ErrorAction SilentlyContinue; "
                     "  $vp = if ($v) { $v.Path } else { '' }; "
                     "  [PSCustomObject]@{"
                     "    DiskNumber=$p.DiskNumber;PartitionNumber=$p.PartitionNumber;Size=$p.Size;"
                     "    Type=$p.Type;GptType=$p.GptType;DriveLetter=$p.DriveLetter;VolumePath=$vp"
                     "  }"
                     "} | ConvertTo-Json -Compress -Depth 3"],
                    text=True, encoding="utf-8", errors="ignore", timeout=60)
                import json as _json
                parts_data = _json.loads(out) if out.strip() else []
                if isinstance(parts_data, dict):
                    parts_data = [parts_data]
                disk_map = {}
                for p in parts_data:
                    dn = str(p.get("DiskNumber", 0))
                    if dn not in disk_map:
                        disk_map[dn] = {"name": f"Disk {dn}", "device": f"\\\\.\\PhysicalDrive{dn}", "partitions": []}
                    gpt_type = p.get("GptType", "") or ""
                    ptype = p.get("Type", "") or ""
                    is_efi = ("c12a7328-f81f-11d2-ba4b-00a0c93ec93b" in gpt_type.lower()) or ("system" in ptype.lower())
                    sz = p.get("Size", 0)
                    if sz:
                        sz_str = f"{sz / 1024 / 1024 / 1024:.1f} GB" if sz >= 1024**3 else f"{sz / 1024 / 1024:.0f} MB"
                    else:
                        sz_str = "N/A"
                    dl = p.get("DriveLetter", "")
                    vp = p.get("VolumePath", "") or ""
                    disk_map[dn]["partitions"].append({
                        "index": str(p.get("PartitionNumber", 0)),
                        "name": ptype or "Partition",
                        "type": ptype,
                        "size": sz_str,
                        "device": f"\\\\.\\PHYSICALDRIVE{dn} Part{p.get('PartitionNumber',0)}",
                        "is_efi": is_efi,
                        "drive_letter": dl if dl else "",
                        "volume_id": vp,
                    })
                disks = list(disk_map.values())
            elif plat.startswith("linux"):
                # Linux: lsblk --json
                out = subprocess.check_output(
                    ["lsblk", "--json", "-o", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,PARTTYPENAME"],
                    text=True, encoding="utf-8", errors="ignore", timeout=60)
                import json as _json
                data = _json.loads(out)
                for blk in data.get("blockdevices", []):
                    if blk.get("type") != "disk":
                        continue
                    disk = {"name": blk["name"], "device": f"/dev/{blk['name']}", "size": blk.get("size", "N/A"), "partitions": []}
                    for child in blk.get("children", []):
                        ptype = child.get("parttypename", "") or ""
                        fstype = child.get("fstype", "") or ""
                        is_efi = ("EFI" in ptype.upper()) or (fstype == "vfat" and "boot" in ptype.lower())
                        disk["partitions"].append({
                            "index": child["name"].replace(blk["name"], ""),
                            "name": child["name"],
                            "type": ptype or fstype,
                            "size": child.get("size", "N/A"),
                            "device": f"/dev/{child['name']}",
                            "is_efi": is_efi,
                            "mountpoint": child.get("mountpoint", "") or "",
                        })
                    disks.append(disk)
        except FileNotFoundError:
            return self._json(200, {"disks": [], "error": "未找到磁盘管理工具（macOS:diskutil / Linux:lsblk / Windows:powershell）"})
        except subprocess.TimeoutExpired:
            tip = ""
            if plat == "win32":
                tip = "Windows 上 PowerShell 首次启动需 5-10 秒，且 Get-Partition 扫描磁盘慢。可稍后重试，或手动以管理员身份运行 PowerShell 测试速度。"
            elif plat == "darwin":
                tip = "macOS 上 diskutil 偶尔因系统卡顿超时，可稍后重试。"
            else:
                tip = "Linux 上 lsblk 超时极罕见，可尝试 sudo 或重试。"
            return self._json(200, {"disks": [], "error": "扫描超时（已等待 60 秒）", "tip": tip, "platform": plat})
        except Exception as e:
            return self._json(200, {"disks": [], "error": str(e), "platform": plat})
        return self._json(200, {"disks": disks, "platform": plat})

    def _api_efi_mount(self, body):
        """挂载 EFI 分区。"""
        import subprocess
        device = body.get("device", "")
        plat = sys.platform
        if not device:
            return self._json(400, {"error": "缺少 device 参数"})
        try:
            if plat == "darwin":
                # macOS: diskutil mount /dev/diskXs1
                subprocess.check_call(["diskutil", "mount", device], timeout=15)
                # 获取挂载点
                mp = subprocess.check_output(["diskutil", "info", "-plist", device], text=True, timeout=15)
                mp_data = plistlib.loads(mp.encode())
                mount_point = mp_data.get("MountPoint", "/Volumes/EFI")
                return self._json(200, {"message": f"已挂载 {device}", "mount_point": mount_point})
            elif plat.startswith("linux"):
                mount_point = body.get("mount_point", "/mnt/efi")
                subprocess.check_call(["sudo", "mount", device, mount_point], timeout=15)
                return self._json(200, {"message": f"已挂载 {device} → {mount_point}", "mount_point": mount_point})
            elif plat == "win32":
                # Windows: 使用 diskpart 精确选择 disk/partition 分配盘符
                # device format: \\.\PHYSICALDRIVE0 Part2
                drive_letter = body.get("drive_letter", "Z:")
                drive_letter = str(drive_letter).strip().rstrip("\\/")
                if not drive_letter.endswith(":"):
                    drive_letter = drive_letter + ":"
                drive_letter = drive_letter.upper()
                m = re.search(r"PHYSICALDRIVE\s*(\d+)\s+Part\s*(\d+)", device, re.I)
                if not m:
                    return self._json(400, {"error": f"无法解析 Windows 设备路径: {device}"})
                disk_num = int(m.group(1))
                part_num = int(m.group(2))
                script = f"select disk {disk_num}\nselect partition {part_num}\nassign letter={drive_letter}\nexit\n"
                # 注意：必须用 subprocess.run，check_call 会把 input= 透传到 Popen.__init__ 报错
                subprocess.run(
                    ["diskpart"], input=script, text=True,
                    check=True, timeout=30,
                    capture_output=True,
                )
                # 挂载后立即强制授权当前用户 F 权限（icacls → takeown 兜底）
                acl_ok, acl_msgs = _win_efi_take_acl(drive_letter.rstrip(":"))
                # 记录挂载点供文件浏览器使用
                global _EFI_MOUNT_POINT
                _EFI_MOUNT_POINT = drive_letter.rstrip(":") + ":\\"
                msg = f"已挂载 EFI 分区到 {drive_letter}"
                if acl_msgs:
                    msg += "；" + " | ".join(acl_msgs)
                return self._json(200, {
                    "message": msg,
                    "mount_point": drive_letter,
                    "acl_ok": acl_ok,
                    "acl_msgs": acl_msgs,
                })
            else:
                return self._json(400, {"error": f"不支持的平台: {plat}"})
        except subprocess.CalledProcessError as e:
            return self._json(500, {"error": f"挂载失败 (exit {e.returncode}): {e}"})
        except Exception as e:
            return self._json(500, {"error": str(e)})

    def _api_efi_unmount(self, body):
        """卸载 EFI 分区。"""
        import subprocess
        mount_point = body.get("mount_point", "")
        plat = sys.platform
        if not mount_point:
            return self._json(400, {"error": "缺少 mount_point 参数"})
        try:
            if plat == "darwin":
                subprocess.check_call(["diskutil", "unmount", mount_point], timeout=15)
                return self._json(200, {"message": f"已卸载 {mount_point}"})
            elif plat.startswith("linux"):
                subprocess.check_call(["sudo", "umount", mount_point], timeout=15)
                return self._json(200, {"message": f"已卸载 {mount_point}"})
            elif plat == "win32":
                # mount_point 是盘符如 "Z:"，用 diskpart select volume + remove letter 卸载
                drive_letter = str(mount_point).strip().rstrip("\\/")
                if not drive_letter.endswith(":"):
                    drive_letter = drive_letter + ":"
                drive_letter = drive_letter.upper()
                script = f"select volume {drive_letter}\nremove letter={drive_letter}\nexit\n"
                # 注意：必须用 subprocess.run，check_call 会把 input= 透传到 Popen.__init__ 报错
                subprocess.run(
                    ["diskpart"], input=script, text=True,
                    check=True, timeout=30, capture_output=True,
                )
                # 验证盘符是否真的移除（diskpart 失败时 exit 仍为 0）
                still = _win_efi_drive_exists(drive_letter.rstrip(":"))
                global _EFI_MOUNT_POINT
                if still:
                    # 没卸掉就保留挂载状态，告知用户释放占用后重试
                    return self._json(500, {
                        "error": f"卸载失败：盘符 {drive_letter} 仍然存在（通常被资源管理器窗口或"
                                 f"其他程序占用）。请关闭所有显示 {drive_letter} 的窗口/程序，再重新"
                                 f"执行 diskpart remove letter={drive_letter}，或在管理员终端手动卸载。"
                    })
                _EFI_MOUNT_POINT = None
                return self._json(200, {
                    "message": f"已卸载 {drive_letter}（如资源管理器旧窗口仍显示，按 F5 刷新）",
                })
            else:
                return self._json(400, {"error": f"不支持的平台: {plat}"})
        except subprocess.CalledProcessError as e:
            return self._json(500, {"error": f"卸载失败 (exit {e.returncode}): {e}"})
        except Exception as e:
            return self._json(500, {"error": str(e)})

    def _api_bootlog_analyze(self, body):
        """分析 OpenCore.boot.log 内容，返回错误/警告/建议列表。

        请求 body: { "content": "<base64 encoded log text>" }
        返回: { "summary": {...}, "errors": [...], "warnings": [...], "suggestions": [...] }
        """
        import base64 as _b64
        try:
            raw_b64 = body.get("content", "")
            log_text = _b64.b64decode(raw_b64).decode("utf-8", errors="replace")
        except Exception:
            return self._json(400, {"error": "无法解码日志内容，请确保发送的是 base64 编码文本"})

        errors, warnings, suggestions = [], [], []
        for line in log_text.splitlines():
            ls = line.strip()
            if not ls:
                continue
            ls_lower = ls.lower()

            # ── 错误级 ──
            if any(kw in ls_lower for kw in ["fatal error", "panic", "kernel panic",
                                             "cannot load", "failed to load",
                                             "kextload failed", "kext authentication failed",
                                             "invalid signature", "kern_os_return_code",
                                             "abort", "unavailable", "missing required",
                                             "couldn't allocate", "not found"]):
                if not any(kw in ls_lower for kw in ["note:", "info:"]):
                    errors.append(ls)
                    continue

            # ── 警告级 ──
            if any(kw in ls_lower for kw in ["warn", "warning",
                                             "kext blocklisted", "not blocklisted but",
                                             "missing dependency", "dependency missing",
                                             "could not find", "no suitable found",
                                             "deprecated", "obsolete",
                                             "unsupported", "requires x86_64"]):
                warnings.append(ls)
                continue

            # ── 建议级（特定关键词） ──
            if any(kw in ls_lower for kw in [
                "kext requires world access for volume mount flag",
                "kext requires world access on volume mount flag",
                "kext with invalid signatured_-unable to load",
                "kext is not loadable due to the requirement",
                "kernelcache contains no x86_64 kexts",
            ]):
                suggestions.append(ls)

        # ── 基于已知问题的智能建议 ──
        all_text = log_text.lower()
        if "nooteddgreen" in all_text and any(kw in all_text for kw in ["not found", "missing", "cannot load"]):
            suggestions.append("检测到 AMD Radeon 7000 系列核显相关 kext (NootedGreen) 加载问题，请确认该 kext 已正确安装并签名。")
        if "applealuminum" in all_text:
            suggestions.append("AppleALC 检测到：请确认声卡 kext 与您的音频 codec 匹配（可参考 Acidanthera 文档）。")
        if "intelgmaforce" in all_text or "igpu" in all_text:
            warnings.append("检测到 Intel GPU 相关条目，如使用 NootedGreen/WhateverGreen 请确认对应配置。")
        if any(kw in all_text for kw in ["timeout", "timed out", "stuck", "hang"]):
            warnings.append("日志中出现超时/卡死相关条目，可能是某个 kext 初始化卡住，尝试逐个禁用排查。")
        if "ssdt" in all_text and ("not found" in all_text or "missing" in all_text):
            suggestions.append("检测到缺失 ACPI/SSDT 文件，请确认 SSDT 已放入 EFI/ACPI/ 目录。")
        if "boot-args" in all_text and ("missing" in all_text or "not found" in all_text):
            suggestions.append("Boot args 相关配置可能缺失，请检查 config.plist 中的 NVRAM 设置。")
        if "darkwake" in all_text:
            warnings.append("检测到 DarkWake 相关提示，某些主板可能需要 DarkWake=0 或 DarkWake=8 参数。")
        if "appleusb" in all_text and ("fail" in all_text or "error" in all_text):
            suggestions.append("AppleUSBEHCI/XHCI 相关错误常见于 USB 端口配置不正确，建议使用 USBToolBox 或 SSR 重新配置。")

        result = {
            "line_count": len([l for l in log_text.splitlines() if l.strip()]),
            "error_count": len(errors),
            "warning_count": len(warnings),
            "suggestion_count": len(suggestions),
            "errors": errors[:50],
            "warnings": warnings[:50],
            "suggestions": suggestions,
        }
        log(f"引导日志分析完成: {len(errors)} 错误, {len(warnings)} 警告, {len(suggestions)} 建议")
        self._json(200, result)

    def _api_tasks(self):
        with task_lock:
            self._json(200, dict(download_tasks))

    def _api_tasks_clear(self):
        with task_lock:
            removed = len(download_tasks)
            download_tasks.clear()
            log(f"已清除全部 {removed} 条任务记录")
            self._json(200, {"removed": removed, "message": f"已清除 {removed} 条记录"})

    def _api_credits(self):
        """返回鸣谢列表数据"""
        credits = [
            {
                "name": "星荧SingGin",
                "desc": "一只初中小龙狼，HEC的开发者",
                "avatar": "/Image/0.jpg",
                "bilibili": "https://space.bilibili.com/3546875225442958"
            },
            {
                "name": "SDCOM",
                "desc": "一只狐狸，macOS版HEC测试者<br>Kext等文件下载机制改进建议提供者",
                "avatar": "/Image/1.webp",
                "bilibili": "https://space.bilibili.com/1658099032"
            },
            {
                "name": "MQ-明秋",
                "desc": "一只小狼，Windows版HEC测试者<br>运行权限更改机制建议提供者",
                "avatar": "/Image/2.jpg",
                "bilibili": "https://space.bilibili.com/1996139276"
            },
            {
                "name": "凌烁Linkstar",
                "desc": "一条海鲜龙，Windows版HEC测试者",
                "avatar": "/Image/3.jpg",
                "bilibili": "https://space.bilibili.com/400154797"
            },
            {
                "name": "φ →（φ → φ)",
                "desc": "一个大学生，macOS版HEC测试者",
                "avatar": "/Image/4.jpg",
                "bilibili": "https://space.bilibili.com/411282991"
            },
            {
                "name": "Bonny_07",
                "desc": "一只天角狐，macOS版HEC测试者<br>安全漏洞反馈者",
                "avatar": "/Image/5.jpg",
                "bilibili": "https://space.bilibili.com/108736539"
            },
            {
                "name": "小杨YANGJL",
                "desc": "一只白色小猫，Windows版HEC测试者<br>镜像下载器漏洞反馈者",
                "avatar": "/Image/6.jpg",
                "bilibili": "https://space.bilibili.com/588041215"
            },
            {
                "name": "Molloy",
                "desc": "一只红色小狼，macOS版HEC测试者<br>代码兼容性问题反馈者",
                "avatar": "/Image/7.jpg",
                "bilibili": "https://space.bilibili.com/10624434"
            }
        ]
        self._json(200, credits)

    # ═══════════════════════════════════════════════════
    #  功能 #2: 备份/恢复
    # ═══════════════════════════════════════════════════

    def _api_backup_list(self):
        """列出所有备份。"""
        backups = []
        if BACKUP_DIR.exists():
            for zf in sorted(BACKUP_DIR.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True):
                st = zf.stat()
                backups.append({
                    "name": zf.name,
                    "size": st.st_size,
                    "created": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                    "path": str(zf),
                })
        self._json(200, {"backups": backups, "dir": str(BACKUP_DIR)})

    def _api_backup_create(self, body):
        """将指定 EFI 项目打包为 ZIP 备份。"""
        project = body.get("project", "")
        if not project or "/" in project or "\\" in project or ".." in project:
            self._json(400, {"error": "非法项目名"})
            return
        src = (EFI_DIR / project).resolve()
        try:
            src.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not src.exists():
            self._json(400, {"error": "项目不存在"})
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_name = f"{project}_{ts}.zip"
        zip_path = BACKUP_DIR / zip_name
        try:
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for f in src.rglob("*"):
                    if f.is_file():
                        zf.write(f, f.relative_to(src))
            log(f"备份已创建: {zip_path}")
            self._json(200, {"message": "备份已创建", "zip": zip_name, "path": str(zip_path)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_backup_restore(self, body):
        """从 ZIP 备份恢复到指定 EFI 项目。"""
        zip_name = body.get("zip", "").strip()
        project = body.get("project", "").strip()
        if not zip_name or not project:
            self._json(400, {"error": "缺少 zip 或 project"})
            return
        if "/" in project or "\\" in project or ".." in project:
            self._json(400, {"error": "非法项目名"})
            return
        zip_path = (BACKUP_DIR / zip_name).resolve()
        try:
            zip_path.relative_to(BACKUP_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "ZIP 路径越界"})
            return
        if not zip_path.exists():
            self._json(400, {"error": "备份文件不存在"})
            return
        dest = (EFI_DIR / project).resolve()
        try:
            dest.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "目标路径越界"})
            return
        try:
            if dest.exists():
                # 先创建当前状态的自动备份
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                auto_bak = BACKUP_DIR / f"{project}_auto_{ts}.zip"
                with zipfile.ZipFile(auto_bak, "w", zipfile.ZIP_DEFLATED) as zf:
                    for f in dest.rglob("*"):
                        if f.is_file():
                            zf.write(f, f.relative_to(dest))
                shutil.rmtree(dest)
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(dest)
            log(f"备份已恢复到: {dest}")
            self._json(200, {"message": "恢复成功", "project": project, "path": str(dest)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_backup_delete(self, body):
        zip_name = body.get("zip", "").strip()
        if not zip_name:
            self._json(400, {"error": "缺少 zip"})
            return
        zip_path = (BACKUP_DIR / zip_name).resolve()
        try:
            zip_path.relative_to(BACKUP_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not zip_path.exists():
            self._json(400, {"error": "备份不存在"})
            return
        try:
            zip_path.unlink()
            log(f"备份已删除: {zip_name}")
            self._json(200, {"message": "已删除"})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_backup_download(self, params):
        """下载备份 ZIP 文件。"""
        zip_name = params.get("zip", [""])[0].strip()
        if not zip_name:
            self._json(400, {"error": "缺少 zip"})
            return
        zip_path = (BACKUP_DIR / zip_name).resolve()
        try:
            zip_path.relative_to(BACKUP_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not zip_path.exists() or not zip_path.is_file():
            self._json(404, {"error": "文件不存在"})
            return
        data = zip_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Disposition", f'attachment; filename="{zip_name}"')
        self.end_headers()
        self.wfile.write(data)

    # ═══════════════════════════════════════════════════
    #  功能 #1: 多 EFI 项目管理
    # ═══════════════════════════════════════════════════

    def _api_efi_projects(self):
        """列出所有 EFI 项目。"""
        projects = []
        if EFI_DIR.exists():
            for d in sorted(EFI_DIR.iterdir()):
                if d.is_dir():
                    has_config = (d / "EFI" / "OC" / "config.plist").exists()
                    projects.append({
                        "name": d.name,
                        "has_config": has_config,
                        "path": str(d),
                    })
        self._json(200, {"projects": projects, "dir": str(EFI_DIR)})

    def _api_project_create(self, body):
        name = body.get("name", "").strip()
        if not name or "/" in name or "\\" in name or ".." in name:
            self._json(400, {"error": "非法项目名"})
            return
        target = (EFI_DIR / name).resolve()
        try:
            target.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if target.exists():
            self._json(400, {"error": "项目已存在"})
            return
        try:
            cfg = create_efi_structure(target)
            log(f"EFI 项目已创建: {name}")
            self._json(200, {"message": "项目已创建", "name": name, "config_plist": str(cfg)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_project_rename(self, body):
        old = body.get("old", "").strip()
        new = body.get("new", "").strip()
        if not old or not new or "/" in old or "\\" in old or ".." in old or "/" in new or "\\" in new or ".." in new:
            self._json(400, {"error": "非法项目名"})
            return
        src = (EFI_DIR / old).resolve()
        dst = (EFI_DIR / new).resolve()
        try:
            src.relative_to(EFI_DIR.resolve())
            dst.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not src.exists():
            self._json(400, {"error": "源项目不存在"})
            return
        if dst.exists():
            self._json(400, {"error": "目标项目名已存在"})
            return
        try:
            src.rename(dst)
            log(f"EFI 项目已重命名: {old} -> {new}")
            self._json(200, {"message": "重命名成功", "old": old, "new": new})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_project_clone(self, body):
        source = body.get("source", "").strip()
        new_name = body.get("new_name", "").strip()
        if not source or not new_name or "/" in source or "\\" in source or ".." in source or "/" in new_name or "\\" in new_name or ".." in new_name:
            self._json(400, {"error": "非法项目名"})
            return
        src = (EFI_DIR / source).resolve()
        dst = (EFI_DIR / new_name).resolve()
        try:
            src.relative_to(EFI_DIR.resolve())
            dst.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not src.exists():
            self._json(400, {"error": "源项目不存在"})
            return
        if dst.exists():
            self._json(400, {"error": "目标项目已存在"})
            return
        try:
            shutil.copytree(src, dst)
            log(f"EFI 项目已克隆: {source} -> {new_name}")
            self._json(200, {"message": "克隆成功", "source": source, "new_name": new_name})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_project_delete(self, body):
        name = body.get("name", "").strip()
        if not name or "/" in name or "\\" in name or ".." in name:
            self._json(400, {"error": "非法项目名"})
            return
        target = (EFI_DIR / name).resolve()
        try:
            target.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not target.exists():
            self._json(400, {"error": "项目不存在"})
            return
        try:
            shutil.rmtree(target)
            log(f"EFI 项目已删除: {name}")
            self._json(200, {"message": "项目已删除"})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_project_switch(self, body):
        """切换当前项目 — 仅返回确认，前端据此刷新。"""
        name = body.get("name", "").strip()
        if not name or "/" in name or "\\" in name or ".." in name:
            self._json(400, {"error": "非法项目名"})
            return
        target = (EFI_DIR / name).resolve()
        try:
            target.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not target.exists():
            self._json(400, {"error": "项目不存在"})
            return
        self._json(200, {"message": "已切换", "project": name})

    # ═══════════════════════════════════════════════════
    #  功能 #3: config.plist 结构校验
    # ═══════════════════════════════════════════════════

    def _api_plist_validate(self, body):
        """校验 config.plist 的完整性，返回问题列表。"""
        data = body.get("data")
        if not data:
            self._json(400, {"error": "缺少 data"})
            return
        issues = []
        if not isinstance(data, dict):
            issues.append({"level": "error", "msg": "config.plist 根节点必须是字典"})
        else:
            # 必装 Kext 检查
            kexts = data.get("Kernel", {}).get("Add", [])
            kext_names = [k.get("BundlePath", "") for k in kexts if isinstance(k, dict)]
            essential = ["Lilu.kext", "VirtualSMC.kext", "WhateverGreen.kext"]
            for ess in essential:
                if ess not in kext_names:
                    issues.append({"level": "warn", "msg": f"缺少必装 Kext: {ess}"})
            # Quirk 与平台匹配检查
            quirks = data.get("Kernel", {}).get("Quirks", {})
            if quirks.get("ProvideCurrentCpuInfo", False) and "CPU-Info.kext" not in kext_names:
                issues.append({"level": "info", "msg": "ProvideCurrentCpuInfo 已启用，建议确认 CPU-Info.kext 是否已安装"})
            # Boot Args 格式
            boot_args = data.get("NVRAM", {}).get("Add", {}).get("7C436110-AB2A-4BBB-A880-FE41995C9F82", {}).get("boot-args", "")
            if isinstance(boot_args, str):
                if "-v" not in boot_args:
                    issues.append({"level": "info", "msg": "boot-args 中未包含 -v（详细模式），排错时建议添加"})
            # ACPI 检查
            acpi_add = data.get("ACPI", {}).get("Add", [])
            if not acpi_add:
                issues.append({"level": "warn", "msg": "ACPI -> Add 为空，至少应包含 SSDT-EC/SSDT-PLUG"})
            # SMBIOS 检查
            smbios = data.get("PlatformInfo", {}).get("Generic", {})
            if not smbios.get("MLB") or not smbios.get("SystemSerialNumber"):
                issues.append({"level": "error", "msg": "SMBIOS 信息不完整（缺少 MLB 或序列号）"})
            # UEFI 驱动检查
            drivers = data.get("UEFI", {}).get("Drivers", [])
            if not drivers:
                issues.append({"level": "error", "msg": "UEFI -> Drivers 为空，OpenCore 无法启动"})
        self._json(200, {"issues": issues, "valid": len([i for i in issues if i["level"] == "error"]) == 0})

    # ═══════════════════════════════════════════════════
    #  功能 #4: 导出/导入配置包
    # ═══════════════════════════════════════════════════

    def _api_efi_export(self, body):
        """导出整个 EFI 配置包（包含 Kexts、ACPI、Drivers、config.plist）。"""
        project = body.get("project", "").strip()
        if not project or "/" in project or "\\" in project or ".." in project:
            self._json(400, {"error": "非法项目名"})
            return
        src = (EFI_DIR / project).resolve()
        try:
            src.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "路径越界"})
            return
        if not src.exists():
            self._json(400, {"error": "项目不存在"})
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_name = f"HEC_{project}_{ts}.zip"
        zip_path = BACKUP_DIR / zip_name
        try:
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for f in src.rglob("*"):
                    if f.is_file():
                        zf.write(f, f"EFI/{f.relative_to(src)}")
                for extra_dir in [KEXT_DIR, ACPI_DIR]:
                    if extra_dir.exists():
                        for f in extra_dir.rglob("*"):
                            if f.is_file():
                                zf.write(f, f"{extra_dir.name}/{f.relative_to(extra_dir)}")
            log(f"配置包已导出: {zip_path}")
            self._json(200, {"message": "导出成功", "zip": zip_name, "path": str(zip_path)})
        except Exception as e:
            self._json(500, {"error": str(e)})

    def _api_efi_import(self, body):
        """从 ZIP 导入配置包。支持 base64 上传和现有文件导入。"""
        zip_name = body.get("zip", "").strip()
        project = body.get("project", "").strip()
        b64_data = body.get("data", "")
        if not zip_name or not project:
            self._json(400, {"error": "缺少 zip 或 project"})
            return
        if "/" in project or "\\" in project or ".." in project:
            self._json(400, {"error": "非法项目名"})
            return
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        zip_path = BACKUP_DIR / zip_name
        # 如果传了 base64 数据，先写入文件
        if b64_data:
            try:
                import base64
                raw = base64.b64decode(b64_data)
                zip_path.write_bytes(raw)
            except Exception as e:
                self._json(400, {"error": f"ZIP 数据解码失败: {e}"})
                return
        zip_path = zip_path.resolve()
        try:
            zip_path.relative_to(BACKUP_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "ZIP 路径越界"})
            return
        if not zip_path.exists():
            self._json(400, {"error": "ZIP 文件不存在"})
            return
        dest = (EFI_DIR / project).resolve()
        try:
            dest.relative_to(EFI_DIR.resolve())
        except ValueError:
            self._json(403, {"error": "目标路径越界"})
            return
        try:
            if dest.exists():
                shutil.rmtree(dest)
            dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zip_path, "r") as zf:
                members = zf.namelist()
                for m in members:
                    if m.startswith("EFI/"):
                        zf.extract(m, dest)
                efi_sub = dest / "EFI"
                if efi_sub.exists():
                    for item in efi_sub.iterdir():
                        item.rename(dest / item.name)
                    efi_sub.rmdir()
            log(f"配置包已导入: {project}")
            self._json(200, {"message": "导入成功", "project": project})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ═══════════════════════════════════════════════════
    #  功能 #6: 硬件自动检测
    # ═══════════════════════════════════════════════════

    def _api_hardware_detect(self):
        """检测当前硬件信息并推荐配置。"""
        info = {"platform": sys.platform, "cpu": {}, "gpu": [], "network": [], "audio": [], "recommendations": []}
        if sys.platform == "win32":
            try:
                import subprocess
                def _ps(cmd):
                    return subprocess.check_output(
                        ["powershell", "-NoProfile", "-Command",
                         f"[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {cmd}"],
                        text=True, encoding="utf-8", errors="ignore", timeout=15
                    )
                # CPU
                cpu_name = _ps("(Get-CimInstance Win32_Processor).Name").strip()
                if cpu_name:
                    info["cpu"]["name"] = cpu_name
                    if "Intel" in cpu_name:
                        info["cpu"]["vendor"] = "Intel"
                        info["cpu"]["gen"] = self._detect_intel_gen(cpu_name)
                    elif "AMD" in cpu_name:
                        info["cpu"]["vendor"] = "AMD"
                # GPU
                gpu_names = _ps("Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name").strip()
                for g in gpu_names.splitlines():
                    g = g.strip()
                    if g:
                        info["gpu"].append(g)
                # Network (exclude virtual adapters)
                net_names = _ps("Get-CimInstance Win32_NetworkAdapter | Where-Object { $_.NetConnectionStatus -and $_.Name -notmatch 'Virtual|Hyper-V|WAN|Bluetooth|Tunnel' } | Select-Object -ExpandProperty Name").strip()
                for n in net_names.splitlines():
                    n = n.strip()
                    if n:
                        info["network"].append(n)
                # Audio
                audio_names = _ps("Get-CimInstance Win32_SoundDevice | Select-Object -ExpandProperty Name").strip()
                for a in audio_names.splitlines():
                    a = a.strip()
                    if a:
                        info["audio"].append(a)
            except Exception as e:
                info["error"] = f"硬件检测失败: {e}"
        elif sys.platform.startswith("linux"):
            try:
                import subprocess
                with open("/proc/cpuinfo") as f:
                    for line in f:
                        if line.startswith("model name"):
                            info["cpu"]["name"] = line.split(":", 1)[1].strip()
                            if "Intel" in info["cpu"]["name"]:
                                info["cpu"]["vendor"] = "Intel"
                            elif "AMD" in info["cpu"]["name"]:
                                info["cpu"]["vendor"] = "AMD"
                            break
                try:
                    gpu_out = subprocess.check_output(["lspci"], text=True, errors="ignore")
                    for line in gpu_out.splitlines():
                        if "VGA" in line or "3D" in line:
                            info["gpu"].append(line.split(":", 2)[-1].strip())
                except FileNotFoundError:
                    pass
                try:
                    net_out = subprocess.check_output(["lspci"], text=True, errors="ignore")
                    for line in net_out.splitlines():
                        if "Ethernet" in line or "Network" in line:
                            info["network"].append(line.split(":", 2)[-1].strip())
                except FileNotFoundError:
                    pass
                try:
                    audio_out = subprocess.check_output(["lspci"], text=True, errors="ignore")
                    for line in audio_out.splitlines():
                        if "Audio" in line:
                            info["audio"].append(line.split(":", 2)[-1].strip())
                except FileNotFoundError:
                    pass
            except Exception as e:
                info["error"] = f"硬件检测失败: {e}"
        else:
            info["error"] = f"当前平台 {sys.platform} 暂不支持硬件自动检测"
        info["recommendations"] = self._generate_recommendations(info)
        self._json(200, info)

    def _detect_intel_gen(self, cpu_name: str) -> str:
        """从 CPU 名称判断 Intel 代际。"""
        m = re.search(r"i[3579]-(\d+)", cpu_name)
        if m:
            num_str = m.group(1)
            # 10th-14th gen: 型号开头两位数即为代际（10/11/12/13/14）
            for two_digit in ['14', '13', '12', '11', '10']:
                if num_str.startswith(two_digit):
                    return f"第 {two_digit} 代"
            # 2nd-9th gen: 第一位数字即为代际
            gen = num_str[0]
            return f"第 {gen} 代"
        return "未知"

    def _generate_recommendations(self, info: dict) -> list:
        """根据硬件信息生成推荐配置。"""
        recs = []
        cpu = info.get("cpu", {})
        vendor = cpu.get("vendor", "")
        gen = cpu.get("gen", "")
        if vendor == "Intel":
            if "第 4" in gen or "第 5" in gen:
                recs.append({"type": "platform", "value": "Haswell/Broadwell", "desc": "4-5 代 Intel 平台"})
                recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
                recs.append({"type": "kext", "value": "IntelMausi", "desc": "Intel 网卡驱动"})
                recs.append({"type": "ssdt", "value": "SSDT-PLUG", "desc": "CPU 电源管理"})
                recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
            elif "第 6" in gen or "第 7" in gen:
                recs.append({"type": "platform", "value": "Skylake/KabyLake", "desc": "6-7 代 Intel 平台"})
                recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
                recs.append({"type": "ssdt", "value": "SSDT-PLUG", "desc": "CPU 电源管理"})
                recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
            elif "第 8" in gen or "第 9" in gen:
                recs.append({"type": "platform", "value": "CoffeeLake", "desc": "8-9 代 Intel 平台"})
                recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
                recs.append({"type": "kext", "value": "IntelMausi", "desc": "Intel 网卡驱动"})
                recs.append({"type": "ssdt", "value": "SSDT-PLUG", "desc": "CPU 电源管理"})
                recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
                recs.append({"type": "ssdt", "value": "SSDT-PMC", "desc": "NVRAM 支持（CoffeeLake 需要）"})
            elif "第 10" in gen or "第 11" in gen:
                recs.append({"type": "platform", "value": "CometLake", "desc": "10-11 代 Intel 平台"})
                recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
                recs.append({"type": "ssdt", "value": "SSDT-PLUG", "desc": "CPU 电源管理"})
                recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
                recs.append({"type": "ssdt", "value": "SSDT-AWAC", "desc": "AWAC 时钟补丁"})
            elif "第 12" in gen or "第 13" in gen or "第 14" in gen:
                recs.append({"type": "platform", "value": "AlderLake", "desc": "12-14 代 Intel 平台"})
                recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
                recs.append({"type": "ssdt", "value": "SSDT-PLUG", "desc": "CPU 电源管理"})
                recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
                recs.append({"type": "ssdt", "value": "SSDT-AWAC", "desc": "AWAC 时钟补丁"})
                recs.append({"type": "ssdt", "value": "SSDT-CPUR", "desc": "CPU 识别补丁（大小核需要）"})
        elif vendor == "AMD":
            recs.append({"type": "platform", "value": "AMD", "desc": "AMD CPU 平台"})
            recs.append({"type": "kext", "value": "AppleALC", "desc": "声卡驱动"})
            recs.append({"type": "kext", "value": "Lilu", "desc": "Lilu 插件框架"})
            recs.append({"type": "ssdt", "value": "SSDT-EC", "desc": "EC 控制器补丁"})
            recs.append({"type": "ssdt", "value": "SSDT-CPUR", "desc": "AMD CPU 支持补丁"})
        for gpu in info.get("gpu", []):
            gpu_lower = gpu.lower()
            if "nvidia" in gpu_lower or "geforce" in gpu_lower:
                recs.append({"type": "note", "value": "", "desc": f"检测到 NVIDIA 显卡 ({gpu}) — macOS 12+ 不支持独立 NVIDIA 显卡，建议使用核显或换 AMD 显卡"})
            elif "amd" in gpu_lower or "radeon" in gpu_lower:
                recs.append({"type": "note", "value": "", "desc": f"检测到 AMD 显卡 ({gpu}) — 兼容性良好，配合 WhateverGreen 使用"})
            elif "intel" in gpu_lower:
                recs.append({"type": "note", "value": "", "desc": f"检测到 Intel 核显 ({gpu}) — 需要确认具体型号是否受支持"})
        for net in info.get("network", []):
            net_lower = net.lower()
            if "intel" in net_lower:
                recs.append({"type": "kext", "value": "IntelMausi", "desc": f"Intel 网卡 ({net})"})
            elif "realtek" in net_lower and "8111" in net_lower:
                recs.append({"type": "kext", "value": "RealtekRTL8111", "desc": f"Realtek 网卡 ({net})"})
            elif "broadcom" in net_lower or "bcm" in net_lower:
                recs.append({"type": "kext", "value": "AirportBrcmFixup", "desc": f"博通网卡/WiFi ({net})"})
        for audio in info.get("audio", []):
            if any(k in audio.lower() for k in ["realtek", "alc", "audio"]):
                recs.append({"type": "kext", "value": "AppleALC", "desc": f"Realtek 声卡 ({audio})"})
        return recs

    def _serve_image(self, path):
        """提供 Image/ 目录下的静态图片文件（路径穿越防护）"""
        import mimetypes
        script_dir  = Path(__file__).parent
        image_dir   = (script_dir / "Image").resolve()
        # 拼接后立刻 resolve()，解析所有 .. 和软链接
        rel         = path.lstrip("/")           # Image/0.jpg
        file_path   = (script_dir / rel).resolve()
        # 严格校验：解析后的路径必须在 Image/ 目录内
        try:
            file_path.relative_to(image_dir)
        except ValueError:
            self.send_response(403)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if not file_path.exists() or not file_path.is_file():
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        mime = mime or "application/octet-stream"
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _api_log(self):
        lines = []
        if LOG_FILE.exists():
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()[-200:]
        self._json(200, {"lines": lines})

    # ── GitHub 代理设置 ───────────────────────
    def _api_settings_get(self):
        node = next((k for k, v in GH_PROXY_NODES.items() if v == _gh_proxy_prefix),
                    "关闭（直连 GitHub）")
        saved = _load_settings_file().get("gh_proxy_node", "")
        self._json(200, {
            "gh_proxy_prefix":  _gh_proxy_prefix,
            "gh_proxy_node":    node,
            "gh_proxy_nodes":   list(GH_PROXY_NODES.keys()),
            "gh_proxy_prefixes": GH_PROXY_NODES,
            "gh_proxy_enabled": bool(_gh_proxy_prefix),
            "gh_proxy_saved_node": saved,
            "gh_proxy_persistent": saved == node,
            "settings_file": str(SETTINGS_FILE),
        })

    def _api_settings_probe_nodes(self):
        """自动测一遍全部加速节点，返回可用性与延迟列表。"""
        try:
            self._json(200, probe_gh_proxy_nodes())
        except Exception as e:
            log(f"加速节点探测失败: {e}", "WARN")
            self._json(500, {"error": f"节点探测失败: {e}"})

    def _api_settings_set(self, body):
        global _gh_proxy_prefix
        node_name = body.get("gh_proxy_node", "")
        if node_name in GH_PROXY_NODES:
            _gh_proxy_prefix = GH_PROXY_NODES[node_name]
            # 持久化到 settings.json，重启服务后仍使用用户选定的节点
            try:
                settings = _load_settings_file()
                settings["gh_proxy_node"] = node_name
                SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
                with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                    json.dump(settings, f, ensure_ascii=False, indent=2)
            except Exception as e:
                log(f"保存 GitHub 代理设置失败: {e}", "WARN")
            status = "已开启" if _gh_proxy_prefix else "已关闭（直连）"
            log(f"GitHub 代理切换 → {node_name}  {status}（下载仅使用该节点）")
            self._json(200, {
                "ok": True,
                "gh_proxy_prefix": _gh_proxy_prefix,
                "gh_proxy_node":   node_name,
                "message": f"GitHub 加速{status}：{node_name}（下载仅使用该节点）",
            })
        else:
            # 不再允许自定义 gh_proxy_prefix（防止 CSRF 劫持下载流量）
            self._json(400, {"error": f"未知节点: {node_name}，请选择内置节点"})

    # ── macOS 下载 ──────────
    def _api_macos_download(self, body):
        version_name = body.get("version", "")
        task_id      = f"macos_{int(time.time())}"

        product = None
        for p in MACOS_PRODUCTS:
            if p["name"] == version_name or version_name in p["name"]:
                product = p
                break
        if not product:
            self._json(400, {"error": f"未知版本: {version_name}"})
            return

        # ── 冷却检查 ──
        # 1) 检查是否已有下载正在进行
        if _macos_dl_in_progress:
            self._json(429, {"error": "⚠️ 已有一个 macOS 镜像下载任务正在进行，请等待当前下载完成后再试。"})
            return
        # 2) 检查冷却期是否已过
        if _macos_dl_last_finish_time > 0:
            elapsed = time.time() - _macos_dl_last_finish_time
            remaining = _MACOS_COOLDOWN_SEC - elapsed
            if remaining > 0:
                self._json(429, {
                    "error": f"⏳ 下载冷却中，请等待 {int(remaining)} 秒后再试。\n"
                             f"Apple 服务器对短时间内的连续请求会限流，冷却是为了保证下载成功率。",
                    "cooldown": int(remaining),
                })
                return

        board_id = product["b"]
        mlb      = product["m"]
        os_type  = product["os_type"]
        verdir  = MACOS_DIR / version_name.replace(" ", "_").replace("/", "-")
        outdir  = verdir / "com.apple.recovery.boot"

        def worker():
            global _macos_dl_in_progress, _macos_dl_last_finish_time
            with _macos_dl_lock:
                _macos_dl_in_progress = True
            log(f"macOS 下载任务启动: {version_name}  board={board_id}  os_type={os_type}")
            push_progress(task_id, 1, "running", f"准备下载 {version_name}...")
            try:
                def cb(pct, detail):
                    status = "running"
                    if pct < 0:
                        pct = -1
                    push_progress(task_id, max(pct, 0), status, detail)
                    log(detail)

                dmg, cnk = macrecovery_download(board_id, mlb, os_type, outdir, cb)
                push_progress(task_id, 100, "done",
                              f"✅ 下载完成！\n  DMG: {dmg}\n  CNK: {cnk}")
                log(f"macOS 下载完成: {dmg}")
            except Exception as e:
                err = traceback.format_exc()
                push_progress(task_id, 0, "error", f"❌ 下载失败: {e}")
                log(f"macOS 下载失败: {err}", "ERROR")
            finally:
                with _macos_dl_lock:
                    _macos_dl_in_progress = False
                    _macos_dl_last_finish_time = time.time()
                log(f"macOS 下载冷却计时开始（{_MACOS_COOLDOWN_SEC}秒）")

        threading.Thread(target=worker, daemon=True).start()
        self._json(200, {
            "task_id": task_id,
            "version": version_name,
            "board_id": board_id,
            "outdir": str(verdir),
        })


# ─────────────────────────────────────────────
#  启动
# ─────────────────────────────────────────────
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        return "127.0.0.1"

def _find_free_port(preferred: int = 8888, max_tries: int = 20) -> int:
    """从 preferred 端口开始尝试，被占用则自动 +1，最多尝试 max_tries 次。"""
    for offset in range(max_tries):
        port = preferred + offset
        if port > 65535:
            break
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("127.0.0.1", port))
                return port
        except OSError:
            continue
    return -1  # 全部失败

def _open_browser(url: str):
    """跨平台自动打开浏览器（使用标准库 webbrowser 模块）。"""
    import webbrowser
    try:
        # webbrowser.open 内部会根据平台选择 os.startfile / open / xdg-open 等
        # new=2 表示在新标签页打开，autoraise=True 让窗口前置
        ok = webbrowser.open(url, new=2, autoraise=True)
        if not ok:
            # webbrowser.open 返回 False 时回退到手动调用
            import subprocess
            if sys.platform == "win32":
                os.startfile(url)  # type: ignore
            elif sys.platform == "darwin":
                subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                # Linux: 依次尝试 xdg-open / sensible-browser / x-www-browser
                for cmd in (["xdg-open", url], ["sensible-browser", url], ["x-www-browser", url]):
                    try:
                        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        return
                    except FileNotFoundError:
                        continue
    except Exception as e:
        log(f"自动打开浏览器失败: {e}，请手动访问 {url}")

# ── 设置文件路径 ──
SETTINGS_FILE = BASE_DIR / "settings.json"

def _load_settings_file() -> dict:
    """从 settings.json 加载用户设置，合并默认值。"""
    defaults = {"gh_proxy_node": "gh.llkk.cc（推荐/Cloudflare）", "download_path": "", "port": 8888, "auto_browser": True}
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                user = json.load(f)
            defaults.update(user)
        except Exception:
            pass
    # 向后兼容：旧版使用 no_browser（True=不打开），新版使用 auto_browser（True=打开）
    if "no_browser" in defaults and "auto_browser" not in defaults:
        defaults["auto_browser"] = not defaults.pop("no_browser")
    elif "no_browser" in defaults:
        defaults.pop("no_browser")  # 两个都存在时以 auto_browser 为准，删除旧字段
    return defaults

def _apply_settings(settings: dict):
    """将 settings.json 中的配置应用到全局变量。"""
    global _gh_proxy_prefix
    node_name = settings.get("gh_proxy_node", "")
    if node_name in GH_PROXY_NODES:
        _gh_proxy_prefix = GH_PROXY_NODES[node_name]
        log(f"已从 settings.json 恢复加速节点: {node_name}（{_gh_proxy_prefix or '直连'}）")
    elif node_name:
        log(f"settings.json 中加速节点未知: {node_name}，沿用默认节点", "WARN")

# ─────────────────────────────────────────────
#  CLI 交互式终端
# ─────────────────────────────────────────────

_CLI_VERSION = "Hackintosh EFI Configurator v2.0"

# 命令别名映射
_CLI_ALIASES = {
    "lp": "list-platforms", "use": "apply-platform", "hc": "health-check",
    "lk": "list-kexts", "cu": "check-updates", "ld": "list-disks",
    "st": "status", "ver": "version", "cls": "clear",
    "quit": "exit", "q": "exit", "?": "help",
}

# 命令详情（用于 help <command>）
_CLI_HELP_DETAIL = {
    "list-platforms":  ("列出所有可用平台预设", "list-platforms", "显示所有支持的平台预设，包括 Key、名称、SMBIOS 和推荐 Kexts。"),
    "apply-platform":  ("应用平台预设到 config.plist", "apply-platform --platform <key> [--config <path>]", "将指定平台的 SMBIOS、Kernel/Booter Quirks、boot-args 写入 config.plist。\n  不指定 --config 时自动查找工作目录下的 config.plist。"),
    "health-check":    ("运行健康检查", "health-check", "检查 config.plist 完整性、SMBIOS 有效性、Kext 依赖链等。"),
    "sanitize":        ("生成脱敏 config.plist", "sanitize [--config <path>] [--output <path>]", "替换 Serial/MLB/UUID/ROM 为占位符，生成可安全分享的副本。\n  默认输出到 config_sanitized.plist。"),
    "list-kexts":      ("列出已安装 Kext", "list-kexts", "扫描 Kexts 目录，显示每个 Kext 的名称和版本号。"),
    "check-updates":   ("检查 Kext 更新", "check-updates", "对比已安装 Kext 版本与 GitHub Releases 最新版本，显示可更新的 Kext。"),
    "list-disks":      ("列出磁盘和 EFI 分区", "list-disks", "跨平台磁盘扫描：macOS(diskutil)、Linux(lsblk)、Windows(Get-Partition)。"),
    "mount-efi":       ("挂载 EFI 分区", "mount-efi --device <path> [--mount-point <path>]", "挂载指定 EFI 分区。macOS 用 diskutil，Linux 用 mount，Windows 需卷 GUID。"),
    "unmount-efi":     ("卸载 EFI 分区", "unmount-efi [--mount-point <path>]", "卸载已挂载的 EFI 分区。默认 macOS=/Volumes/EFI, Linux=/mnt/efi。"),
    "status":          ("显示当前状态", "status", "显示工作目录、config.plist 路径、已安装 Kext/SSDT/Driver 数量、OpenCore 状态。"),
    "version":         ("显示版本信息", "version", "显示工具版本、Python 版本、运行平台和工作目录。"),
    "web":             ("启动 Web 服务器", "web", "退出终端并启动 Web GUI 服务器，自动打开浏览器。"),
    "clear":           ("清屏", "clear", "清除终端屏幕上的所有输出。"),
    "help":            ("显示帮助", "help [命令名]", "不带参数显示所有命令列表，带参数显示指定命令的详细用法。"),
    "exit":            ("退出终端", "exit", "退出交互式终端。也可用 quit 或 q。"),
}


def _cli_banner():
    """显示欢迎横幅。"""
    # Windows 下启用 ANSI 颜色
    if sys.platform == "win32":
        os.system("")
    print()
    print("  ╔══════════════════════════════════════════════╗")
    print("  ║     Hackintosh EFI Configurator - 终端      ║")
    print("  ╚══════════════════════════════════════════════╝")
    print()
    print(f"  版本: {_CLI_VERSION}")
    print(f"  Python {sys.version.split()[0]}  |  平台: {sys.platform}")
    print(f"  工作目录: {BASE_DIR}")
    print(f"  ───────────────────────────────────────────────")
    print(f"  输入 'help' 查看命令列表, 'exit' 退出")
    print()


def _cli_status():
    """显示当前状态。"""
    print(f"  ┌─────────────────────────────────────────┐")
    print(f"  │ 📁 工作目录:  {str(BASE_DIR):<26}│")
    configs = list(EFI_DIR.rglob("config.plist"))
    cfg_str = str(configs[0].name) if configs else "未找到"
    print(f"  │ 📄 Config:    {cfg_str:<26}│")
    kexts = list_kexts_in_dir(KEXT_DIR)
    print(f"  │ 📦 Kexts:     {str(len(kexts)) + ' 个已安装':<26}│")
    acpis = list(ACPI_DIR.glob("*.aml")) if ACPI_DIR.exists() else []
    print(f"  │ 📋 SSDTs:     {str(len(acpis)) + ' 个已安装':<26}│")
    drvs = list(TOOLS_DIR.glob("*.efi")) if TOOLS_DIR.exists() else []
    print(f"  │ 🔌 Drivers:   {str(len(drvs)) + ' 个已安装':<26}│")
    oc_file = OC_DIR / "OpenCore.efi" if OC_DIR.exists() else None
    oc_str = "已安装" if oc_file and oc_file.exists() else "未安装"
    print(f"  │ 🔧 OpenCore:  {oc_str:<26}│")
    print(f"  └─────────────────────────────────────────┘")


def _cli_help(cmd=None):
    """显示帮助。"""
    if cmd:
        cmd = _CLI_ALIASES.get(cmd, cmd)
        if cmd in _CLI_HELP_DETAIL:
            desc, usage, detail = _CLI_HELP_DETAIL[cmd]
            print()
            print(f"  \033[1m{cmd}\033[0m")
            print(f"  {'─' * 45}")
            print(f"  说明: {desc}")
            print(f"  用法: {usage}")
            print(f"  详情: {detail}")
            print()
        else:
            print(f"  ❌ 未知命令: {cmd}")
            print(f"  输入 'help' 查看所有可用命令")
    else:
        print("""
  ┌── 平台与配置 ────────────────────────────────┐
  │  list-platforms [lp]    列出所有平台预设
  │  apply-platform [use]   应用平台预设 (--platform <key>)
  │  health-check   [hc]    运行健康检查
  │  sanitize               生成脱敏 config (--output <path>)
  │  status         [st]    显示当前状态
  │
  ├── Kext 管理 ────────────────────────────────┤
  │  list-kexts    [lk]     列出已安装 Kext
  │  check-updates [cu]     检查 Kext 更新
  │
  ├── 磁盘与 EFI ───────────────────────────────┤
  │  list-disks    [ld]     列出磁盘和 EFI 分区
  │  mount-efi              挂载 EFI 分区 (--device <path>)
  │  unmount-efi            卸载 EFI 分区 (--mount-point <path>)
  │
  ├── 终端控制 ─────────────────────────────────┤
  │  help [命令]            显示帮助
  │  clear  [cls]           清屏
  │  web                    启动 Web 服务器
  │  version [ver]          显示版本信息
  │  exit   [quit/q]        退出终端
  │
  ├── 其他 ─────────────────────────────────────┤
  │  !<shell命令>           执行系统 Shell 命令
  └─────────────────────────────────────────────┘

  提示: help <命令> 查看详细用法 | !<命令> 执行系统 Shell 命令
""")

def _cli_list_platforms():
    print(f"{'Key':<30} {'名称':<25} {'SMBIOS':<20} {'Kexts'}")
    print("-" * 100)
    for key, guide in PLATFORM_GUIDE.items():
        kexts = ", ".join(guide.get("kexts", [])[:3])
        if len(guide.get("kexts", [])) > 3:
            kexts += f" ... (+{len(guide['kexts']) - 3})"
        print(f"{key:<30} {guide['name']:<25} {guide['smbios']:<20} {kexts}")

def _cli_apply_platform(platform_key, config_path=None):
    if platform_key not in PLATFORM_GUIDE:
        print(f"  ❌ 未知平台: {platform_key}")
        print(f"  可用平台: {', '.join(PLATFORM_GUIDE.keys())}")
        return
    if not config_path:
        configs = list(EFI_DIR.rglob("config.plist"))
        if not configs:
            print("  ❌ 未找到 config.plist，请用 --config 指定路径")
            return
        config_path = str(configs[0])
    p = Path(config_path)
    if not p.exists():
        print(f"  ❌ 文件不存在: {config_path}")
        return
    guide = PLATFORM_GUIDE[platform_key]
    try:
        data = read_plist(p)
        data.setdefault("PlatformInfo", {}).setdefault("Generic", {})["SystemProductName"] = guide["smbios"]
        kq = data.setdefault("Kernel", {}).setdefault("Quirks", {})
        kq.update(guide.get("kernel_quirks", {}))
        bq = data.setdefault("Booter", {}).setdefault("Quirks", {})
        bq.update(guide.get("booter_quirks", {}))
        guid = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
        data.setdefault("NVRAM", {}).setdefault("Add", {}).setdefault(guid, {})["boot-args"] = guide.get("boot_args", "")
        write_plist(p, data)
        print(f"  ✅ 已应用平台配置: {guide['name']} → {config_path}")
        print(f"     SMBIOS: {guide['smbios']}")
        print(f"     推荐 Kexts: {', '.join(guide.get('kexts', []))}")
        print(f"     推荐 SSDTs: {', '.join(guide.get('ssdts', []))}")
        print(f"     推荐驱动: {', '.join(guide.get('drivers', []))}")
    except Exception as e:
        print(f"  ❌ 应用失败: {e}")

def _cli_health_check():
    issues = []
    configs = list(EFI_DIR.rglob("config.plist"))
    if not configs:
        print("  ⚠️ 未找到 config.plist")
        return
    config_path = configs[0]
    try:
        config_data = read_plist(config_path)
    except Exception as e:
        print(f"  ❌ config.plist 读取失败: {e}")
        return
    # 检查基本节点
    for node in ["PlatformInfo", "Kernel", "NVRAM", "UEFI"]:
        if node not in config_data:
            issues.append(("error", f"缺少关键节点: {node}"))
    # 检查 SMBIOS
    pi = config_data.get("PlatformInfo", {})
    generic = pi.get("Generic", {})
    for field in ["SystemProductName", "SystemSerialNumber", "MLB", "SystemUUID"]:
        val = generic.get(field, "")
        if not val or val.startswith("XXX") or val == "00000000-0000-0000-0000-000000000000":
            issues.append(("warn", f"SMBIOS.{field} 为空或占位符"))
    # 检查 Kext 依赖
    kext_names = set()
    for k in KEXT_DIR.iterdir():
        if k.is_dir() and k.name.endswith(".kext"):
            kext_names.add(k.name.replace(".kext", ""))
    for kname, dep_info in KEXT_DEPS.items():
        if kname in kext_names:
            for dep in dep_info.get("deps", []):
                if dep not in kext_names:
                    issues.append(("error", f"{kname}.kext 依赖 {dep}.kext，但 {dep}.kext 未安装"))
    # 检查 config 中的 Kext 条目与实际文件
    kernel_add = config_data.get("Kernel", {}).get("Add", [])
    if not kernel_add:
        issues.append(("warn", "Kernel.Add 为空，未配置任何 Kext"))
    # 输出
    errors = [i for i in issues if i[0] == "error"]
    warns = [i for i in issues if i[0] == "warn"]
    print(f"  健康检查报告 — {config_path}")
    print(f"  {'=' * 50}")
    print(f"  ❌ 错误: {len(errors)}  |  ⚠️ 警告: {len(warns)}")
    print(f"  {'=' * 50}")
    for level, msg in issues:
        icon = "❌" if level == "error" else "⚠️"
        print(f"  {icon} [{level}] {msg}")
    if not issues:
        print("  ✅ 未发现问题")
    print(f"  已安装 Kext: {', '.join(sorted(kext_names)) if kext_names else '无'}")

def _cli_sanitize(config_path=None, output_path=None):
    if not config_path:
        configs = list(EFI_DIR.rglob("config.plist"))
        if not configs:
            print("  ❌ 未找到 config.plist，请用 --config 指定路径")
            return
        config_path = str(configs[0])
    p = Path(config_path)
    if not p.exists():
        print(f"  ❌ 文件不存在: {config_path}")
        return
    if not output_path:
        output_path = str(p.parent / "config_sanitized.plist")
    try:
        data = read_plist(p)
        generic = data.get("PlatformInfo", {}).get("Generic", {})
        generic["SystemSerialNumber"] = "XXXXXXXXXXXX"
        generic["MLB"] = "XXXXXXXXXXXXXXXXX"
        generic["SystemUUID"] = "00000000-0000-0000-0000-000000000000"
        generic["ROM"] = b"\x00" * 6
        # NVRAM 敏感变量
        nvram_add = data.get("NVRAM", {}).get("Add", {})
        for guid, vars_dict in nvram_add.items():
            for key in list(vars_dict.keys()):
                if "serial" in key.lower() or "mlb" in key.lower():
                    vars_dict[key] = "XXXXXXXXXXXX"
        write_plist(Path(output_path), data)
        print(f"  ✅ 脱敏配置已生成: {output_path}")
        print(f"     原始文件: {config_path}")
        print(f"     已替换: Serial, MLB, UUID, ROM, NVRAM 敏感变量")
    except Exception as e:
        print(f"  ❌ 脱敏失败: {e}")

def _cli_list_kexts():
    kexts = list_kexts_in_dir(KEXT_DIR)
    if not kexts:
        print("  未安装任何 Kext")
        return
    print(f"  已安装 Kext ({len(kexts)} 个):")
    print(f"  {'=' * 50}")
    for k in kexts:
        # 尝试读取版本
        info_plist = KEXT_DIR / k / "Contents" / "Info.plist"
        if not info_plist.exists():
            info_plist = KEXT_DIR / k / "Info.plist"
        ver = "?"
        if info_plist.exists():
            try:
                info = read_plist(info_plist)
                ver = info.get("CFBundleShortVersionString", "?")
            except Exception:
                pass
        print(f"  📦 {k:<35} v{ver}")

def _cli_check_updates():
    kexts = list_kexts_in_dir(KEXT_DIR)
    if not kexts:
        print("  未安装任何 Kext")
        return
    print(f"  检查 Kext 更新 ({len(kexts)} 个)...")
    print(f"  {'=' * 60}")
    for kname in kexts:
        short = kname.replace(".kext", "")
        info_plist = KEXT_DIR / kname / "Contents" / "Info.plist"
        if not info_plist.exists():
            info_plist = KEXT_DIR / kname / "Info.plist"
        if not info_plist.exists():
            print(f"  ⏭️  {short:<30} 跳过（无 Info.plist）")
            continue
        try:
            info = read_plist(info_plist)
            local_ver = str(info.get("CFBundleShortVersionString", "?"))
        except Exception:
            local_ver = "?"
        if short not in KEXT_CATALOG:
            print(f"  ⏭️  {short:<30} v{local_ver}（不在目录中，跳过）")
            continue
        cat = KEXT_CATALOG[short]
        try:
            latest = get_github_latest_release(cat["repo"])
            latest_tag = latest.get("tag_name", "?")
            # 简单版本对比
            newer = _compare_versions(latest_tag.lstrip("v"), local_ver.lstrip("v"))
            if newer > 0:
                print(f"  🆙  {short:<30} v{local_ver:<12} → {latest_tag}")
            else:
                print(f"  ✅  {short:<30} v{local_ver:<12} (最新)")
        except Exception as e:
            print(f"  ❓  {short:<30} v{local_ver} (检查失败: {e})")

def _compare_versions(v1, v2):
    """比较两个版本号，返回 >0 如果 v1>v2，=0 相等，<0 v1<v2"""
    def _parse(v):
        parts = re.findall(r"\d+", v)
        return tuple(int(x) for x in parts)
    try:
        a, b = _parse(v1), _parse(v2)
        # 补齐长度
        while len(a) < len(b): a += (0,)
        while len(b) < len(a): b += (0,)
        return (a > b) - (a < b)
    except Exception:
        return 0

def _cli_list_disks():
    import subprocess
    plat = sys.platform
    print(f"  平台: {plat}")
    print(f"  {'=' * 60}")
    try:
        if plat == "darwin":
            out = subprocess.check_output(["diskutil", "list"], text=True, encoding="utf-8", errors="ignore", timeout=60)
            print(out)
            # 高亮 EFI 分区
            for line in out.splitlines():
                if "EFI" in line and "disk" in line:
                    print(f"  >>> EFI 分区: {line.strip()}")
        elif plat.startswith("linux"):
            out = subprocess.check_output(["lsblk", "-o", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,PARTTYPENAME"], text=True, encoding="utf-8", errors="ignore", timeout=60)
            print(out)
            for line in out.splitlines():
                if "EFI" in line.upper():
                    print(f"  >>> EFI 分区: {line.strip()}")
        elif plat == "win32":
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command",
                 "$OutputEncoding = [System.Text.Encoding]::UTF8; "
                 "Get-Partition -ErrorAction SilentlyContinue | ForEach-Object { "
                 "  $p = $_; "
                 "  $v = Get-Volume -Partition $p -ErrorAction SilentlyContinue; "
                 "  $vp = if ($v) { $v.Path } else { '' }; "
                 "  [PSCustomObject]@{Disk=$p.DiskNumber;Part=$p.PartitionNumber;SizeGB=[math]::Round($p.Size/1GB,1);Type=$p.Type;GptType=$p.GptType;DriveLetter=$p.DriveLetter;VolumePath=$vp} "
                 "} | Format-Table -AutoSize"],
                text=True, encoding="utf-8", errors="ignore", timeout=60)
            print(out)
            print("  💡 Windows 下 EFI 分区 GptType 为 c12a7328-f81f-11d2-ba4b-00a0c93ec93b")
            print("  💡 使用 'mountvol <盘符> <VolumePath>' 挂载, 例如 mountvol Z: \"\\\\?\\Volume{GUID}\\\"")
    except FileNotFoundError:
        print("  ❌ 未找到磁盘管理工具")
    except subprocess.TimeoutExpired:
        print("  ❌ 扫描超时（已等待 60 秒）。Windows 首次启动 PowerShell 较慢，可稍后重试。")
    except Exception as e:
        print(f"  ❌ {e}")

def _cli_mount_efi(device=None, mount_point=None):
    import subprocess
    plat = sys.platform
    if not device:
        print("  ❌ 请用 --device 指定 EFI 分区设备路径")
        print("  💡 使用 'cli list-disks' 查看可用磁盘")
        return
    try:
        if plat == "darwin":
            subprocess.check_call(["diskutil", "mount", device], timeout=15)
            mp = subprocess.check_output(["diskutil", "info", "-plist", device], text=True, timeout=15)
            mp_data = plistlib.loads(mp.encode())
            mount_point = mp_data.get("MountPoint", "/Volumes/EFI")
            print(f"  ✅ 已挂载 {device} → {mount_point}")
        elif plat.startswith("linux"):
            if not mount_point:
                mount_point = "/mnt/efi"
            Path(mount_point).mkdir(parents=True, exist_ok=True)
            subprocess.check_call(["sudo", "mount", device, mount_point], timeout=15)
            print(f"  ✅ 已挂载 {device} → {mount_point}")
        elif plat == "win32":
            if not mount_point:
                mount_point = "Z:"
            print(f"  💡 Windows 下请使用 mountvol 命令:")
            print(f"     mountvol {mount_point} \\\\?\\Volume{{GUID}}\\")
            print(f"  ⚠️  Windows 挂载 EFI 分区需要管理员权限和卷 GUID")
        else:
            print(f"  ❌ 不支持的平台: {plat}")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ 挂载失败 (exit {e.returncode})")
    except Exception as e:
        print(f"  ❌ {e}")

def _cli_unmount_efi(mount_point=None):
    import subprocess
    plat = sys.platform
    if not mount_point:
        if plat == "darwin":
            mount_point = "/Volumes/EFI"
        else:
            mount_point = "/mnt/efi"
    try:
        if plat == "darwin":
            subprocess.check_call(["diskutil", "unmount", mount_point], timeout=15)
            print(f"  ✅ 已卸载 {mount_point}")
        elif plat.startswith("linux"):
            subprocess.check_call(["sudo", "umount", mount_point], timeout=15)
            print(f"  ✅ 已卸载 {mount_point}")
        elif plat == "win32":
            subprocess.check_call(["mountvol", mount_point, "/d"], timeout=15)
            print(f"  ✅ 已卸载 {mount_point}")
        else:
            print(f"  ❌ 不支持的平台: {plat}")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ 卸载失败 (exit {e.returncode})")
    except Exception as e:
        print(f"  ❌ {e}")

def _cli_parse_args(rest):
    """解析命令参数：支持 --key value、--key=value 和位置参数。"""
    opts = {}
    positional = []
    i = 0
    while i < len(rest):
        if rest[i].startswith("--"):
            key = rest[i][2:]
            if "=" in key:
                k, v = key.split("=", 1)
                opts[k] = v
                i += 1
            elif i + 1 < len(rest) and not rest[i + 1].startswith("--"):
                opts[key] = rest[i + 1]
                i += 2
            else:
                opts[key] = True
                i += 1
        else:
            positional.append(rest[i])
            i += 1
    return opts, positional


def _cli_dispatch(args):
    """解析并分发一条命令，返回 'exit'/'web'/None。"""
    if not args:
        return None
    cmd = args[0]
    rest = args[1:]
    cmd = _CLI_ALIASES.get(cmd, cmd)
    opts, positional = _cli_parse_args(rest)

    if cmd == "list-platforms":
        _cli_list_platforms()
    elif cmd == "apply-platform":
        _cli_apply_platform(opts.get("platform", ""), opts.get("config"))
    elif cmd == "health-check":
        _cli_health_check()
    elif cmd == "sanitize":
        _cli_sanitize(opts.get("config"), opts.get("output"))
    elif cmd == "list-kexts":
        _cli_list_kexts()
    elif cmd == "check-updates":
        _cli_check_updates()
    elif cmd == "list-disks":
        _cli_list_disks()
    elif cmd == "mount-efi":
        _cli_mount_efi(opts.get("device"), opts.get("mount-point"))
    elif cmd == "unmount-efi":
        _cli_unmount_efi(opts.get("mount-point"))
    elif cmd == "status":
        _cli_status()
    elif cmd == "version":
        print(f"  {_CLI_VERSION}")
        print(f"  Python {sys.version.split()[0]}  |  平台: {sys.platform}")
        print(f"  工作目录: {BASE_DIR}")
    elif cmd == "clear":
        os.system("cls" if sys.platform == "win32" else "clear")
    elif cmd == "help":
        _cli_help(positional[0] if positional else None)
    elif cmd == "exit":
        return "exit"
    elif cmd == "web":
        return "web"
    else:
        print(f"  ❌ 未知命令: {cmd}")
        print(f"  输入 'help' 查看可用命令")
    return None


def _cli_repl():
    """交互式终端主循环。返回 True 表示切换到 Web 模式。"""
    _cli_banner()

    while True:
        try:
            proj = BASE_DIR.name
            if len(proj) > 20:
                proj = proj[:17] + "..."
            line = input(f"hec({proj}) > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  👋 再见！")
            break

        if not line:
            continue

        # Shell 转义：!command
        if line.startswith("!"):
            shell_cmd = line[1:].strip()
            if shell_cmd:
                os.system(shell_cmd)
            continue

        # 用 shlex 解析（支持引号）
        try:
            args = shlex.split(line, comments=True)
        except ValueError as e:
            print(f"  ❌ 解析错误: {e}")
            continue

        result = _cli_dispatch(args)
        if result == "exit":
            print("  👋 再见！")
            break
        elif result == "web":
            print("  🌐 启动 Web 服务器...")
            return True

    return False


def cli_main(args):
    """CLI 交互式终端入口。
    无参数 → 进入交互式终端；有参数 → 单次执行命令。
    返回 True 表示用户请求切换到 Web 模式。
    """
    # 加载设置
    cfg = _load_settings_file()
    _apply_settings(cfg)
    if cfg.get("download_path"):
        dl = Path(cfg["download_path"]).resolve()
        if dl.exists() and dl.is_dir():
            global BASE_DIR, KEXT_DIR, EFI_DIR, ACPI_DIR, TOOLS_DIR, MACOS_DIR, OC_DIR, LOG_FILE
            BASE_DIR  = dl
            KEXT_DIR  = BASE_DIR / "Kexts"
            EFI_DIR   = BASE_DIR / "EFI"
            ACPI_DIR  = BASE_DIR / "ACPI"
            TOOLS_DIR = BASE_DIR / "Tools"
            MACOS_DIR = BASE_DIR / "macOS"
            OC_DIR    = BASE_DIR / "OpenCore"
            LOG_FILE  = BASE_DIR / "efi_tool.log"
            _init_dirs()

    # 有参数 → 单次执行（向后兼容）
    if args:
        result = _cli_dispatch(args)
        return result == "web"

    # 无参数 → 交互式终端
    return _cli_repl()

def main():
    global _gh_proxy_prefix

    # ── CLI 交互式终端检测 ──
    if len(sys.argv) >= 2 and sys.argv[1] == "cli":
        if cli_main(sys.argv[2:]):
            pass  # 用户输入了 web，继续启动 Web 服务器
        else:
            return

    # ── 解析命令行参数 ──
    DEFAULT_PORT = 8888
    user_port = DEFAULT_PORT
    no_browser = False
    run_settings_tui = False

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--port", "-p") and i + 1 < len(args):
            try:
                user_port = int(args[i + 1])
                if not (1 <= user_port <= 65535):
                    print(f"  ⚠️  端口超出范围 (1-65535)，使用默认 {DEFAULT_PORT}")
                    user_port = DEFAULT_PORT
            except ValueError:
                print(f"  ⚠️  无效端口 '{args[i + 1]}'，使用默认 {DEFAULT_PORT}")
                user_port = DEFAULT_PORT
            i += 2
        elif a in ("--no-browser", "-n"):
            no_browser = True
            i += 1
        elif a in ("--settings", "--tui", "-s"):
            run_settings_tui = True
            i += 1
        elif a in ("--help", "-h"):
            print("Hackintosh EFI Configurator v1.0")
            print()
            print("用法: python hackintosh_efi_configurator.py [选项]")
            print()
            print("选项:")
            print("  -p, --port <N>       指定端口号 (默认 8888，被占用则自动递增)")
            print("  -n, --no-browser     不自动打开浏览器")
            print("  -s, --settings       打开 TUI 设置面板")
            print("  cli                   进入交互式终端（输入命令直接操作，无需 python 前缀）")
            print("  cli <子命令>          单次执行命令（如 cli list-platforms, cli health-check）")
            print("  -h, --help           显示帮助信息")
            return
        else:
            i += 1

    # ── TUI 设置模式 ──
    if run_settings_tui:
        from tui_settings import run_tui
        new_settings = run_tui()
        if new_settings:
            _apply_settings(new_settings)
        print("提示: 重新启动服务器以应用设置")
        print(f"      python hackintosh_efi_configurator.py")
        return

    # ── 加载设置文件 ──
    cfg = _load_settings_file()
    # 命令行参数优先级高于设置文件
    if user_port == DEFAULT_PORT:
        user_port = cfg.get("port", DEFAULT_PORT)
    if not no_browser:
        no_browser = not cfg.get("auto_browser", True)
    _apply_settings(cfg)

    if cfg.get("download_path"):
        dl = Path(cfg["download_path"]).resolve()
        if dl.exists() and dl.is_dir():
            global BASE_DIR, KEXT_DIR, EFI_DIR, ACPI_DIR, TOOLS_DIR, MACOS_DIR, OC_DIR, LOG_FILE
            BASE_DIR  = dl
            KEXT_DIR  = BASE_DIR / "Kexts"
            EFI_DIR   = BASE_DIR / "EFI"
            ACPI_DIR  = BASE_DIR / "ACPI"
            TOOLS_DIR = BASE_DIR / "Tools"
            MACOS_DIR = BASE_DIR / "macOS"
            OC_DIR    = BASE_DIR / "OpenCore"
            LOG_FILE  = BASE_DIR / "efi_tool.log"
            _init_dirs()

    # ── 寻找可用端口 ──
    PORT = _find_free_port(user_port)
    if PORT == -1:
        print(f"  ❌  端口 {user_port}~{user_port + 19} 全部被占用，请用 --port 指定其他端口")
        sys.exit(1)

    if PORT != user_port:
        print(f"  ⚠️  端口 {user_port} 被占用，自动切换到 {PORT}")

    # ── 启动服务器 ──
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), EFIHandler)
    url = f"http://localhost:{PORT}"
    print("=" * 60)
    print("     Hackintosh EFI Configurator  v2.0")
    print("=" * 60)
    print(f"  本地访问:  {url}")
    print(f"  工作目录:  {BASE_DIR}")
    print(f"  GitHub 加速: {_gh_proxy_prefix or '直连'}")
    print("  ⚠️  仅本机可访问（已绑定 127.0.0.1）")
    print("-" * 60)
    print("  按 Ctrl+C 停止服务器")
    print("=" * 60)
    log(f"服务器已启动 {url}")

    if not no_browser:
        threading.Timer(0.5, _open_browser, args=[url]).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
        server.shutdown()

if __name__ == "__main__":
    main()
