/**
 * HECAI CLI 工具测试
 * 测试 index.js 的命令行输出和功能
 */
import { test } from 'node:test';
import assert from 'node:assert';
import { execFileSync } from 'child_process';
import { join } from 'path';
import fs from 'fs';
import os from 'os';

const CLI = join(process.cwd(), 'src', 'index.js');

// ─── 帮助和版本 ───────────────────────────────────────

test('hec-ai help 输出命令列表', () => {
  const output = execFileSync('node', [CLI, 'help'], { encoding: 'utf-8' });
  assert.ok(output.includes('HECAI'));
  assert.ok(output.includes('tools'));
  assert.ok(output.includes('run'));
  assert.ok(output.includes('context'));
});

test('hec-ai version 输出版本号', () => {
  const output = execFileSync('node', [CLI, 'version'], { encoding: 'utf-8' });
  assert.ok(output.includes('1.0.0'));
});

// ─── 工具定义输出 ─────────────────────────────────────

test('hec-ai tools 输出有效 JSON', () => {
  const output = execFileSync('node', [CLI, 'tools'], { encoding: 'utf-8' });
  const parsed = JSON.parse(output);
  assert.equal(parsed.name, 'hec-ai');
  assert.equal(parsed.tools.length, 4);
  assert.ok(parsed.tools.some((t) => t.function.name === 'file_search'));
  assert.ok(parsed.tools.some((t) => t.function.name === 'run_command'));
});

test('hec-ai tools JSON 兼容 OpenAI format', () => {
  const output = execFileSync('node', [CLI, 'tools'], { encoding: 'utf-8' });
  const parsed = JSON.parse(output);
  for (const tool of parsed.tools) {
    assert.equal(tool.type, 'function');
    assert.ok(tool.function.name);
    assert.ok(tool.function.description);
    assert.ok(tool.function.parameters);
  }
});

// ─── 工具执行 ─────────────────────────────────────────

test('hec-ai run file_search 执行搜索', () => {
  const tempDir = fs.mkdtempSync(join(os.tmpdir(), 'hec-ai-cli-'));
  fs.mkdirSync(join(tempDir, 'EFI', 'OC', 'Kexts'), { recursive: true });
  fs.writeFileSync(join(tempDir, 'EFI', 'OC', 'Kexts', 'Lilu.kext'), 'test');

  const output = execFileSync('node', [CLI, 'run', 'file_search', '--args', JSON.stringify({ pattern: '*.kext' }), '--root', tempDir], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.success);
  assert.ok(result.result.includes('Lilu.kext'));

  fs.rmSync(tempDir, { recursive: true, force: true });
});

test('hec-ai run file_read 读取文件', () => {
  const tempDir = fs.mkdtempSync(join(os.tmpdir(), 'hec-ai-cli-'));
  fs.writeFileSync(join(tempDir, 'test.txt'), 'Hello World');

  const output = execFileSync('node', [CLI, 'run', 'file_read', '--args', JSON.stringify({ path: 'test.txt' }), '--root', tempDir], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.success);
  assert.ok(result.result.includes('Hello World'));

  fs.rmSync(tempDir, { recursive: true, force: true });
});

test('hec-ai run list_dir 列出目录', () => {
  const tempDir = fs.mkdtempSync(join(os.tmpdir(), 'hec-ai-cli-'));
  fs.writeFileSync(join(tempDir, 'file1.txt'), 'test');
  fs.mkdirSync(join(tempDir, 'subdir'));

  const output = execFileSync('node', [CLI, 'run', 'list_dir', '--args', JSON.stringify({}), '--root', tempDir], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.success);
  assert.ok(result.result.includes('file1.txt'));
  assert.ok(result.result.includes('subdir'));

  fs.rmSync(tempDir, { recursive: true, force: true });
});

test('hec-ai run run_command 执行安全命令', () => {
  const output = execFileSync('node', [CLI, 'run', 'run_command', '--args', JSON.stringify({ command: 'echo hello' }), '--root', '.'], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.success);
  assert.ok(result.result.includes('hello'));
});

test('hec-ai run 拒绝黑名单命令', () => {
  const output = execFileSync('node', [CLI, 'run', 'run_command', '--args', JSON.stringify({ command: 'rm -rf /' }), '--root', '.'], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(!result.success);
  assert.ok(result.result.includes('黑名单'));
});

test('hec-ai run 需要确认的工具正常执行（CLI 不拦截）', () => {
  // run_command 需要确认的标记在工具元数据中，CLI 层不拦截
  // Agent 通过 tools JSON 的 requiresConfirmation=true 自行判断是否需要二次确认
  const output = execFileSync('node', [CLI, 'run', 'run_command', '--args', JSON.stringify({ command: 'ls' }), '--root', '.'], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.success);
});

// ─── 上下文加载 ───────────────────────────────────────

test('hec-ai context 未找到 snapshot 时返回提示', () => {
  const tempDir = fs.mkdtempSync(join(os.tmpdir(), 'hec-ai-cli-'));
  const output = execFileSync('node', [CLI, 'context', '--root', tempDir], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.note);
  assert.ok(result.note.includes('project-snapshot'));

  fs.rmSync(tempDir, { recursive: true, force: true });
});

// ─── 路径解析 ─────────────────────────────────────────

test('hec-ai resolve 解析相对路径', () => {
  const output = execFileSync('node', [CLI, 'resolve', 'EFI/OC/config.plist'], { encoding: 'utf-8' });
  const result = JSON.parse(output);
  assert.ok(result.resolved);
  assert.ok(result.resolved.includes('EFI'));
});

test('hec-ai resolve 拒绝越界路径', () => {
  // 越界路径应返回 JSON 错误并 exit code 1
  let threw = false;
  try {
    execFileSync('node', [CLI, 'resolve', '../../../etc/passwd'], { encoding: 'utf-8' });
  } catch (e) {
    threw = true;
    const result = JSON.parse(e.stdout);
    assert.ok(result.error);
    assert.ok(result.error.includes('越界'));
  }
  assert.ok(threw, '应为越界路径退出非零状态码');
});
