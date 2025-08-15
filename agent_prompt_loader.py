#!/usr/bin/env python3
"""
BONZAI Agent Prompt Loader
ADHD/Aspergers-friendly system for loading and managing all agent prompts

This system makes it brain-friendly for Nathan:
- Simple, clear categories
- Quick access patterns
- No overwhelming choices
- Contextual suggestions
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class AgentPrompt:
    """Single agent prompt with metadata"""
    name: str
    category: str
    content: str
    tools: Optional[str] = None
    file_path: str = ""
    description: str = ""
    use_cases: List[str] = None
    
    def __post_init__(self):
        if self.use_cases is None:
            self.use_cases = []

class AgentPromptLoader:
    """ADHD/Aspergers-friendly agent prompt management system"""
    
    def __init__(self, agents_path: str = "/home/mcpuser/bonzai-mcp-orchestration/agents"):
        self.agents_path = Path(agents_path)
        self.prompts: Dict[str, AgentPrompt] = {}
        self.categories: Dict[str, List[str]] = {}
        
        # ADHD-friendly categorization
        self.category_mappings = {
            "cursor": ["cursor", "vscode", "ide"],
            "ai_coding": ["devin", "lovable", "same", "replit", "bolt", "cline"],
            "chat_ai": ["perplexity", "cluely", "trae"],
            "specialized": ["orchids", "warp", "windsurf", "xcode"],
            "dev_tools": ["manus", "codex", "z.ai"],
            "creative": ["junie", "kiro", "spawn"],
            "open_source": ["roocode", "lumo"]
        }
        
        # Nathan's brain-friendly quick access patterns
        self.quick_access = {
            "dev": ["cursor", "devin", "lovable", "bolt"],
            "chat": ["perplexity", "cluely", "trae"],
            "code": ["vscode", "cursor", "same", "replit"],
            "creative": ["junie", "kiro", "z.ai"],
            "tools": ["manus", "orchids", "warp"]
        }
        
        self.load_all_prompts()
    
    def load_all_prompts(self):
        """Load all agent prompts with ADHD-friendly organization"""
        logger.info("🧠 Loading agent prompts in ADHD-friendly format...")
        
        for root, dirs, files in os.walk(self.agents_path):
            for file in files:
                if file.endswith(('.txt', '.json')):
                    file_path = Path(root) / file
                    
                    try:
                        # Determine category from folder structure
                        relative_path = file_path.relative_to(self.agents_path)
                        category = self._categorize_prompt(str(relative_path))
                        
                        # Load content
                        content = file_path.read_text(encoding='utf-8', errors='ignore')
                        
                        # Create prompt object
                        prompt_name = self._create_prompt_name(relative_path)
                        
                        # Load tools if available
                        tools_content = None
                        if file.endswith('.txt'):
                            tools_file = file_path.parent / file.replace('.txt', '.json')
                            if tools_file.exists():
                                tools_content = tools_file.read_text(encoding='utf-8')
                        
                        agent_prompt = AgentPrompt(
                            name=prompt_name,
                            category=category,
                            content=content,
                            tools=tools_content,
                            file_path=str(file_path),
                            description=self._generate_description(content),
                            use_cases=self._determine_use_cases(prompt_name, content)
                        )
                        
                        self.prompts[prompt_name] = agent_prompt
                        
                        # Add to category index
                        if category not in self.categories:
                            self.categories[category] = []
                        self.categories[category].append(prompt_name)
                        
                    except Exception as e:
                        logger.warning(f"Failed to load {file_path}: {e}")
        
        logger.info(f"✅ Loaded {len(self.prompts)} agent prompts across {len(self.categories)} categories")
    
    def _categorize_prompt(self, path: str) -> str:
        """Categorize prompt based on path and content"""
        path_lower = path.lower()
        
        for category, keywords in self.category_mappings.items():
            if any(keyword in path_lower for keyword in keywords):
                return category
        
        # Default categorization based on folder name
        if "cursor" in path_lower or "vscode" in path_lower:
            return "cursor"
        elif "open source" in path_lower:
            return "open_source"
        elif any(ai in path_lower for ai in ["devin", "lovable", "same", "replit"]):
            return "ai_coding"
        else:
            return "specialized"
    
    def _create_prompt_name(self, relative_path: Path) -> str:
        """Create a clean, ADHD-friendly prompt name"""
        # Use folder name + file name for clarity
        folder = relative_path.parent.name if relative_path.parent.name != "." else ""
        file_name = relative_path.stem
        
        if folder and folder != file_name:
            return f"{folder}_{file_name}".lower().replace(" ", "_")
        else:
            return file_name.lower().replace(" ", "_")
    
    def _generate_description(self, content: str) -> str:
        """Generate a brief description from content"""
        # Take first few meaningful lines
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        if lines:
            first_line = lines[0]
            if len(first_line) > 100:
                return first_line[:100] + "..."
            elif len(lines) > 1:
                return f"{first_line} {lines[1][:50]}..."
            else:
                return first_line
        return "Agent prompt"
    
    def _determine_use_cases(self, name: str, content: str) -> List[str]:
        """Determine use cases for the prompt"""
        use_cases = []
        name_lower = name.lower()
        content_lower = content.lower()
        
        # Common use case patterns
        if any(word in name_lower for word in ["cursor", "vscode"]):
            use_cases.append("IDE assistance")
        if any(word in content_lower for word in ["code", "programming", "development"]):
            use_cases.append("Code development")
        if any(word in content_lower for word in ["chat", "conversation", "talk"]):
            use_cases.append("Conversational AI")
        if any(word in content_lower for word in ["analyze", "review", "explain"]):
            use_cases.append("Code analysis")
        if any(word in content_lower for word in ["creative", "design", "innovative"]):
            use_cases.append("Creative work")
        
        return use_cases or ["General AI assistance"]
    
    def get_prompt_by_name(self, name: str) -> Optional[AgentPrompt]:
        """Get a specific prompt by name"""
        return self.prompts.get(name)
    
    def search_prompts(self, query: str) -> List[AgentPrompt]:
        """Search prompts - ADHD-friendly fuzzy matching"""
        query_lower = query.lower()
        results = []
        
        # Exact matches first
        for name, prompt in self.prompts.items():
            if query_lower in name.lower():
                results.append(prompt)
        
        # Then content matches
        for name, prompt in self.prompts.items():
            if prompt not in results and query_lower in prompt.content.lower()[:500]:
                results.append(prompt)
        
        return results
    
    def get_quick_access(self, pattern: str) -> List[AgentPrompt]:
        """Get prompts using Nathan's quick access patterns"""
        if pattern in self.quick_access:
            prompt_names = []
            for category in self.quick_access[pattern]:
                if category in self.categories:
                    prompt_names.extend(self.categories[category])
            
            return [self.prompts[name] for name in prompt_names if name in self.prompts]
        return []
    
    def get_category_prompts(self, category: str) -> List[AgentPrompt]:
        """Get all prompts in a category"""
        if category in self.categories:
            return [self.prompts[name] for name in self.categories[category]]
        return []
    
    def get_adhd_friendly_summary(self) -> Dict[str, Any]:
        """Get a brain-friendly summary of all available prompts"""
        return {
            "total_prompts": len(self.prompts),
            "categories": {cat: len(prompts) for cat, prompts in self.categories.items()},
            "quick_access_patterns": list(self.quick_access.keys()),
            "popular_prompts": [
                "cursor_agent_prompt", "devin_ai_prompt", "lovable_agent_prompt",
                "perplexity_prompt", "bolt_prompt", "same_dev_prompt"
            ],
            "brain_friendly_tip": "Use quick patterns: 'dev', 'chat', 'code', 'creative', 'tools'"
        }
    
    def export_for_mcp(self) -> Dict[str, Any]:
        """Export prompts in MCP-compatible format"""
        mcp_prompts = {}
        
        for name, prompt in self.prompts.items():
            mcp_prompts[name] = {
                "name": prompt.name,
                "category": prompt.category,
                "content": prompt.content,
                "tools": prompt.tools,
                "description": prompt.description,
                "use_cases": prompt.use_cases,
                "quick_access": [pattern for pattern, prompts in self.quick_access.items() 
                               if any(cat in prompt.name for cat in prompts)]
            }
        
        return mcp_prompts

# Global instance for MCP integration
agent_prompt_loader = AgentPromptLoader()

def get_agent_prompt_loader():
    """Get the global agent prompt loader instance"""
    return agent_prompt_loader

if __name__ == "__main__":
    # Test the loader
    loader = AgentPromptLoader()
    summary = loader.get_adhd_friendly_summary()
    print(f"🧠 ADHD-Friendly Agent Prompt System:")
    print(f"📊 {summary}")
    
    # Test quick access
    dev_prompts = loader.get_quick_access("dev")
    print(f"\n🔥 'dev' quick access found {len(dev_prompts)} prompts")
    
    # Test search
    cursor_prompts = loader.search_prompts("cursor")
    print(f"🔍 'cursor' search found {len(cursor_prompts)} prompts")