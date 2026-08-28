import { test } from 'node:test';
import assert from 'node:assert';
import fs from 'fs';
import path from 'path';
import os from 'os';
import {
  TOOLS,
  TOOL_META,
  safeResolve,
  checkCommandSafety,
  executeTool,
  formatToolCall,
  getNeedsConfirmation,
} from '../src/tools.js';

// ─── OpenAI 工具定义 ────────────────────────────────────

test('TOOLS has 4 function definitions', () => {
  assert.equal(TOOLS.length, 4);
  for (const tool of TOOLS) {
    assert.equal(tool.type, 'function');
    assert.ok(tool.function.name);
    assert.ok(tool.function.description);
    assert.ok(tool.function.parameters);
  }
});

test('TOOLS includes run_command with command parameter', () => {
  const cmd = TOOLS.find((t) => t.function.name === 'run_command');
  assert.ok(cmd);
  assert.ok(cmd.function.parameters.properties.command);
});

// ─── TOOL_META ──────────────────────────────────────────

test('TOOL_META has correct properties', () => {
  assert.equal(Object.keys(TOOL_META).length, 4);
  assert.ok(!TOOL_META.file_search.requiresConfirmation);
  assert.ok(!TOOL_META.run_command.requiresConfirmation === false);
  assert.ok(TOOL_META.run_command.requiresConfirmation);
});

test('getNeedsConfirmation returns correct values', () => {
  assert.equal(getNeedsConfirmation({ name: 'file_search' }), false);
  assert.equal(getNeedsConfirmation({ name: 'file_read' }), false);
  assert.equal(getNeedsConfirmation({ name: 'list_dir' }), false);
  assert.equal(getNeedsConfirmation({ name: 'run_command' }), true);
});

// ─── 路径安全 ───────────────────────────────────────────

test('safeResolve accepts valid relative paths', () => {
  const root = os.tmpdir();
  const result = safeResolve(root, 'EFI/OC/config.plist');
  assert.ok(result.ok);
  assert.ok(result.fullPath.includes('EFI'));
});

test('safeResolve rejects absolute paths', () => {
  const root = os.tmpdir();
  const result = safeResolve(root, '/etc/passwd');
  assert.ok(!result.ok);
});

test('safeResolve rejects path traversal', () => {
  const root = os.tmpdir();
  const result = safeResolve(root, '../../../etc/passwd');
  assert.ok(!result.ok);
});

test('safeResolve rejects empty paths', () => {
  const root = os.tmpdir();
  assert.ok(!safeResolve(root, '').ok);
  assert.ok(!safeResolve(root, null).ok);
});

// ─── 命令安全 ───────────────────────────────────────────

test('checkCommandSafety blocks rm commands', () => {
  assert.ok(!checkCommandSafety('rm -rf /').safe);
  assert.ok(!checkCommandSafety('rm file.txt').safe);
  assert.ok(!checkCommandSafety('rmdir directory').safe);
});

test('checkCommandSafety blocks format and diskpart', () => {
  assert.ok(!checkCommandSafety('format C:').safe);
  assert.ok(!checkCommandSafety('diskpart').safe);
});

test('checkCommandSafety blocks dd', () => {
  assert.ok(!checkCommandSafety('dd if=/dev/zero of=/dev/sda').safe);
});

test('checkCommandSafety blocks shutdown and reboot', () => {
  assert.ok(!checkCommandSafety('shutdown -h now').safe);
  assert.ok(!checkCommandSafety('reboot').safe);
});

test('checkCommandSafety allows safe commands', () => {
  assert.ok(checkCommandSafety('ls -la').safe);
  assert.ok(checkCommandSafety('cat config.plist').safe);
  assert.ok(checkCommandSafety('grep -r "Lilu" .').safe);
  assert.ok(checkCommandSafety('diskutil list').safe);
  assert.ok(checkCommandSafety('git status').safe);
  assert.ok(checkCommandSafety('systeminfo').safe);
  assert.ok(checkCommandSafety('ipconfig /all').safe);
  assert.ok(checkCommandSafety('python --version').safe);
});

test('checkCommandSafety blocks piped dangerous commands', () => {
  assert.ok(!checkCommandSafety('ls | rm -rf /').safe);
  assert.ok(!checkCommandSafety('echo test && del file.txt').safe);
});

test('checkCommandSafety rejects empty commands', () => {
  assert.ok(!checkCommandSafety('').safe);
  assert.ok(!checkCommandSafety('   ').safe);
});

