#!/usr/bin/env python3
"""
BONZAI Family Memory Migration Script
Imports 8,172 existing memories into the local family brain
"""

import asyncio
from bonzai_family_memory import BonzaiFamilyMemory

async def migrate_bonzai_memories():
    """Migrate all existing BONZAI family memories"""
    
    print("🚀 Starting BONZAI Family Memory Migration...")
    
    # Initialize family memory system
    family_brain = BonzaiFamilyMemory()
    
    # Path to existing memory export (not included in repository for security)
    export_file = "memories/COMPLETE_MEM0_EXPORT_20250812_095838.json"
    
    # Start migration
    migration_stats = await family_brain.migrate_existing_memories(export_file)
    
    print(f"\n✅ MIGRATION COMPLETE!")
    print(f"📊 Total memories migrated: {migration_stats['total_migrated']}")
    print(f"❌ Errors encountered: {migration_stats['errors']}")
    print(f"\n👨‍👩‍👧‍👦 Memories by family member:")
    
    for member, count in migration_stats['by_member'].items():
        print(f"   {member}: {count} memories")
    
    # Get final family stats
    final_stats = await family_brain.get_family_stats()
    print(f"\n🧠 BONZAI Family Brain Status:")
    print(f"   Total memories in system: {final_stats['total_memories']}")
    print(f"   System status: {final_stats['system_status']}")
    
    print(f"\n🎯 Ready for 56-agent orchestration and family coordination!")
    
    return family_brain, migration_stats

if __name__ == "__main__":
    asyncio.run(migrate_bonzai_memories())