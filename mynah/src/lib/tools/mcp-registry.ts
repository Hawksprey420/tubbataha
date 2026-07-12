/**
 * MCP Slot Registry — Future Extension Point
 *
 * This registry enables external tools to be connected to Mynah
 * via the Model Context Protocol (MCP). Each slot represents
 * a potential tool that can be registered at runtime.
 *
 * Usage:
 *   1. Define a new MCP server in the Mynah configuration
 *   2. Register the tool in this registry
 *   3. The Tool Router will automatically include it in dispatching
 *
 * Example MCP tool registration:
 *   registerMCPTool({
 *     name: 'library',
 *     description: 'PalSU Library catalog search',
 *     serverUrl: 'mcp://library.palsu.edu.ph',
 *     actions: ['search', 'checkAvailability', 'reserve'],
 *   });
 */

export interface MCPToolSlot {
  name: string;
  description: string;
  serverUrl: string;
  actions: string[];
  isConnected: boolean;
}

const mcpRegistry: Map<string, MCPToolSlot> = new Map();

export function registerMCPTool(tool: MCPToolSlot): void {
  mcpRegistry.set(tool.name, { ...tool, isConnected: false });
}

export function getMCPTool(name: string): MCPToolSlot | undefined {
  return mcpRegistry.get(name);
}

export function listMCPTools(): MCPToolSlot[] {
  return Array.from(mcpRegistry.values());
}

export function connectMCPTool(name: string): boolean {
  const tool = mcpRegistry.get(name);
  if (tool) {
    tool.isConnected = true;
    return true;
  }
  return false;
}

// Pre-registered slots (documented but not yet connected)
registerMCPTool({
  name: 'bintanong-rag',
  description: 'Bintanong Neuro-Symbolic RAG — Academic intelligence and policy retrieval',
  serverUrl: 'mcp://localhost:8001',
  actions: ['query', 'retrievePolicy', 'searchCurriculum'],
  isConnected: false,
});
