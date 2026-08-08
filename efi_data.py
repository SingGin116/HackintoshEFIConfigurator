#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
efi_data.py — Hackintosh EFI Configurator 数据模块
包含: ACPI目录、OC Drivers/Tools清单、平台向导、SMBIOS列表
"""

# ─────────────────────────────────────────────
#  ACPI / SSDT 预编译目录
# ─────────────────────────────────────────────
_SSDT_BASE = "https://raw.githubusercontent.com/dortania/Getting-Started-With-ACPI/master/extra-files/compiled"

ACPI_CATALOG = {
    "SSDT-PLUG": {
        "desc": "CPU 电源管理（Intel Haswell+，几乎必装）",
        "platforms": ["desktop_intel", "laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-PLUG-DRTNIA.aml",
        "filename": "SSDT-PLUG-DRTNIA.aml",
        "comment": "CPU power management plugin"
    },
    "SSDT-EC": {
        "desc": "嵌入式控制器 + USB 电源（台式机）",
        "platforms": ["desktop_intel", "desktop_amd"],
        "url": f"{_SSDT_BASE}/SSDT-EC-USBX-DESKTOP.aml",
        "filename": "SSDT-EC-USBX-DESKTOP.aml",
        "comment": "EC and USBX for desktops"
    },
    "SSDT-EC-LAPTOP": {
        "desc": "嵌入式控制器 + USB 电源（笔记本）",
        "platforms": ["laptop_intel", "laptop_amd"],
        "url": f"{_SSDT_BASE}/SSDT-EC-USBX-LAPTOP.aml",
        "filename": "SSDT-EC-USBX-LAPTOP.aml",
        "comment": "EC and USBX for laptops"
    },
    "SSDT-AWAC": {
        "desc": "系统时钟修复（Intel 300/400/500 系列必装）",
        "platforms": ["desktop_intel", "laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-AWAC.aml",
        "filename": "SSDT-AWAC.aml",
        "comment": "System clock fix for 300+ series"
    },
    "SSDT-PMC": {
        "desc": "Intel 300 系列 NVRAM 修复",
        "platforms": ["desktop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-PMC.aml",
        "filename": "SSDT-PMC.aml",
        "comment": "300 series NVRAM fix"
    },
    "SSDT-RHUB": {
        "desc": "USB Hub 复位（Intel 500 系列 Z590 等）",
        "platforms": ["desktop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-RHUB.aml",
        "filename": "SSDT-RHUB.aml",
        "comment": "USB hub reset for 500 series"
    },
    "SSDT-SBUS-MCHC": {
        "desc": "SMBus 和 MCHC 修复",
        "platforms": ["desktop_intel", "laptop_intel"],
        "source": "opencore_release",
        "oc_path": "Docs/AcpiSamples/Binaries/SSDT-SBUS-MCHC.aml",
        "filename": "SSDT-SBUS-MCHC.aml",
        "comment": "SMBus and MCHC fix"
    },
    "SSDT-HPET": {
        "desc": "IRQ 冲突修复（Sandy/Ivy Bridge 必装）",
        "platforms": ["desktop_intel", "laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-HPET.aml",
        "filename": "SSDT-HPET.aml",
        "comment": "IRQ conflict fix",
        "available": False,
        "unavailable_reason": "dortania 已移除预编译版；HPET 补丁需按主板 IRQ 定制，请用 SSDTTime 自行生成",
    },
    "SSDT-IMEI": {
        "desc": "Intel ME 接口（Sandy/Ivy Bridge）",
        "platforms": ["desktop_intel", "laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-IMEI.aml",
        "filename": "SSDT-IMEI.aml",
        "comment": "Intel ME fix for Sandy/Ivy Bridge"
    },
    "SSDT-PNLF": {
        "desc": "背光控制（笔记本必装）",
        "platforms": ["laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-PNLF.aml",
        "filename": "SSDT-PNLF.aml",
        "comment": "Backlight control for laptops"
    },
    "SSDT-GPI0": {
        "desc": "GPIO 控制器（I2C 触控板笔记本）",
        "platforms": ["laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-GPI0.aml",
        "filename": "SSDT-GPI0.aml",
        "comment": "GPIO pin for I2C touchpad",
        "available": False,
        "unavailable_reason": "dortania 已移除预编译版；GPIO 地址因机型而异，请用 SSDTTime/GPIO 教程自行生成",
    },
    "SSDT-XOSI": {
        "desc": "ACPI OS 兼容性补丁（I2C 触控板必装）",
        "platforms": ["laptop_intel"],
        "url": f"{_SSDT_BASE}/SSDT-XOSI.aml",
        "filename": "SSDT-XOSI.aml",
        "comment": "ACPI OS check"
    },
    "SSDT-CPUR": {
        "desc": "CPU 定义补丁（AMD 平台）",
        "platforms": ["desktop_amd", "laptop_amd"],
        "url": f"{_SSDT_BASE}/SSDT-CPUR.aml",
        "filename": "SSDT-CPUR.aml",
        "comment": "CPU definition for AMD"
    },
}

# ─────────────────────────────────────────────
#  OpenCore Drivers & Tools 清单
# ─────────────────────────────────────────────
OC_DRIVERS = {
    "OpenRuntime.efi":     {"desc": "运行时 NVRAM/内存补丁（必装）",                      "required": True},
    "OpenHfsPlus.efi":     {"desc": "HFS+ 文件系统驱动（读取 macOS 分区，必装）",         "required": True},
    "OpenCanopy.efi":      {"desc": "图形化引导菜单（可选，需配合 Resources）",            "required": False},
    "ResetNvramEntry.efi": {"desc": "在引导菜单中添加 NVRAM 重置项",                      "required": False},
    "ToggleSipEntry.efi":  {"desc": "在引导菜单中添加 SIP 开关项",                        "required": False},
    "OpenLinuxBoot.efi":   {"desc": "Linux 自动检测/引导支持",                            "required": False},
    "OpenNtfsDxe.efi":     {"desc": "NTFS 文件系统只读驱动",                              "required": False},
    "AudioDxe.efi":        {"desc": "UEFI 音频驱动（开机音效）",                          "required": False},
    "XhciDxe.efi":         {"desc": "USB 3.0 主控驱动（部分老固件需要）",                 "required": False},
    "NvmExpressDxe.efi":   {"desc": "NVMe 驱动（部分老固件需要）",                        "required": False},
    "Ps2KeyboardDxe.efi":  {"desc": "PS/2 键盘驱动",                                      "required": False},
    "Ps2MouseDxe.efi":     {"desc": "PS/2 鼠标驱动",                                      "required": False},
}

OC_TOOLS = {
    "OpenShell.efi":    {"desc": "UEFI Shell，排错必备"},
    "CleanNvram.efi":   {"desc": "清除 NVRAM（配合 Tools 列表使用）"},
    "ControlMsrE2.efi": {"desc": "MSR 0xE2 解锁/锁定工具"},
    "VerifyMsrE2.efi":  {"desc": "检查 CFG Lock (MSR 0xE2) 状态"},
    "ResetSystem.efi":  {"desc": "强制重启/关机工具"},
}

# ─────────────────────────────────────────────
#  平台向导推荐配置
# ─────────────────────────────────────────────
PLATFORM_GUIDE = {
    # ════════════════════════════════════════════
    #  台式机
    # ════════════════════════════════════════════
    "desktop_intel_4_5": {
        "name": "台式机 Intel 4/5代 (Haswell/Broadwell)",
        "smbios": "iMac15,1", "min_macos": "10.10",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-SBUS-MCHC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "desktop_intel_6_7": {
        "name": "台式机 Intel 6/7代 (Skylake/Kaby Lake)",
        "smbios": "iMac18,3", "min_macos": "10.12",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-SBUS-MCHC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "desktop_intel_8_9": {
        "name": "台式机 Intel 8/9代 (Coffee Lake/Comet Lake)",
        "smbios": "iMac19,1", "min_macos": "10.14",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-AWAC", "SSDT-PMC", "SSDT-SBUS-MCHC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "desktop_intel_10": {
        "name": "台式机 Intel 10/11代 (Comet/Rocket Lake)",
        "smbios": "iMac20,1", "min_macos": "10.15",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-AWAC", "SSDT-RHUB", "SSDT-SBUS-MCHC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "desktop_intel_12_13": {
        "name": "台式机 Intel 12/13/14代 (Alder/Raptor Lake)",
        "smbios": "iMacPro1,1", "min_macos": "12.0",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi", "RestrictEvents"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-AWAC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
            "ProvideCurrentCpuInfo": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
            "DevirtualiseMmio": True,
        },
        "boot_args": "-v keepsyms=1 revpatch=sbvmm,cpuname",
    },
    "desktop_intel_hedt": {
        "name": "台式机 Intel HEDT (X79/X99/X299)",
        "smbios": "iMacPro1,1", "min_macos": "10.13",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi", "RestrictEvents"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC", "SSDT-UNC", "SSDT-SBUS-MCHC"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1 revpatch=sbvmm,cpuname",
    },
    "desktop_amd_ryzen": {
        "name": "台式机 AMD Ryzen (Zen/Zen2/Zen3/Zen4)",
        "smbios": "MacPro7,1", "min_macos": "10.15",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "RestrictEvents"],
        "ssdts":  ["SSDT-EC", "SSDT-CPUR"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
            "ProvideCurrentCpuInfo": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    # ════════════════════════════════════════════
    #  笔记本
    # ════════════════════════════════════════════
    "laptop_intel_4_5": {
        "name": "笔记本 Intel 4/5代 (Haswell/Broadwell)",
        "smbios": "MacBookPro12,1", "min_macos": "10.10",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "ECEnabler", "BrightnessKeys"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC-LAPTOP", "SSDT-PNLF",
                   "SSDT-SBUS-MCHC", "SSDT-XOSI"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "laptop_intel_6_7": {
        "name": "笔记本 Intel 6/7代 (Skylake/Kaby Lake)",
        "smbios": "MacBookPro14,1", "min_macos": "10.12",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "VoodooI2C", "ECEnabler", "BrightnessKeys"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC-LAPTOP", "SSDT-PNLF",
                   "SSDT-SBUS-MCHC", "SSDT-XOSI", "SSDT-GPI0"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "laptop_intel_8_9": {
        "name": "笔记本 Intel 8/9代 (Coffee Lake/Whiskey Lake)",
        "smbios": "MacBookPro15,2", "min_macos": "10.13",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "VoodooI2C", "ECEnabler", "BrightnessKeys", "NVMeFix"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC-LAPTOP", "SSDT-AWAC", "SSDT-PNLF",
                   "SSDT-SBUS-MCHC", "SSDT-XOSI", "SSDT-GPI0"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "laptop_intel_10_11": {
        "name": "笔记本 Intel 10/11代 (Ice/Tiger Lake)",
        "smbios": "MacBookPro16,2", "min_macos": "10.15",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "VoodooI2C", "ECEnabler", "BrightnessKeys", "NVMeFix"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC-LAPTOP", "SSDT-AWAC", "SSDT-PNLF",
                   "SSDT-SBUS-MCHC", "SSDT-XOSI", "SSDT-GPI0"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1",
    },
    "laptop_intel_12_13": {
        "name": "笔记本 Intel 12/13/14代 (Alder/Raptor Lake)",
        "smbios": "MacBookPro18,3", "min_macos": "12.0",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "VoodooI2C", "ECEnabler", "BrightnessKeys",
                   "NVMeFix", "RestrictEvents"],
        "ssdts":  ["SSDT-PLUG", "SSDT-EC-LAPTOP", "SSDT-AWAC", "SSDT-PNLF",
                   "SSDT-SBUS-MCHC", "SSDT-XOSI", "SSDT-GPI0"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
            "ProvideCurrentCpuInfo": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
            "DevirtualiseMmio": True,
        },
        "boot_args": "-v keepsyms=1 revpatch=sbvmm,cpuname",
    },
    "laptop_amd_ryzen": {
        "name": "笔记本 AMD Ryzen (Zen/Zen2/Zen3/Zen4)",
        "smbios": "MacPro7,1", "min_macos": "10.15",
        "kexts":  ["Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2", "VoodooI2C", "ECEnabler", "BrightnessKeys",
                   "NVMeFix", "RestrictEvents"],
        "ssdts":  ["SSDT-EC-LAPTOP", "SSDT-CPUR", "SSDT-PNLF", "SSDT-XOSI", "SSDT-GPI0"],
        "drivers": ["OpenRuntime.efi", "OpenHfsPlus.efi"],
        "kernel_quirks": {
            "DisableIoMapper": True, "DisableLinkeditJettison": True,
            "PanicNoKextDump": True, "PowerTimeoutKernelPanic": True,
            "ProvideCurrentCpuInfo": True,
        },
        "booter_quirks": {
            "AvoidRuntimeDefrag": True, "EnableSafeModeSlide": True,
            "ProvideCustomSlide": True, "RebuildAppleMemoryMap": True,
            "SetupVirtualMap": True, "SyncRuntimePermissions": True,
        },
        "boot_args": "-v keepsyms=1 revpatch=sbvmm,asset,cpuname",
    },
}

# ─────────────────────────────────────────────
#  SMBIOS 型号列表
# ─────────────────────────────────────────────
SMBIOS_MODELS = [
    "MacPro7,1", "MacPro6,1", "iMacPro1,1",
    "iMac21,2", "iMac21,1", "iMac20,2", "iMac20,1",
    "iMac19,1", "iMac18,3", "iMac18,2", "iMac18,1",
    "MacBookPro18,4", "MacBookPro18,3", "MacBookPro18,2", "MacBookPro18,1",
    "MacBookPro17,1", "MacBookPro16,4", "MacBookPro16,3",
    "MacBookPro16,2", "MacBookPro16,1",
    "MacBookPro15,4", "MacBookPro15,3", "MacBookPro15,2", "MacBookPro15,1",
    "MacBookPro14,3", "MacBookPro14,2", "MacBookPro14,1",
    "MacBookAir10,1", "MacBookAir9,1", "MacBookAir8,2", "MacBookAir8,1",
    "Macmini9,1", "Macmini8,1",
]

MACOS_VERSIONS = {
    "macOS Tahoe (26)":       {"version": "26",    "build": "25A"},
    "macOS Sequoia (15)":     {"version": "15",    "build": "24A335"},
    "macOS Sonoma (14)":      {"version": "14",    "build": "23A344"},
    "macOS Ventura (13)":     {"version": "13",    "build": "22A380"},
    "macOS Monterey (12)":    {"version": "12",    "build": "21A559"},
    "macOS Big Sur (11)":     {"version": "11",    "build": "20G1120"},
    "macOS Catalina (10.15)": {"version": "10.15", "build": "19H2026"},
}
