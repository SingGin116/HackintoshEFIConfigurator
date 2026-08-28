/**
 * 黑苹果 EFI 工具集 — 命令定义与执行
 * 供外部 Agent（Claude Code / CodeX / 自定义 Agent）调用
 *
 * 所有工具定义兼容 OpenAI function calling 格式
 */

import fs from 'fs';
import path from 'path';
import { exec } from 'child_process';

// ─── 常量 ──────────────────────────────────────────────
const MAX_FILE_READ_BYTES = 256 * 1024;   // 256 KB
const MAX_SEARCH_RESULTS = 100;
const MAX_DIR_ENTRIES = 200;
const COMMAND_TIMEOUT_MS = 30_000;

// ─── 命令黑名单（安全保护）────────────────────────────
const BLACKLIST = [
  /\brm\s+-rf\b/i, /\brm\s+-r\b/i, /\brm\s+-f\b/i,
  /\brm\b/i, /\brmdir\b/i, /\bdel\s+\/[fsq]\b/i, /\berase\b/i,
  /\b_rd\s+\/s\b/i,
  /\bdel\b(?!\s*$)/i,
  /\bformat\b/i, /\bfdisk\b/i, /\bdiskpart\b/i, /\bmkfs\b/i,
  /\bdd\b/i, /\bshred\b/i,
  /\bshutdown\b/i, /\breboot\b/i, /\bhalt\b/i, /\bpoweroff\b/i,
  /\bchmod\s+777\b/i, /\btakeown\b/i, /\bicacls\b/i,
  /\breg\s+delete\b/i, /\bregedit\b/i,
  /\bdel\s+\S/i,
  /\b:\(\)\s*\{/i,
];

// ─── OpenAI-compatible 工具定义 ────────────────────────
export const TOOLS = [
  {
    type: 'function',
    function: {
      name: 'file_search',
      description: '在项目目录中按文件名通配符搜索文件。支持 * 和 ?，用于查找 kext、配置文件等。',
      parameters: {
        type: 'object',
        properties: {
          pattern: { type: 'string', description: '文件名通配符，如 "*.kext"、"config.*"、"*.plist"' },
        },
        required: ['pattern'],
      },
    },
  },
  {
    type: 'function',
    function: {
      name: 'file_read',
      description: '读取项目目录下指定文件内容（最大 256KB），用于查看 config.plist、README 等文件。',
      parameters: {
        type: 'object',
        properties: {
          path: { type: 'string', description: '相对于项目根目录的文件路径，如 "EFI/OC/config.plist"' },
        },
        required: ['path'],
      },
    },
  },
  {
    type: 'function',
    function: {
      name: 'list_dir',
      description: '列出项目目录下指定路径的文件和子目录，用于了解项目结构。',
      parameters: {
        type: 'object',
        properties: {
          path: { type: 'string', description: '相对于项目根目录的目录路径，留空列出根目录' },
        },
      },
    },
  },
  {
    type: 'function',
    function: {
      name: 'run_command',
      description: '在系统上执行命令（如 git status、systeminfo、python --version 等）。命令在项目目录下执行，需用户确认。',
      parameters: {
        type: 'object',
        properties: {
          command: { type: 'string', description: '要执行的完整命令，如 "git log --oneline -5"' },
        },
        required: ['command'],
      },
    },
  },
];

// ─── 工具元数据 ────────────────────────────────────────
export const TOOL_META = {
  file_search: { readOnly: true, requiresConfirmation: false },
  file_read: { readOnly: true, requiresConfirmation: false },
  list_dir: { readOnly: true, requiresConfirmation: false },
  run_command: { readOnly: false, requiresConfirmation: true },
};

// ─── 路径安全校验 ─────────────────────────────────────
export function safeResolve(projectRoot, relativePath) {
  if (!relativePath || typeof relativePath !== 'string') {
    return { ok: false, error: '路径不能为空' };
  }
  if (path.isAbsolute(relativePath)) {
    return { ok: false, error: '不允许使用绝对路径' };
  }
  if (relativePath.startsWith('~')) {
    return { ok: false, error: '不允许使用 ~ 路径' };
  }
  const root = path.resolve(projectRoot);
  const full = path.resolve(root, relativePath);
  const rel = path.relative(root, full);
  if (rel.startsWith('..') || path.isAbsolute(rel)) {
    return { ok: false, error: '路径越界（禁止 ../ 穿越）' };
  }
  return { ok: true, fullPath: full };
}

// ─── 命令安全检查 ─────────────────────────────────────
export function checkCommandSafety(cmd) {
  if (!cmd || typeof cmd !== 'string' || !cmd.trim()) {
    return { safe: false, reason: '命令不能为空' };
  }
  for (const p of BLACKLIST) {
    if (p.test(cmd)) {
      return { safe: false, reason: `黑名单拦截: ${p.source}` };
    }
  }
  // 检查管道/链式中的每段
  const parts = cmd.split(/[|;&]/).map((s) => s.trim()).filter(Boolean);
  for (const part of parts) {
    for (const p of BLACKLIST) {
      if (p.test(part)) {
        return { safe: false, reason: `命令链中包含黑名单命令: ${p.source}` };
      }
    }
  }
  return { safe: true };
}

// ─── 工具执行分发 ─────────────────────────────────────
export async function executeTool(call, projectRoot) {
  const { name, arguments: args } = call;
  const args_ = args || {};

  switch (name) {
    case 'file_search': return execFileSearch(args_.pattern, projectRoot);
    case 'file_read':   return execFileRead(args_.path, projectRoot);
    case 'list_dir':    return execListDir(args_.path || '.', projectRoot);
    case 'run_command': return execCommand(args_.command, projectRoot);
    default:
      return { success: false, result: `未知工具: ${name}` };
  }
}

// ─── file_search 实现 ────────────────────────────────
function execFileSearch(pattern, root) {
  if (!pattern) return { success: false, result: '需要 pattern 参数' };
  const results = [];
  // 转义正则特殊字符，然后替换通配符
  const regex = new RegExp(
    '^' +
    pattern.replace(/[.+^${}()|[\]\\]/g, '\\$&')
           .replace(/\*/g, '.*')
           .replace(/\?/g, '.') +
    '$',
    'i'
  );

  function walk(dir, depth) {
    if (depth > 5 || results.length >= MAX_SEARCH_RESULTS) return;
    let entries;
    try { entries = fs.readdirSync(dir, { withFileTypes: true }); } catch { return; }
    for (const entry of entries) {
      if (results.length >= MAX_SEARCH_RESULTS) break;
      if (entry.name === 'node_modules' || entry.name === '.git') continue;
      const fullPath = path.join(dir, entry.name);
      const relPath = path.relative(root, fullPath);
      if (regex.test(entry.name)) results.push(relPath);
      if (entry.isDirectory()) walk(fullPath, depth + 1);
    }
  }
  walk(path.resolve(root), 0);

  if (results.length === 0) {
    return { success: true, result: `未找到匹配 "${pattern}" 的文件` };
  }
  const truncated = results.length >= MAX_SEARCH_RESULTS
    ? `\n... (仅显示前 ${MAX_SEARCH_RESULTS} 个)` : '';
  return {
    success: true,
    result: `找到 ${results.length} 个:\n${results.join('\n')}${truncated}`,
  };
}

// ─── file_read 实现 ──────────────────────────────────
function execFileRead(relativePath, projectRoot) {
  const resolved = safeResolve(projectRoot, relativePath);
  if (!resolved.ok) return { success: false, result: resolved.error };
  try {
    const stat = fs.statSync(resolved.fullPath);
    if (!stat.isFile()) return { success: false, result: '路径指向的不是文件' };
    if (stat.size > MAX_FILE_READ_BYTES) {
      return { success: false, result: `文件过大 (${(stat.size / 1024).toFixed(1)} KB)` };
    }
    const content = fs.readFileSync(resolved.fullPath, 'utf-8');
    return {
      success: true,
      result: `${relativePath} (${(stat.size / 1024).toFixed(1)} KB)\n\n${content}`,
    };
  } catch (e) {
    return { success: false, result: `读取失败: ${e.message}` };
  }
}

// ─── list_dir 实现 ───────────────────────────────────
function execListDir(relativePath, projectRoot) {
  const resolved = safeResolve(projectRoot, relativePath);
  if (!resolved.ok) return { success: false, result: resolved.error };
  try {
    const stat = fs.statSync(resolved.fullPath);
    if (!stat.isDirectory()) return { success: false, result: '路径指向的不是目录' };
    const entries = fs.readdirSync(resolved.fullPath, { withFileTypes: true })
                      .slice(0, MAX_DIR_ENTRIES);
    const lines = entries.map((e) =>
      `${e.isDirectory() ? '[DIR]' : '     '} ${e.name}`
    );
    const truncated = entries.length >= MAX_DIR_ENTRIES
      ? `\n... (仅显示前 ${MAX_DIR_ENTRIES} 项)` : '';
    return {
      success: true,
      result: `${relativePath}\n\n${lines.join('\n')}${truncated}`,
    };
  } catch (e) {
    return { success: false, result: `列目录失败: ${e.message}` };
  }
}

// ─── run_command 实现 ────────────────────────────────
function execCommand(command, projectRoot) {
  return new Promise((resolve) => {
    const safety = checkCommandSafety(command);
    if (!safety.safe) {
      return resolve({ success: false, result: `命令被拒绝: ${safety.reason}` });
    }
    exec(command, {
      cwd: path.resolve(projectRoot || process.cwd()),
      timeout: COMMAND_TIMEOUT_MS,
      maxBuffer: 256 * 1024,
      encoding: 'utf-8',
      windowsHide: true,
    }, (error, stdout, stderr) => {
      if (error) {
        const parts = [];
        if (stdout?.trim()) parts.push(`stdout: ${stdout.trim()}`);
        if (stderr?.trim()) parts.push(`stderr: ${stderr.trim()}`);
        if (error.killed) parts.push('超时终止');
        parts.push(`退出码: ${error.code ?? 'unknown'}`);
        resolve({ success: false, result: parts.join('\n') });
        return;
      }
      resolve({ success: true, result: (stdout || '').trim() || '(命令完成，无输出)' });
    });
  });
}

// ─── 工具调用格式化（供人类阅读）─────────────────────
export function formatToolCall(call) {
  const args = call.arguments || {};
  switch (call.name) {
    case 'file_search': return `搜索文件: ${args.pattern || ''}`;
    case 'file_read':   return `读取文件: ${args.path || ''}`;
    case 'list_dir':    return `列出目录: ${args.path || '.'}`;
    case 'run_command': return `执行命令: ${args.command || ''}`;
    default: return `工具调用: ${call.name}`;
  }
}

export function getNeedsConfirmation(call) {
  return TOOL_META[call.name]?.requiresConfirmation ?? false;
}

// ─── 上下文加载 ──────────────────────────────────────
const PROJECT_SNAPSHOT = '.workbuddy/project-snapshot.json';

export function loadContext(projectRoot) {
  try {
    const snapshotPath = path.join(projectRoot, PROJECT_SNAPSHOT);
    if (!fs.existsSync(snapshotPath)) return null;
    return JSON.parse(fs.readFileSync(snapshotPath, 'utf-8'));
  } catch {
    return null;
  }
}
