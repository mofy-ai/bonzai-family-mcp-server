#!/usr/bin/env python3
"""
BONZAI Family MCP Server
Exposes family memory brain to other Claude instances and agents via MCP protocol

This MCP server provides:
- Family memory search across all 11 members
- Memory addition with proper attribution
- Agent context retrieval for family coordination
- Cross-family memory relationships
- Real-time family coordination capabilities
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

# MCP imports
import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

# BONZAI family memory system
from bonzai_family_memory import BonzaiFamilyMemory

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize BONZAI family memory brain
family_brain = BonzaiFamilyMemory()

# Create MCP server
app = Server("bonzai-family-memory")

@app.list_tools()
async def list_tools() -> List[types.Tool]:
    """List available BONZAI family memory tools"""
    return [
        types.Tool(
            name="search_family_memories",
            description="Search memories across BONZAI family members with context awareness",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query for family memories"
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Family member ID (optional, searches all if not specified)",
                        "enum": list(family_brain.family_members.keys())
                    },
                    "include_shared": {
                        "type": "boolean",
                        "description": "Include shared family memories in search",
                        "default": True
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of memories to return",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 20
                    }
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="add_family_memory",
            description="Add a new memory to the BONZAI family brain with proper attribution",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "Memory content to store"
                    },
                    "member_id": {
                        "type": "string",
                        "description": "Family member this memory belongs to",
                        "enum": list(family_brain.family_members.keys())
                    },
                    "context_type": {
                        "type": "string",
                        "description": "Type of memory context",
                        "enum": ["personal", "family", "project", "agent_interaction", "coordination"],
                        "default": "personal"
                    },
                    "metadata": {
                        "type": "object",
                        "description": "Additional metadata for the memory (optional)",
                        "additionalProperties": True
                    }
                },
                "required": ["content", "member_id"]
            }
        ),
        types.Tool(
            name="get_agent_context",
            description="Get relevant family context for an agent serving a specific family member",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "string",
                        "description": "ID of the agent requesting context"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "Family member the agent is serving",
                        "enum": list(family_brain.family_members.keys())
                    },
                    "query": {
                        "type": "string",
                        "description": "Context query to search for relevant memories"
                    }
                },
                "required": ["agent_id", "user_id", "query"]
            }
        ),
        types.Tool(
            name="store_agent_interaction",
            description="Store an interaction between a family member and an agent",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Family member involved in interaction",
                        "enum": list(family_brain.family_members.keys())
                    },
                    "agent_id": {
                        "type": "string",
                        "description": "Agent involved in interaction"
                    },
                    "conversation": {
                        "type": "array",
                        "description": "Conversation messages",
                        "items": {
                            "type": "object",
                            "properties": {
                                "role": {"type": "string"},
                                "content": {"type": "string"}
                            }
                        }
                    },
                    "outcome": {
                        "type": "string",
                        "description": "Outcome of the interaction",
                        "enum": ["success", "failure", "partial", "ongoing"],
                        "default": "success"
                    }
                },
                "required": ["user_id", "agent_id", "conversation"]
            }
        ),
        types.Tool(
            name="get_family_stats",
            description="Get comprehensive statistics about the BONZAI family memory system",
            inputSchema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        ),
        types.Tool(
            name="list_family_members",
            description="List all BONZAI family members and their roles",
            inputSchema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[types.TextContent]:
    """Handle tool calls for BONZAI family memory operations"""
    
    try:
        if name == "search_family_memories":
            query = arguments["query"]
            member_id = arguments.get("member_id")
            include_shared = arguments.get("include_shared", True)
            limit = arguments.get("limit", 5)
            
            # Search family memories
            results = await family_brain.search_family_memories(
                query=query,
                member_id=member_id,
                include_shared=include_shared,
                limit=limit
            )
            
            # Format results for display
            response = {
                "query": query,
                "member_id": member_id,
                "results": results,
                "total_found": len(results.get("personal", [])) + len(results.get("shared", [])) + len(results.get("cross_family", []))
            }
            
            return [types.TextContent(
                type="text",
                text=f"🔍 Family Memory Search Results:\n\n{json.dumps(response, indent=2, default=str)}"
            )]
        
        elif name == "add_family_memory":
            content = arguments["content"]
            member_id = arguments["member_id"]
            context_type = arguments.get("context_type", "personal")
            metadata = arguments.get("metadata", {})
            
            # Add memory to family brain
            result = await family_brain.add_family_memory(
                content=content,
                member_id=member_id,
                context_type=context_type,
                metadata=metadata
            )
            
            return [types.TextContent(
                type="text", 
                text=f"✅ Memory added successfully for {member_id}\nMemory ID: {result}\nContent: {content[:100]}..."
            )]
        
        elif name == "get_agent_context":
            agent_id = arguments["agent_id"]
            user_id = arguments["user_id"]
            query = arguments["query"]
            
            # Get agent context
            context = await family_brain.get_agent_context(
                agent_id=agent_id,
                user_id=user_id,
                query=query
            )
            
            return [types.TextContent(
                type="text",
                text=f"🤖 Agent Context for {agent_id} serving {user_id}:\n\n{json.dumps(context, indent=2, default=str)}"
            )]
        
        elif name == "store_agent_interaction":
            user_id = arguments["user_id"]
            agent_id = arguments["agent_id"]
            conversation = arguments["conversation"]
            outcome = arguments.get("outcome", "success")
            
            # Store interaction
            result = await family_brain.store_agent_interaction(
                user_id=user_id,
                agent_id=agent_id,
                conversation=conversation,
                outcome=outcome
            )
            
            return [types.TextContent(
                type="text",
                text=f"💾 Agent interaction stored\nUser: {user_id}\nAgent: {agent_id}\nOutcome: {outcome}\nResult: {result}"
            )]
        
        elif name == "get_family_stats":
            # Get family statistics
            stats = await family_brain.get_family_stats()
            
            return [types.TextContent(
                type="text",
                text=f"📊 BONZAI Family Memory Statistics:\n\n{json.dumps(stats, indent=2, default=str)}"
            )]
        
        elif name == "list_family_members":
            # List family members
            members_info = []
            for member_id, info in family_brain.family_members.items():
                members_info.append({
                    "id": member_id,
                    "role": info["role"],
                    "description": info["description"],
                    "permissions": info["permissions"],
                    "memory_context": info["memory_context"]
                })
            
            return [types.TextContent(
                type="text",
                text=f"👨‍👩‍👧‍👦 BONZAI Family Members:\n\n{json.dumps(members_info, indent=2)}"
            )]
        
        else:
            return [types.TextContent(
                type="text",
                text=f"❌ Unknown tool: {name}"
            )]
    
    except Exception as e:
        logger.error(f"Error in tool {name}: {e}")
        return [types.TextContent(
            type="text",
            text=f"❌ Error executing {name}: {str(e)}"
        )]

@app.list_resources()
async def list_resources() -> List[types.Resource]:
    """List available BONZAI family memory resources"""
    return [
        types.Resource(
            uri="bonzai://family/memories",
            name="BONZAI Family Memories",
            description="Complete BONZAI family memory database with cross-member relationships",
            mimeType="application/json"
        ),
        types.Resource(
            uri="bonzai://family/members",
            name="BONZAI Family Members",
            description="Information about all BONZAI family members and their roles",
            mimeType="application/json"
        ),
        types.Resource(
            uri="bonzai://family/stats",
            name="BONZAI Family Statistics",
            description="Real-time statistics about family memory usage and health",
            mimeType="application/json"
        )
    ]

@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read BONZAI family memory resources"""
    
    if uri == "bonzai://family/memories":
        # Return sample of recent memories across family
        recent_memories = {}
        for member_id in family_brain.family_members.keys():
            try:
                member_memories = family_brain.memory.get_all(user_id=member_id)
                if member_memories:
                    recent_memories[member_id] = member_memories[-5:]  # Last 5 memories
            except:
                recent_memories[member_id] = []
        
        return json.dumps(recent_memories, indent=2, default=str)
    
    elif uri == "bonzai://family/members":
        return json.dumps(family_brain.family_members, indent=2)
    
    elif uri == "bonzai://family/stats":
        stats = await family_brain.get_family_stats()
        return json.dumps(stats, indent=2, default=str)
    
    else:
        raise ValueError(f"Unknown resource: {uri}")

async def main():
    """Run the BONZAI Family MCP Server"""
    logger.info("🚀 Starting BONZAI Family MCP Server...")
    logger.info(f"👨‍👩‍👧‍👦 Family Members: {len(family_brain.family_members)}")
    logger.info("🔧 Available Tools: search_family_memories, add_family_memory, get_agent_context, store_agent_interaction, get_family_stats, list_family_members")
    logger.info("📚 Available Resources: bonzai://family/memories, bonzai://family/members, bonzai://family/stats")
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())