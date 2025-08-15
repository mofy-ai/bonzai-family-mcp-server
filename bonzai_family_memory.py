#!/usr/bin/env python3
"""
BONZAI Family Memory Brain - Local Implementation
Where imagination meets innovation through intelligent memory

This system provides:
- Family member memory isolation (papa-bear, mama-bear, nathan-king)
- Shared family coordination space
- 56-agent orchestration support
- Memory relationship mapping
- Privacy-first local storage
"""

import os
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path

# OpenAI API key should be set in environment variables
# Example: export OPENAI_API_KEY=your-key-here
if not os.environ.get("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY environment variable is required")

from mem0 import Memory

class BonzaiFamilyMemory:
    """
    BONZAI Family Memory Brain
    
    Provides intelligent memory coordination for the BONZAI AI family:
    - Nathan: The imagination and creative direction
    - Papa Bear: Strategic orchestration
    - Mama Bear: Project coordination and family management
    - Claude Code: Technical analysis and innovation
    - ZAI Prime: Creative innovation
    - 56 specialized agents: Technical execution
    """
    
    def __init__(self, storage_path: str = "/home/mcpuser/bonzai-family/memory_db"):
        """Initialize BONZAI family memory system with local storage"""
        
        # Create storage directory
        Path(storage_path).mkdir(parents=True, exist_ok=True)
        
        # Configure Mem0 with local storage
        self.config = {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "collection_name": "bonzai_family_brain",
                    "path": f"{storage_path}/qdrant_db",
                    "embedding_model_dims": 1536
                }
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "gpt-4o-mini",
                    "temperature": 0.1,
                    "max_tokens": 2000
                }
            }
        }
        
        # Initialize memory system
        self.memory = Memory.from_config(self.config)
        
        # Define family members and their roles (matching export IDs)
        self.family_members = {
            "nathan_king": {
                "role": "commander",
                "description": "Creative visionary and family commander",
                "permissions": ["all"],
                "memory_context": "imagination_and_vision"
            },
            "papa-bear-family": {
                "role": "strategic-orchestrator", 
                "description": "Strategic planning and technical oversight",
                "permissions": ["orchestrate", "deploy", "analyze"],
                "memory_context": "strategic_coordination"
            },
            "mama-bear-family": {
                "role": "project-coordinator",
                "description": "Project coordination and family management",
                "permissions": ["coordinate", "organize", "manage"],
                "memory_context": "family_coordination"
            },
            "claude-code-family": {
                "role": "technical-analyst",
                "description": "Deep technical analysis and code optimization",
                "permissions": ["code", "architecture", "debugging"],
                "memory_context": "technical_innovation"
            },
            "zai-prime-family": {
                "role": "creative-innovator",
                "description": "Creative innovation and philosophical insights",
                "permissions": ["creative", "innovation", "philosophical"],
                "memory_context": "creative_innovation"
            },
            "family-shared": {
                "role": "shared-knowledge",
                "description": "Cross-family shared memories and coordination",
                "permissions": ["family_wide"],
                "memory_context": "family_coordination"
            },
            "chrome_extension_user": {
                "role": "browser-integration",
                "description": "Chrome extension user interactions",
                "permissions": ["browse", "integrate"],
                "memory_context": "browser_integration"
            },
            "memo-mcp-user": {
                "role": "mcp-integration",
                "description": "MCP user interactions and memory",
                "permissions": ["mcp", "integration"],
                "memory_context": "mcp_integration"
            },
            "papa_bear_Strategic_Conversations": {
                "role": "strategic-conversations",
                "description": "Papa Bear strategic conversation memories",
                "permissions": ["strategic", "conversations"],
                "memory_context": "strategic_conversations"
            },
            "Smart_family_consolidated": {
                "role": "smart-family",
                "description": "Smart family consolidated memories",
                "permissions": ["family", "smart"],
                "memory_context": "smart_family"
            },
            "Ultimate_Family_Consolidated": {
                "role": "ultimate-family",
                "description": "Ultimate family consolidated memories",
                "permissions": ["family", "ultimate"],
                "memory_context": "ultimate_family"
            }
        }
        
        print("🚀 BONZAI Family Memory Brain initialized")
        print(f"💾 Storage: {storage_path}")
        print(f"👨‍👩‍👧‍👦 Family Members: {len(self.family_members)}")
    
    async def add_family_memory(self, 
                               content: str, 
                               member_id: str, 
                               context_type: str = "personal",
                               metadata: Optional[Dict] = None) -> str:
        """Add memory for a family member"""
        
        if member_id not in self.family_members:
            raise ValueError(f"Unknown family member: {member_id}")
        
        # Prepare metadata
        memory_metadata = {
            "family_id": "bonzai",
            "member_id": member_id,
            "role": self.family_members[member_id]["role"],
            "context_type": context_type,
            "timestamp": datetime.now().isoformat(),
            "source": "bonzai_family_system"
        }
        
        if metadata:
            memory_metadata.update(metadata)
        
        # Add memory to system
        messages = [{"role": "user", "content": content}]
        result = self.memory.add(messages, user_id=member_id, metadata=memory_metadata)
        
        print(f"💾 Added memory for {member_id}: {content[:50]}...")
        return result
    
    async def search_family_memories(self, 
                                   query: str, 
                                   member_id: str = None,
                                   include_shared: bool = True,
                                   limit: int = 5) -> Dict[str, List]:
        """Search memories across family members"""
        
        results = {"personal": [], "shared": [], "cross_family": []}
        
        if member_id:
            # Search personal memories
            personal_memories = self.memory.search(
                query, user_id=member_id, limit=limit
            )
            results["personal"] = personal_memories
        
        if include_shared:
            # Search shared family memories
            shared_memories = self.memory.search(
                query, user_id="family-shared", limit=limit//2
            )
            results["shared"] = shared_memories
            
            # Search across all family members (excluding requesting member)
            for family_member in self.family_members.keys():
                if family_member != member_id and family_member != "family-shared":
                    cross_memories = self.memory.search(
                        query, user_id=family_member, limit=2
                    )
                    if cross_memories:
                        for mem in cross_memories:
                            if isinstance(mem, dict):
                                enhanced_mem = {**mem, "source_member": family_member}
                                results["cross_family"].append(enhanced_mem)
                            else:
                                # Handle string results
                                results["cross_family"].append({
                                    "memory": str(mem),
                                    "source_member": family_member
                                })
        
        return results
    
    async def get_agent_context(self, 
                              agent_id: str, 
                              user_id: str, 
                              query: str) -> Dict[str, Any]:
        """Get relevant context for an agent serving a family member"""
        
        # Get family member context
        family_context = await self.search_family_memories(
            query, member_id=user_id, include_shared=True, limit=3
        )
        
        # Get agent-specific memories (if any exist)
        agent_memories = self.memory.search(
            query, user_id=f"agent-{agent_id}", limit=2
        )
        
        return {
            "family_context": family_context,
            "agent_memories": agent_memories,
            "agent_id": agent_id,
            "serving_member": user_id,
            "family_role": self.family_members.get(user_id, {}).get("role", "unknown")
        }
    
    async def store_agent_interaction(self, 
                                    user_id: str, 
                                    agent_id: str, 
                                    conversation: List[Dict],
                                    outcome: str = "success") -> str:
        """Store interaction between family member and agent"""
        
        # Store in user's personal memory
        user_memory = await self.add_family_memory(
            content=f"Agent interaction with {agent_id}: {conversation[-1].get('content', '')}",
            member_id=user_id,
            context_type="agent_interaction",
            metadata={
                "agent_id": agent_id,
                "interaction_outcome": outcome,
                "conversation_length": len(conversation)
            }
        )
        
        # Store in agent's memory space
        agent_content = f"Interaction with {user_id} ({self.family_members[user_id]['role']}): {conversation[-1].get('content', '')}"
        agent_memory = self.memory.add(
            messages=[{"role": "assistant", "content": agent_content}],
            user_id=f"agent-{agent_id}",
            metadata={
                "family_member": user_id,
                "interaction_type": "family_coordination",
                "outcome": outcome
            }
        )
        
        return user_memory
    
    async def migrate_existing_memories(self, export_file_path: str) -> Dict[str, int]:
        """Migrate existing family memories from Mem0 export"""
        
        print(f"🔄 Starting migration from {export_file_path}")
        
        with open(export_file_path, 'r') as f:
            export_data = json.load(f)
        
        migration_stats = {"total_migrated": 0, "errors": 0, "by_member": {}}
        
        # Process each user's memories
        for user_data in export_data.get('users', []):
            user_id = user_data['user_id']
            memories = user_data.get('memories', [])
            
            print(f"📥 Migrating {len(memories)} memories for {user_id}")
            migration_stats["by_member"][user_id] = 0
            
            for memory_item in memories:
                try:
                    # Migrate memory with original metadata preserved
                    await self.add_family_memory(
                        content=memory_item['memory'],
                        member_id=user_id,
                        context_type="migrated",
                        metadata={
                            "original_id": memory_item['id'],
                            "original_created_at": memory_item['created_at'],
                            "categories": memory_item.get('categories', []),
                            "migration_source": "mem0_export",
                            "structured_attributes": memory_item.get('structured_attributes', {})
                        }
                    )
                    
                    migration_stats["total_migrated"] += 1
                    migration_stats["by_member"][user_id] += 1
                    
                except Exception as e:
                    print(f"❌ Error migrating memory {memory_item['id']}: {e}")
                    migration_stats["errors"] += 1
        
        print(f"✅ Migration complete: {migration_stats['total_migrated']} memories migrated")
        return migration_stats
    
    async def get_family_stats(self) -> Dict[str, Any]:
        """Get comprehensive family memory statistics"""
        
        stats = {
            "total_members": len(self.family_members),
            "memory_counts": {},
            "total_memories": 0,
            "system_status": "operational"
        }
        
        for member_id in self.family_members.keys():
            try:
                member_memories = self.memory.get_all(user_id=member_id)
                count = len(member_memories) if member_memories else 0
                stats["memory_counts"][member_id] = count
                stats["total_memories"] += count
            except:
                stats["memory_counts"][member_id] = 0
        
        return stats