// ─── 工具执行 ───────────────────────────────────────────

test('executeTool file_search finds files', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  fs.mkdirSync(path.join(temp, 'EFI', 'OC', 'Kexts'), { recursive: true });
  fs.writeFileSync(path.join(temp, 'EFI', 'OC', 'Kexts', 'Lilu.kext'), 'test');
  fs.writeFileSync(path.join(temp, 'EFI', 'OC', 'Kexts', 'WhateverGreen.kext'), 'test');
  fs.writeFileSync(path.join(temp, 'README.md'), 'test');

  const result = await executeTool({ name: 'file_search', arguments: { pattern: '*.kext' } }, temp);
  assert.ok(result.success);
  assert.ok(result.result.includes('Lilu.kext'));
  assert.ok(result.result.includes('WhateverGreen.kext'));

  const noResult = await executeTool({ name: 'file_search', arguments: { pattern: '*.xyz' } }, temp);
  assert.ok(noResult.success);
  assert.ok(noResult.result.includes('未找到'));

  fs.rmSync(temp, { recursive: true, force: true });
});

test('executeTool file_read reads files', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  fs.writeFileSync(path.join(temp, 'config.txt'), 'Hello World');

  const result = await executeTool({ name: 'file_read', arguments: { path: 'config.txt' } }, temp);
  assert.ok(result.success);
  assert.ok(result.result.includes('Hello World'));

  fs.rmSync(temp, { recursive: true, force: true });
});

test('executeTool file_read rejects path traversal', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  const result = await executeTool({ name: 'file_read', arguments: { path: '../../../etc/passwd' } }, temp);
  assert.ok(!result.success);
  assert.ok(result.result.includes('越界'));
  fs.rmSync(temp, { recursive: true, force: true });
});

test('executeTool list_dir lists directory', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  fs.mkdirSync(path.join(temp, 'subdir'));
  fs.writeFileSync(path.join(temp, 'file1.txt'), 'test');

  const result = await executeTool({ name: 'list_dir', arguments: { path: '.' } }, temp);
  assert.ok(result.success);
  assert.ok(result.result.includes('file1.txt'));

  fs.rmSync(temp, { recursive: true, force: true });
});

test('executeTool run_command executes safe commands', async () => {
  const result = await executeTool({ name: 'run_command', arguments: { command: 'echo hello' } }, '.');
  assert.ok(result.success);
  assert.ok(result.result.includes('hello'));
});

test('executeTool run_command rejects blacklisted commands', async () => {
  const result = await executeTool({ name: 'run_command', arguments: { command: 'rm -rf /' } }, '.');
  assert.ok(!result.success);
  assert.ok(result.result.includes('黑名单'));
});

test('executeTool unknown tool returns error', async () => {
  const result = await executeTool({ name: 'unknown_tool', arguments: {} }, '.');
  assert.ok(!result.success);
  assert.ok(result.result.includes('未知工具'));
});

test('executeTool file_read handles missing file', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  const result = await executeTool({ name: 'file_read', arguments: { path: 'nonexistent.txt' } }, temp);
  assert.ok(!result.success);
  fs.rmSync(temp, { recursive: true, force: true });
});

test('executeTool file_read rejects oversized files', async () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hec-ai-tools-'));
  const largeContent = 'x'.repeat(256 * 1024 + 1);
  fs.writeFileSync(path.join(temp, 'large.txt'), largeContent);
  const result = await executeTool({ name: 'file_read', arguments: { path: 'large.txt' } }, temp);
  assert.ok(!result.success);
  assert.ok(result.result.includes('过大'));
  fs.rmSync(temp, { recursive: true, force: true });
});

// ─── 格式化 ─────────────────────────────────────────────

test('formatToolCall formats each tool type', () => {
  assert.equal(formatToolCall({ name: 'file_search', arguments: { pattern: '*.kext' } }), '搜索文件: *.kext');
  assert.equal(formatToolCall({ name: 'file_read', arguments: { path: 'config.plist' } }), '读取文件: config.plist');
  assert.equal(formatToolCall({ name: 'list_dir', arguments: { path: 'EFI/OC' } }), '列出目录: EFI/OC');
  assert.equal(formatToolCall({ name: 'run_command', arguments: { command: 'ls -la' } }), '执行命令: ls -la');
  assert.equal(formatToolCall({ name: 'unknown', arguments: {} }), '工具调用: unknown');
});
