#!/usr/bin/env node
/**
 * BONZAI Family MCP Server (TypeScript/NPX version)
 * Where imagination meets innovation
 * 
 * NPX Usage:
 * npx @bonzai-family/mcp-server
 * 
 * Or in Claude Desktop config:
 * {
 *   "mcpServers": {
 *     "bonzai-family": {
 *       "command": "npx",
 *       "args": ["@bonzai-family/mcp-server"],
 *       "env": {
 *         "BONZAI_API_URL": "your-hosted-url",
 *         "BONZAI_AUTH_TOKEN": "your-auth-token"
 *       }
 *     }
 *   }
 * }
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  Tool,
  CallToolResult,
  TextContent,
  ListResourcesRequestSchema,
  ReadResourceRequestSchema,
  Resource
} from '@modelcontextprotocol/sdk/types.js';
import fetch from 'node-fetch';

// Configuration from environment
const BONZAI_API_URL = process.env.BONZAI_API_URL || 'http://localhost:8765';
const BONZAI_AUTH_TOKEN = process.env.BONZAI_AUTH_TOKEN || 'bonzai-family-token';

class BonzaiMCPServer {
  private server: Server;
  
  constructor() {
    this.server = new Server(
      {
        name: 'bonzai-family-mcp',
        version: '1.0.0'
      },
      {
        capabilities: {
          tools: {},
          resources: {}
        }
      }
    );

    this.setupToolHandlers();
    this.setupResourceHandlers();
  }

  private setupToolHandlers() {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      return {
        tools: [
          {
            name: 'search_family_memories',
            description: 'Search across BONZAI family memories with Nathan\'s ADHD-friendly interface',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'What you want to search for (be specific but natural)'
                },
                member_id: {
                  type: 'string',
                  description: 'Which family member to focus on (optional)',
                  enum: ['nathan_king', 'papa-bear-family', 'mama-bear-family', 'claude-code-family', 'zai-prime-family']
                },
                quick_mode: {
                  type: 'boolean',
                  description: 'ADHD-friendly: return quick, digestible results',
                  default: true
                }
              },
              required: ['query']
            }
          } as Tool,
          {
            name: 'get_agent_prompt',
            description: 'Get an agent prompt by name (ADHD-friendly quick access)',
            inputSchema: {
              type: 'object',
              properties: {
                prompt_name: {
                  type: 'string',
                  description: 'Prompt name (e.g., "cursor_agent_prompt", "devin_ai_prompt")'
                },
                quick_pattern: {
                  type: 'string',
                  description: 'Quick access pattern: "dev", "chat", "code", "creative", "tools"',
                  enum: ['dev', 'chat', 'code', 'creative', 'tools']
                }
              }
            }
          } as Tool,
          {
            name: 'add_family_memory',
            description: 'Add a new memory to BONZAI family brain',
            inputSchema: {
              type: 'object',
              properties: {
                content: {
                  type: 'string',
                  description: 'What happened or what you learned'
                },
                member_id: {
                  type: 'string',
                  description: 'Which family member this relates to',
                  enum: ['nathan_king', 'papa-bear-family', 'mama-bear-family', 'claude-code-family', 'zai-prime-family']
                },
                context_type: {
                  type: 'string',
                  description: 'Type of memory',
                  enum: ['personal', 'family', 'project', 'agent_interaction', 'coordination'],
                  default: 'personal'
                }
              },
              required: ['content', 'member_id']
            }
          } as Tool,
          {
            name: 'delegate_to_agent',
            description: 'Delegate a task to a specific family member/agent',
            inputSchema: {
              type: 'object',
              properties: {
                agent_id: {
                  type: 'string',
                  description: 'Which agent to delegate to'
                },
                task_description: {
                  type: 'string',
                  description: 'What needs to be done (be clear and specific)'
                },
                priority: {
                  type: 'integer',
                  description: 'Priority level (1-10, 10 being urgent)',
                  minimum: 1,
                  maximum: 10,
                  default: 5
                },
                family_member: {
                  type: 'string',
                  description: 'Family member context for the task',
                  enum: ['nathan_king', 'papa-bear-family', 'mama-bear-family', 'claude-code-family', 'zai-prime-family']
                }
              },
              required: ['agent_id', 'task_description']
            }
          } as Tool,
          {
            name: 'get_family_status',
            description: 'Get current BONZAI family system status (ADHD-friendly summary)',
            inputSchema: {
              type: 'object',
              properties: {
                detailed: {
                  type: 'boolean',
                  description: 'Include detailed technical information',
                  default: false
                }
              }
            }
          } as Tool
        ]
      };
    });

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'search_family_memories':
            return await this.searchFamilyMemories(args);
          
          case 'get_agent_prompt':
            return await this.getAgentPrompt(args);
          
          case 'add_family_memory':
            return await this.addFamilyMemory(args);
          
          case 'delegate_to_agent':
            return await this.delegateToAgent(args);
          
          case 'get_family_status':
            return await this.getFamilyStatus(args);
          
          default:
            throw new Error(`Unknown tool: ${name}`);
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `❌ Error: ${error instanceof Error ? error.message : 'Unknown error'}`
            } as TextContent
          ]
        };
      }
    });
  }

  private setupResourceHandlers() {
    // List resources
    this.server.setRequestHandler(ListResourcesRequestSchema, async () => {
      return {
        resources: [
          {
            uri: 'bonzai://family/dashboard',
            name: 'BONZAI Family Dashboard',
            description: 'ADHD-friendly family coordination dashboard',
            mimeType: 'application/json'
          } as Resource,
          {
            uri: 'bonzai://prompts/catalog',
            name: 'Agent Prompts Catalog',
            description: 'All 48+ agent prompts organized for easy access',
            mimeType: 'application/json'
          } as Resource
        ]
      };
    });

    // Read resources
    this.server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
      const { uri } = request.params;

      switch (uri) {
        case 'bonzai://family/dashboard':
          const dashboard = await this.getFamilyDashboard();
          return { contents: [{ uri, mimeType: 'application/json', text: JSON.stringify(dashboard, null, 2) }] };
        
        case 'bonzai://prompts/catalog':
          const prompts = await this.getPromptsCatalog();
          return { contents: [{ uri, mimeType: 'application/json', text: JSON.stringify(prompts, null, 2) }] };
        
        default:
          throw new Error(`Unknown resource: ${uri}`);
      }
    });
  }

  private async apiCall(endpoint: string, method: 'GET' | 'POST' = 'GET', data?: any): Promise<any> {
    const url = `${BONZAI_API_URL}${endpoint}`;
    const options: any = {
      method,
      headers: {
        'Authorization': `Bearer ${BONZAI_AUTH_TOKEN}`,
        'Content-Type': 'application/json'
      }
    };

    if (data && method === 'POST') {
      options.body = JSON.stringify(data);
    }

    const response = await fetch(url, options);
    
    if (!response.ok) {
      throw new Error(`API call failed: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  }

  private async searchFamilyMemories(args: any): Promise<CallToolResult> {
    const result = await this.apiCall('/api/family/memory/search', 'POST', {
      query: args.query,
      member_id: args.member_id,
      limit: args.quick_mode ? 3 : 10
    });

    const formatted = this.formatMemoryResults(result, args.quick_mode);
    
    return {
      content: [
        {
          type: 'text',
          text: formatted
        } as TextContent
      ]
    };
  }

  private async getAgentPrompt(args: any): Promise<CallToolResult> {
    // This would call our agent prompt loader
    let promptText = '';
    
    if (args.prompt_name) {
      promptText = `🤖 Agent Prompt: ${args.prompt_name}\n\n[Prompt content would be loaded from the agent prompt loader system]`;
    } else if (args.quick_pattern) {
      promptText = `🔥 Quick Access Pattern: "${args.quick_pattern}"\n\nAvailable prompts:\n- cursor_agent_prompt\n- devin_ai_prompt\n- lovable_agent_prompt\n\n[This would show all prompts matching the pattern]`;
    }

    return {
      content: [
        {
          type: 'text',
          text: promptText
        } as TextContent
      ]
    };
  }

  private async addFamilyMemory(args: any): Promise<CallToolResult> {
    const result = await this.apiCall('/api/family/memory/add', 'POST', {
      content: args.content,
      member_id: args.member_id,
      context_type: args.context_type || 'personal'
    });

    return {
      content: [
        {
          type: 'text',
          text: `✅ Memory added successfully for ${args.member_id}\n\nMemory ID: ${result.memory_id}\nContent: ${args.content.substring(0, 100)}...`
        } as TextContent
      ]
    };
  }

  private async delegateToAgent(args: any): Promise<CallToolResult> {
    const result = await this.apiCall('/api/agents/delegate', 'POST', {
      agent_id: args.agent_id,
      task_description: args.task_description,
      priority: args.priority || 5,
      family_member: args.family_member
    });

    return {
      content: [
        {
          type: 'text',
          text: `🎯 Task delegated successfully!\n\nTask ID: ${result.task_id}\nAgent: ${args.agent_id}\nPriority: ${args.priority}/10\nDescription: ${args.task_description}`
        } as TextContent
      ]
    };
  }

  private async getFamilyStatus(args: any): Promise<CallToolResult> {
    const health = await this.apiCall('/api/health');
    const stats = await this.apiCall('/api/family/stats');

    const statusText = args.detailed 
      ? JSON.stringify({ health, stats }, null, 2)
      : this.formatADHDFriendlyStatus(health, stats);

    return {
      content: [
        {
          type: 'text',
          text: statusText
        } as TextContent
      ]
    };
  }

  private formatMemoryResults(result: any, quickMode: boolean): string {
    if (quickMode) {
      return `🔍 Found memories for: "${result.query}"\n\n${this.formatQuickResults(result.results)}`;
    }
    
    return `🔍 Family Memory Search Results:\n\n${JSON.stringify(result, null, 2)}`;
  }

  private formatQuickResults(results: any): string {
    let output = '';
    
    if (results.personal && results.personal.length > 0) {
      output += `📝 Personal: ${results.personal.length} memories\n`;
    }
    
    if (results.shared && results.shared.results && results.shared.results.length > 0) {
      output += `👨‍👩‍👧‍👦 Shared: ${results.shared.results.length} memories\n`;
    }
    
    if (results.cross_family && results.cross_family.length > 0) {
      output += `🔗 Cross-Family: ${results.cross_family.length} memories\n`;
    }
    
    return output || 'No memories found for this search.';
  }

  private formatADHDFriendlyStatus(health: any, stats: any): string {
    const status = health.status === 'healthy' ? '✅' : '⚠️';
    
    return `${status} BONZAI Family Status\n\n` +
           `💚 System: ${health.status}\n` +
           `👨‍👩‍👧‍👦 Family Members: ${stats.stats.total_members}\n` +
           `🧠 Total Memories: ${stats.stats.total_memories}\n` +
           `🔗 Active Connections: ${health.components.active_sessions}\n\n` +
           `"Where imagination meets innovation" 💜`;
  }

  private async getFamilyDashboard(): Promise<any> {
    const health = await this.apiCall('/api/health');
    const stats = await this.apiCall('/api/family/stats');
    
    return {
      motto: "Where imagination meets innovation",
      status: health.status,
      family_members: stats.stats.total_members,
      total_memories: stats.stats.total_memories,
      quick_access_tip: "Use patterns: dev, chat, code, creative, tools",
      last_updated: new Date().toISOString()
    };
  }

  private async getPromptsCatalog(): Promise<any> {
    return {
      total_prompts: 48,
      categories: {
        "dev": ["cursor_agent_prompt", "devin_ai_prompt", "lovable_agent_prompt"],
        "chat": ["perplexity_prompt", "cluely_prompt", "trae_prompt"],
        "code": ["bolt_prompt", "same_dev_prompt", "replit_prompt"],
        "creative": ["junie_prompt", "kiro_prompt", "z_ai_code_prompt"],
        "tools": ["manus_agent_prompt", "orchids_prompt", "warp_prompt"]
      },
      usage_tip: "Reference prompts by name or use quick patterns"
    };
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('🚀 BONZAI Family MCP Server running via NPX');
    console.error('💜 Where imagination meets innovation');
  }
}

// Run the server if this file is executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  const server = new BonzaiMCPServer();
  server.run().catch(console.error);
}

export { BonzaiMCPServer };