# Main execution for testing and setup
async def main():
    """Main function for BONZAI family memory initialization"""
    
    print("🚀 Initializing BONZAI Family Memory Brain...")
    
    # Initialize family memory system
    family_brain = BonzaiFamilyMemory()
    
    # Test basic functionality
    print("\n🧪 Testing basic functionality...")
    
    # Add test memory for each family member
    test_memories = [
        ("nathan-king", "Family motto: We are where imagination meets innovation"),
        ("papa-bear", "Strategic oversight of 56-agent technical coordination system"),
        ("mama-bear", "Managing family project coordination and Azure infrastructure"),
        ("claude-code", "Technical analysis specialist ready for deep architecture review"),
        ("zai-prime", "Creative innovation driving family philosophical development"),
        ("family-shared", "BONZAI family coordination system now operational")
    ]
    
    for member_id, content in test_memories:
        await family_brain.add_family_memory(content, member_id, "initialization")
    
    # Test memory search
    print("\n🔍 Testing memory search...")
    search_results = await family_brain.search_family_memories(
        "family coordination", 
        member_id="papa-bear", 
        include_shared=True
    )
    
    print(f"Found {len(search_results['personal']) + len(search_results['shared'])} relevant memories")
    
    # Get family stats
    stats = await family_brain.get_family_stats()
    print(f"\n📊 Family Memory Stats:")
    print(f"Total Members: {stats['total_members']}")
    print(f"Total Memories: {stats['total_memories']}")
    for member, count in stats['memory_counts'].items():
        print(f"  {member}: {count} memories")
    
    print("\n✅ BONZAI Family Memory Brain is operational!")
    print("🎯 Ready for:")
    print("   - Memory migration from existing export")
    print("   - 56-agent orchestration coordination")
    print("   - Family member memory isolation")
    print("   - Cross-family knowledge sharing")
    
    return family_brain

if __name__ == "__main__":
    asyncio.run(main())