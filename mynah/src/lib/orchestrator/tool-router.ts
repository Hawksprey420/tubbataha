/**
 * Mynah — Tool Router
 * Dispatches classified intents to the correct tool handler.
 * Manages the tool registry and handles errors/fallbacks.
 */

import type { ClassifiedIntent, ToolResult, ToolName } from './types';
import * as tandikan from '../tools/tandikan';
import * as bintanong from '../tools/bintanong';
import * as googleWorkspace from '../tools/google-workspace';
import * as googleClassroom from '../tools/google-classroom';
import * as canvas from '../tools/canvas';
import * as payments from '../tools/payments';

type ToolHandler = (
  action: string,
  params: Record<string, unknown>,
) => Promise<unknown>;

const TOOL_HANDLERS: Record<ToolName, ToolHandler> = {
  tandikan: tandikan.execute,
  bintanong: bintanong.execute,
  'google-workspace': googleWorkspace.execute,
  'google-classroom': googleClassroom.execute,
  canvas: canvas.execute,
  payments: payments.execute,
};

/**
 * Dispatch a classified intent to the appropriate tool handler.
 * Returns a ToolResult with the response data or error.
 */
export async function dispatch(intent: ClassifiedIntent): Promise<ToolResult> {
  const handler = TOOL_HANDLERS[intent.tool];

  if (!handler) {
    return {
      success: false,
      tool: intent.tool,
      action: intent.action,
      data: null,
      error: `Unknown tool: ${intent.tool}`,
      timestamp: new Date().toISOString(),
    };
  }

  try {
    const data = await handler(intent.action, intent.params);

    return {
      success: true,
      tool: intent.tool,
      action: intent.action,
      data,
      timestamp: new Date().toISOString(),
    };
  } catch (error) {
    const errorMessage =
      error instanceof Error ? error.message : 'Unknown error occurred';

    return {
      success: false,
      tool: intent.tool,
      action: intent.action,
      data: null,
      error: errorMessage,
      timestamp: new Date().toISOString(),
    };
  }
}
