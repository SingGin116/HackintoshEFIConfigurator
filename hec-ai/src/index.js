#!/usr/bin/env node
/**
 * HECAI — 黑苹果 EFI 配置工具集
 * 输出 OpenAI-compatible tools JSON，供任何 Agent（Claude Code / CodeX / 自定义 Agent）调用
 *
 * 用法:
 *   node src/index.js --tools             # 输出工具定义 JSON
 *   node src/index.js run <tool> --args <json>  # 执行工具并输出结果 JSON
 *   node src/index.js help                # 显示帮助
 */

import { fileURLToPath } from 'url';
import { resolve, dirname, join } from 'path';
import { TOOLS, executeTool, formatToolCall, getNeedsConfirmation, safeResolve, loadContext } from './tools.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const VERSION = '1.0.0';

// ─── 主函数 ─────────────────────────────────────────────
async function main() {
  const args = process.argv.slice(2);

  if (args.length === 0 || args[0] === 'help' || args[0] === '--help') {
    printHelp();
    return;
  }

  const cmd = args[0].toLowerCase();

  // 确定项目根目录
  const projectRoot = args.includes('--root')
    ? args[args.indexOf('--root') + 1] || process.cwd()
    : process.cwd();

  switch (cmd) {
    case 'tools':
    case 'list':
      // 输出 OpenAI-compatible 工具定义
      const output = {
        name: 'hec-ai',
        description: '黑苹果 EFI 配置工具集 — 文件搜索、读取、目录列出、命令执行',
        version: VERSION,
        project_root: projectRoot,
        tools: TOOLS,
      };
      process.stdout.write(JSON.stringify(output, null, 2) + '\n');
      break;

    case 'run':
    case 'exec':
      if (args.length < 3) {
        console.error('用法: hec-ai run <tool_name> --args <json>');
        console.error('示例: hec-ai run file_search --args \'{"pattern":"*.kext"}\'');
        process.exit(1);
      }
      const toolName = args[1];
      const argsIdx = args.indexOf('--args');
      if (argsIdx === -1 || args.length < argsIdx + 2) {
        console.error('错误: 需要 --args <JSON> 参数');
        process.exit(1);
      }
      let toolArgs;
      try {
        toolArgs = JSON.parse(args[argsIdx + 1]);
      } catch (e) {
        console.error(`错误: 无法解析 --args JSON: ${e.message}`);
        process.exit(1);
      }
      const call = { name: toolName, arguments: toolArgs };
      // 不在 CLI 层拦截确认工具；让 executeTool 自行处理安全策略
      // Agent 调用时应通过工具元数据（requiresConfirmation=true）判断是否需要二次确认
      const result = await executeTool(call, projectRoot);
      process.stdout.write(JSON.stringify(result, null, 2) + '\n');
      break;

    case 'help':
    case 'h':
      printHelp();
      break;

    case 'version':
    case 'v':
      console.log(`HECAI v${VERSION} — 黑苹果 EFI 配置工具集`);
      console.log(`项目根目录: ${projectRoot}`);
      console.log(`工具数量: ${TOOLS.length}`);
      break;

    case 'context':
    case 'info': {
      const ctx = loadContext(projectRoot);
      if (!ctx) {
        console.log(JSON.stringify({ project_path: projectRoot, note: '未找到 .workbuddy/project-snapshot.json' }, null, 2));
        break;
      }
      console.log(JSON.stringify({
        project_path: projectRoot,
        context: ctx,
      }, null, 2));
      break;
    }

    case 'resolve': {
      if (args.length < 2) {
        console.error('用法: hec-ai resolve <relative_path>');
        process.exit(1);
      }
      const relPath = args[1];
      const r = safeResolve(projectRoot, relPath);
      if (r.ok) {
        console.log(JSON.stringify({ resolved: r.fullPath, relative: relPath }, null, 2));
      } else {
        console.log(JSON.stringify({ error: r.error, relative: relPath }, null, 2));
        process.exit(1);
      }
      break;
    }

    default:
      console.error(`未知命令: ${cmd}`);
      printHelp();
      process.exit(1);
  }
}

function printHelp() {
  const lines = [
    '',
    '  HECAI — 黑苹果 EFI 配置工具集',
    `  版本: ${VERSION}`,
    '',
    '  用法:',
    '    node src/index.js <command> [options]',
    '',
    '  命令:',
    '    tools          输出 OpenAI-compatible 工具定义 JSON（供 Agent 调用）',
    '    run <tool>     执行工具，输出结果 JSON（--args <json>）',
    '    context        显示当前项目上下文（读取 project-snapshot.json）',
    '    resolve <path> 解析相对路径为绝对路径（安全检查演示）',
    '    help           显示此帮助信息',
    '    version        显示版本信息',
    '',
    '  示例:',
    '    # 输出工具定义（供 Agent 读取）',
    '    node src/index.js tools',
    '',
    '    # 在项目目录下搜索文件',
    '    node src/index.js run file_search --args \'{"pattern":"*.plist"}\' --root /path/to/EFI',
    '',
    '    # 查看项目配置',
    '    node src/index.js context',
    '',
    '  输出格式:',
    '    tools:    JSON 对象，包含 tools 数组（OpenAI function calling 格式）',
    '    run:      JSON 对象，包含 success 和 result 字段',
    '',
  ];
  console.log(lines.join('\n'));
}

main().catch((err) => {
  console.error(`HECAI 错误: ${err.message}`);
  process.exit(1);
});
