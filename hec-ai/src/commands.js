/**
 * HECAI 工具命令元数据
 * 供外部 Agent 查询工具备选列表和参数说明
 */

import { TOOLS, TOOL_META } from './tools.js';

export const COMMANDS = TOOLS.map((tool) => ({
  name: tool.function.name,
  description: tool.function.description,
  parameters: tool.function.parameters,
}));

export { TOOLS, TOOL_META };
