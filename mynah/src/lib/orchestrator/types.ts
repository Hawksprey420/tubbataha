/**
 * Mynah Orchestration Types
 * Core type definitions for the agentic orchestration layer.
 */

// ─── Intent Classification ─────────────────────────────────────────────────

export type ToolName =
  | 'tandikan'
  | 'bintanong'
  | 'google-workspace'
  | 'google-classroom'
  | 'canvas'
  | 'payments';

export interface ClassifiedIntent {
  tool: ToolName;
  action: string;
  params: Record<string, unknown>;
  confidence: number;
  rawQuery: string;
}

// ─── Tool Results ───────────────────────────────────────────────────────────

export interface ToolResult {
  success: boolean;
  tool: ToolName;
  action: string;
  data: unknown;
  error?: string;
  timestamp: string;
}

// ─── Composed Responses ─────────────────────────────────────────────────────

export interface ComposedResponse {
  message: string;
  data?: unknown;
  suggestions?: string[];
  source: ToolName;
  timestamp: string;
}

// ─── Orchestration Request/Response ─────────────────────────────────────────

export interface OrchestrationRequest {
  message: string;
  userId?: string;
  sessionId?: string;
  context?: Record<string, unknown>;
}

export interface OrchestrationResponse {
  response: ComposedResponse;
  intent: ClassifiedIntent;
  toolResult: ToolResult;
  processingTimeMs: number;
}

// ─── Tool Registration ──────────────────────────────────────────────────────

export interface ToolDefinition {
  name: ToolName;
  description: string;
  actions: ToolAction[];
  isAvailable: boolean;
}

export interface ToolAction {
  name: string;
  description: string;
  params: ToolParam[];
}

export interface ToolParam {
  name: string;
  type: 'string' | 'number' | 'boolean';
  required: boolean;
  description: string;
}

// ─── Chat Types ─────────────────────────────────────────────────────────────

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  toolResult?: ToolResult;
  composedResponse?: ComposedResponse;
}
