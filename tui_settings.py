#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hackintosh EFI Configurator - TUI 设置面板

用法:
    python hackintosh_efi_configurator.py --settings
    python hackintosh_efi_configurator.py --tui
"""

import sys
import os
import json
from pathlib import Path

# ── 判断操作系统 ──
IS_WIN = sys.platform == "win32"

# ── 按键读取 ──
if IS_WIN:
    import msvcrt

    def _getch():
        return msvcrt.getch()

    def _kbhit():
        return msvcrt.kbhit()
else:
    import tty
    import termios
    import select

    def _getch():
        # 全局 raw 模式下直接读取，不再在每次按键时设置/恢复终端
        # 避免 _getch() 的 finally 恢复 cooked 模式期间，后续按键被终端回显为乱码
        fd = sys.stdin.fileno()
        ch = os.read(fd, 1)
        if ch == b"\x1b":
            # 给 WSL 终端少量时间响应后续字节
            r, _, _ = select.select([sys.stdin], [], [], 0.2)
            if r:
                # 读取最多 5 字节，兼容标准方向键及带修饰键的序列
                ch += os.read(fd, 5)
        return ch

    def _kbhit():
        r, _, _ = select.select([sys.stdin], [], [], 0)
        return bool(r)


# ── ANSI 转义码 ──
CURSOR_HOME = "\033[H"
CLEAR_SCREEN = "\033[2J"
CLEAR_LINE = "\033[2K"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
REVERSE = "\033[7m"

# 前景色
FG_BLACK = "\033[30m"; FG_RED = "\033[31m"; FG_GREEN = "\033[32m"
FG_YELLOW = "\033[33m"; FG_BLUE = "\033[34m"; FG_MAGENTA = "\033[35m"
FG_CYAN = "\033[36m"; FG_WHITE = "\033[37m"
FG_BRIGHT_BLACK = "\033[90m"; FG_BRIGHT_RED = "\033[91m"
FG_BRIGHT_GREEN = "\033[92m"; FG_BRIGHT_YELLOW = "\033[93m"
FG_BRIGHT_BLUE = "\033[94m"; FG_BRIGHT_CYAN = "\033[96m"

# 背景色
BG_BLUE = "\033[44m"; BG_MAGENTA = "\033[45m"

# ── 默认设置 ──
DEFAULT_SETTINGS = {
    "gh_proxy_node": "gh.llkk.cc（推荐/Cloudflare）",
    "download_path": "",
    "port": 8888,
    "auto_browser": True,
}

# 代理节点列表（与主程序同步）
GH_PROXY_NODES = {
    "gh.llkk.cc（推荐/Cloudflare）": "https://gh.llkk.cc/",
    "gh-proxy.com（备用）":           "https://gh-proxy.com/",
    "ghproxy.net（备用）":           "https://ghproxy.net/",
    "关闭（直连 GitHub）":            "",
}

# ── 字段类型 ──
TYPE_SELECT = "select"   # 从预定义列表选择
TYPE_TEXT   = "text"     # 自由文本输入
TYPE_NUMBER = "number"   # 数字输入
TYPE_BOOL   = "bool"     # 布尔切换
TYPE_INFO   = "info"     # 纯信息显示（不参与设置）

# ── 设置文件路径 ──
def _settings_file() -> Path:
    return Path(__file__).parent / "HackintoshEFI" / "settings.json"


def load_settings() -> dict:
    """加载设置文件，合并默认值。"""
    sf = _settings_file()
    if sf.exists():
        try:
            with open(sf, "r", encoding="utf-8") as f:
                user = json.load(f)
            merged = dict(DEFAULT_SETTINGS)
            merged.update(user)
            # 向后兼容：旧版 no_browser(True=不打开) → auto_browser(True=打开)
            if "no_browser" in merged and "auto_browser" not in merged:
                merged["auto_browser"] = not merged.pop("no_browser")
            elif "no_browser" in merged:
                merged.pop("no_browser")
            return merged
        except Exception:
            pass
    return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict) -> bool:
    """保存设置到文件。"""
    sf = _settings_file()
    try:
        sf.parent.mkdir(parents=True, exist_ok=True)
        with open(sf, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


# ═══════════════════════════════════════════════════
#  TUI 渲染引擎
# ═══════════════════════════════════════════════════

class TUISettings:
    """全屏 TUI 设置面板"""

    def __init__(self, settings: dict):
        self.settings = dict(settings)
        self.running = True
        self.saved = False

        # ── 字段定义 ──
        self.fields = [
            {"key": "_header",  "label": "GitHub 加速",            "type": TYPE_INFO},
            {"key": "gh_proxy_node", "label": "  加速节点",         "type": TYPE_SELECT,
             "options": list(GH_PROXY_NODES.keys())},
            {"key": "_div1",    "label": "",                       "type": TYPE_INFO},
            {"key": "_header2", "label": "文件与路径",              "type": TYPE_INFO},
            {"key": "download_path", "label": "  下载保存路径",     "type": TYPE_TEXT,
             "hint": "留空 = 默认工作目录"},
            {"key": "_div2",    "label": "",                       "type": TYPE_INFO},
            {"key": "_header3", "label": "服务与端口",              "type": TYPE_INFO},
            {"key": "port",     "label": "  启动端口",             "type": TYPE_NUMBER,
             "min": 1024, "max": 65535},
            {"key": "auto_browser", "label": "  自动打开浏览器",      "type": TYPE_BOOL},
            {"key": "_div3",    "label": "",                       "type": TYPE_INFO},
            {"key": "_footer",  "label": "",                       "type": TYPE_INFO},
        ]

        self.cursor = 0  # 当前字段索引
        self._find_first_editable()
        self.edit_mode = False  # 文本编辑模式
        self.edit_buffer = ""
        self.edit_cursor_pos = 0
        self.message = ""  # 底部提示信息

    def _find_first_editable(self):
        """将光标移到第一个可编辑字段。"""
        for i, f in enumerate(self.fields):
            if f["type"] not in (TYPE_INFO,):
                self.cursor = i
                return

    def _field_value(self, field: dict):
        """获取字段当前值。"""
        key = field["key"]
        if key in self.settings:
            return self.settings[key]
        t = field["type"]
        if t == TYPE_BOOL:
            return False
        elif t == TYPE_NUMBER:
            return field.get("min", 0)
        elif t == TYPE_SELECT:
            opts = field.get("options", [])
            return opts[0] if opts else ""
        return ""

    def _set_field_value(self, field: dict, value):
        """设置字段值。"""
        key = field["key"]
        self.settings[key] = value

    def _render_field_value(self, field: dict) -> str:
        """渲染字段值用于显示。"""
        t = field["type"]
        val = self._field_value(field)
        if t == TYPE_SELECT:
            return f"{FG_BRIGHT_CYAN}[{val}]{RESET}"
        elif t == TYPE_TEXT:
            display = val if val else field.get("hint", "")
            if not val:
                display = f"{DIM}{display}{RESET}"
            else:
                display = f"{FG_BRIGHT_GREEN}{display}{RESET}"
            return display
        elif t == TYPE_NUMBER:
            return f"{FG_BRIGHT_YELLOW}[{val}]{RESET}"
        elif t == TYPE_BOOL:
            if val:
                return f"{FG_GREEN}● 启用{RESET}  {DIM}○ 禁用{RESET}"
            else:
                return f"{DIM}○ 启用{RESET}  {FG_RED}● 禁用{RESET}"
        return ""

    # ── 绘制 ──
    def _draw(self):
        """全屏重绘。"""
        w = 60
        lines = []

        # 顶栏
        lines.append(
            f"{BOLD}{BG_BLUE}{FG_WHITE}  Hackintosh EFI Configurator — 设置面板  "
            f"{' ' * (w - 45)}{RESET}"
        )
        lines.append(f"{FG_BRIGHT_BLACK}{'─' * w}{RESET}")

        # 字段
        for i, field in enumerate(self.fields):
            t = field["type"]
            label = field["label"]

            if t == TYPE_INFO:
                if field["key"].startswith("_div"):
                    lines.append(f"{FG_BRIGHT_BLACK}{'·' * w}{RESET}")
                elif field["key"].startswith("_header"):
                    lines.append(f"  {BOLD}{FG_BRIGHT_CYAN}{label}{RESET}")
                elif field["key"].startswith("_footer"):
                    lines.append(f"{FG_BRIGHT_BLACK}{'─' * w}{RESET}")
                    lines.append(f"  {DIM}提示信息{RESET}")
                continue

            is_selected = (i == self.cursor)
            prefix = f"{FG_GREEN}{BOLD}▸{RESET} " if is_selected else "  "
            value_str = self._render_field_value(field)

            if is_selected and self.edit_mode:
                # 编辑模式：显示输入缓冲区和光标
                buf = self.edit_buffer
                cp = self.edit_cursor_pos
                cursor_visual = f"{REVERSE} {RESET}" if cp >= len(buf) else f"{REVERSE}{buf[cp] if cp < len(buf) else ' '}{RESET}"
                left = buf[:cp]
                right = buf[cp + 1:] if cp < len(buf) else ""
                display = f"{FG_BRIGHT_YELLOW}{left}{cursor_visual}{right}{RESET} █"
            else:
                display = value_str

            lines.append(f"{prefix}{label}: {display}")

        # 底栏
        lines.append(f"{FG_BRIGHT_BLACK}{'─' * w}{RESET}")
        if self.message:
            lines.append(f"  {FG_BRIGHT_YELLOW}{self.message}{RESET}")
        else:
            lines.append(
                f"  {DIM}↑↓ 导航  ← → 修改  Enter 编辑  "
                f"Q/Esc 保存退出  R 恢复默认{RESET}"
            )

        # 渲染到终端
        sys.stdout.write(CURSOR_HOME)
        for line in lines:
            sys.stdout.write(CLEAR_LINE + line + "\r\n")
        # 补全空行
        for _ in range(max(0, 25 - len(lines))):
            sys.stdout.write(CLEAR_LINE + "\r\n")
        sys.stdout.flush()

    # ── 输入处理 ──
    def _handle_key(self, key: bytes):
        """处理按键。"""
        if not key:
            return

        field = self.fields[self.cursor]
        t = field["type"]

        # ── 编辑模式下 ──
        if self.edit_mode:
            if key == b"\r":  # Enter — 确认编辑
                self.edit_mode = False
                self._apply_edit(field)
                self.message = ""
            elif key == b"\x1b":  # Esc — 取消编辑
                self.edit_mode = False
                self.message = ""
            elif key == b"\x08" or key == b"\x7f":  # Backspace
                if self.edit_cursor_pos > 0:
                    self.edit_buffer = (
                        self.edit_buffer[: self.edit_cursor_pos - 1]
                        + self.edit_buffer[self.edit_cursor_pos :]
                    )
                    self.edit_cursor_pos -= 1
            elif key == b"\xe0":  # Windows 特殊键前缀
                ch2 = _getch()
                if ch2 == b"K":  # 左箭头
                    self.edit_cursor_pos = max(0, self.edit_cursor_pos - 1)
                elif ch2 == b"M":  # 右箭头
                    self.edit_cursor_pos = min(len(self.edit_buffer), self.edit_cursor_pos + 1)
                elif ch2 == b"S":  # Delete
                    if self.edit_cursor_pos < len(self.edit_buffer):
                        self.edit_buffer = (
                            self.edit_buffer[: self.edit_cursor_pos]
                            + self.edit_buffer[self.edit_cursor_pos + 1 :]
                        )
                elif ch2 == b"G":  # Home
                    self.edit_cursor_pos = 0
                elif ch2 == b"O":  # End
                    self.edit_cursor_pos = len(self.edit_buffer)
            elif key.startswith(b"\x1b["):  # Unix 转义序列
                seq = key[2:]
                if seq == b"D":  # 左
                    self.edit_cursor_pos = max(0, self.edit_cursor_pos - 1)
                elif seq == b"C":  # 右
                    self.edit_cursor_pos = min(len(self.edit_buffer), self.edit_cursor_pos + 1)
                elif seq == b"H":  # Home (部分终端)
                    self.edit_cursor_pos = 0
                elif seq == b"F":  # End (部分终端)
                    self.edit_cursor_pos = len(self.edit_buffer)
                elif seq == b"3~":  # Delete
                    if self.edit_cursor_pos < len(self.edit_buffer):
                        self.edit_buffer = (
                            self.edit_buffer[: self.edit_cursor_pos]
                            + self.edit_buffer[self.edit_cursor_pos + 1 :]
                        )
            elif len(key) == 1 and 32 <= key[0] <= 126:  # 可打印字符
                ch = key.decode("utf-8", errors="replace")
                self.edit_buffer = (
                    self.edit_buffer[: self.edit_cursor_pos]
                    + ch
                    + self.edit_buffer[self.edit_cursor_pos :]
                )
                self.edit_cursor_pos += 1
            return

        # ── 导航模式下 ──
        if key == b"\r":  # Enter
            if t == TYPE_TEXT:
                self._enter_edit(field)
            elif t == TYPE_NUMBER:
                self._enter_edit(field)
            elif t in (TYPE_SELECT, TYPE_BOOL):
                self._cycle_value(field, 1)
        elif key == b"\x1b":  # Esc
            if t == TYPE_TEXT and self.edit_mode:
                self.edit_mode = False
            else:
                self._quit()
        elif key.lower() == b"q":
            self._quit()
        elif key.lower() == b"r":
            self._reset_defaults()
        elif key == b"\xe0":  # Windows 方向键
            ch2 = _getch()
            if ch2 == b"H":  # 上
                self._move_cursor(-1)
            elif ch2 == b"P":  # 下
                self._move_cursor(1)
            elif ch2 == b"K":  # 左
                if t in (TYPE_SELECT, TYPE_BOOL):
                    self._cycle_value(field, -1)
                elif t == TYPE_NUMBER:
                    self._adjust_number(field, -1)
            elif ch2 == b"M":  # 右
                if t in (TYPE_SELECT, TYPE_BOOL):
                    self._cycle_value(field, 1)
                elif t == TYPE_NUMBER:
                    self._adjust_number(field, 1)
        elif key.startswith(b"\x1b["):  # Unix 方向键
            seq = key[2:]
            if seq == b"A":  # 上
                self._move_cursor(-1)
            elif seq == b"B":  # 下
                self._move_cursor(1)
            elif seq == b"D":  # 左
                if t in (TYPE_SELECT, TYPE_BOOL):
                    self._cycle_value(field, -1)
                elif t == TYPE_NUMBER:
                    self._adjust_number(field, -1)
            elif seq == b"C":  # 右
                if t in (TYPE_SELECT, TYPE_BOOL):
                    self._cycle_value(field, 1)
                elif t == TYPE_NUMBER:
                    self._adjust_number(field, 1)

    def _move_cursor(self, delta: int):
        """移动光标到上一个/下一个可编辑字段。"""
        idx = self.cursor
        for _ in range(len(self.fields)):
            idx = (idx + delta) % len(self.fields)
            if self.fields[idx]["type"] not in (TYPE_INFO,):
                self.cursor = idx
                return

    def _cycle_value(self, field: dict, direction: int):
        """在选项中循环切换。"""
        t = field["type"]
        if t == TYPE_SELECT:
            opts = field.get("options", [])
            cur = self._field_value(field)
            if cur in opts:
                idx = (opts.index(cur) + direction) % len(opts)
                self._set_field_value(field, opts[idx])
            elif opts:
                self._set_field_value(field, opts[0])
        elif t == TYPE_BOOL:
            self._set_field_value(field, not self._field_value(field))

    def _adjust_number(self, field: dict, delta: int):
        """调整数字值（步进 1）。"""
        val = self._field_value(field)
        lo = field.get("min", 1)
        hi = field.get("max", 65535)
        new_val = max(lo, min(hi, val + delta))
        self._set_field_value(field, new_val)

    def _enter_edit(self, field: dict):
        """进入文本编辑模式。"""
        self.edit_mode = True
        self.edit_buffer = str(self._field_value(field))
        self.edit_cursor_pos = len(self.edit_buffer)
        self.message = f"{FG_BRIGHT_CYAN}编辑中… Enter=确认  Esc=取消{RESET}"

    def _apply_edit(self, field: dict):
        """应用编辑缓冲区到字段。"""
        t = field["type"]
        raw = self.edit_buffer.strip()
        if t == TYPE_NUMBER:
            try:
                val = int(raw)
                lo = field.get("min", 1)
                hi = field.get("max", 65535)
                self._set_field_value(field, max(lo, min(hi, val)))
            except ValueError:
                self.message = f"{FG_RED}无效数字，请输入 {field.get('min', 1024)}-{field.get('max', 65535)}{RESET}"
                return
        elif t == TYPE_TEXT:
            self._set_field_value(field, raw)
        self.message = ""

    def _reset_defaults(self):
        """恢复默认设置。"""
        self.settings = dict(DEFAULT_SETTINGS)
        self.message = f"{FG_BRIGHT_GREEN}已恢复默认设置！{RESET}"

    def _quit(self):
        """保存并退出。"""
        if save_settings(self.settings):
            self.saved = True
            self.message = f"{FG_BRIGHT_GREEN}设置已保存 ✓{RESET}"
        else:
            self.message = f"{FG_RED}保存失败，请检查磁盘权限{RESET}"
        self.running = False

    # ── 主循环 ──
    def run(self):
        """运行 TUI 主循环。"""
        sys.stdout.write(HIDE_CURSOR)
        sys.stdout.write(CLEAR_SCREEN)
        # ── 全局终端 raw 模式（Unix）──
        # _getch() 不再每次设置/恢复终端，避免 cooked 模式的间隙回显方向键乱码。
        # 整个 TUI 生命周期内终端始终处于 raw 模式。
        _old_term = None
        if not IS_WIN:
            fd = sys.stdin.fileno()
            _old_term = termios.tcgetattr(fd)
            tty.setraw(fd)
        try:
            self._draw()
            while self.running:
                if _kbhit():
                    key = _getch()
                    self._handle_key(key)
                    self._draw()
                else:
                    # 短暂休眠降低 CPU 占用
                    import time
                    time.sleep(0.03)
        finally:
            if _old_term is not None:
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, _old_term)
            sys.stdout.write(SHOW_CURSOR)
            sys.stdout.write(CURSOR_HOME + CLEAR_SCREEN)
            sys.stdout.flush()

        return self.settings, self.saved


# ═══════════════════════════════════════════════════
#  入口函数（供主程序调用）
# ═══════════════════════════════════════════════════

def run_tui() -> dict:
    """启动 TUI 设置面板，返回用户保存的设置字典。"""
    settings = load_settings()
    tui = TUISettings(settings)
    new_settings, saved = tui.run()

    print()
    if saved:
        print(f"  {FG_BRIGHT_GREEN}✓ 设置已保存到: {_settings_file()}{RESET}")
    else:
        print(f"  {FG_BRIGHT_YELLOW}⚠ 设置未保存{RESET}")
    print()

    return new_settings
