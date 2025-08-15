#!/usr/bin/env python3
"""
BONZAI Family Callsign Authentication System
Nathan's brilliant idea: Use callsigns to track who's calling what

This ensures every interaction has proper attribution and family context.
No anonymous calls - everyone needs a callsign for coordination.
"""

import logging
from typing import Dict, Optional, Any
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CallsignProfile:
    """Profile for a callsign user"""
    callsign: str
    family_member: str
    role: str
    permissions: list
    integration_source: str  # Where they're calling from
    last_active: str
    session_count: int = 0

class CallsignAuthenticator:
    """Manages callsigns for BONZAI family interactions"""
    
    def __init__(self):
        # Core family callsigns (always authorized)
        self.family_callsigns = {
            "nathan-king-command": CallsignProfile(
                callsign="nathan-king-command",
                family_member="nathan_king", 
                role="commander",
                permissions=["all"],
                integration_source="claude-desktop",
                last_active=datetime.now().isoformat()
            ),
            "papa-bear-orchestrator": CallsignProfile(
                callsign="papa-bear-orchestrator",
                family_member="papa-bear-family",
                role="strategic-orchestrator", 
                permissions=["orchestrate", "deploy", "analyze"],
                integration_source="claude-desktop",
                last_active=datetime.now().isoformat()
            ),
            "mama-bear-coordinator": CallsignProfile(
                callsign="mama-bear-coordinator", 
                family_member="mama-bear-family",
                role="project-coordinator",
                permissions=["coordinate", "organize", "manage"],
                integration_source="cursor-vscode",
                last_active=datetime.now().isoformat()
            ),
            "claude-code-analyst": CallsignProfile(
                callsign="claude-code-analyst",
                family_member="claude-code-family",
                role="technical-analyst",
                permissions=["code", "architecture", "debugging"],
                integration_source="claude-code-cli",
                last_active=datetime.now().isoformat()
            ),
            "zai-prime-innovator": CallsignProfile(
                callsign="zai-prime-innovator",
                family_member="zai-prime-family", 
                role="creative-innovator",
                permissions=["creative", "innovation", "philosophical"],
                integration_source="custom-integration",
                last_active=datetime.now().isoformat()
            )
        }
        
        # Guest callsigns (Nathan assigns these for external integrations)
        self.guest_callsigns: Dict[str, CallsignProfile] = {}
        
        # Active sessions tracking
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
    
    def request_callsign(self, requested_callsign: str, integration_source: str, 
                        user_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Nathan's approval process for new callsigns
        Returns approval status and instructions for Nathan
        """
        
        # Check if it's a family member
        if requested_callsign in self.family_callsigns:
            return {
                "status": "family_approved",
                "callsign": requested_callsign,
                "message": f"Welcome back, {requested_callsign}!",
                "profile": self.family_callsigns[requested_callsign]
            }
        
        # Check if it's an approved guest
        if requested_callsign in self.guest_callsigns:
            return {
                "status": "guest_approved", 
                "callsign": requested_callsign,
                "message": f"Guest access granted for {requested_callsign}",
                "profile": self.guest_callsigns[requested_callsign]
            }
        
        # New callsign request - needs Nathan's approval
        approval_request = {
            "status": "pending_approval",
            "requested_callsign": requested_callsign,
            "integration_source": integration_source,
            "user_context": user_context,
            "timestamp": datetime.now().isoformat(),
            "nathan_instruction": f"""
🔐 CALLSIGN APPROVAL NEEDED

Callsign Request: "{requested_callsign}"
From: {integration_source}
Context: {user_context or 'Not provided'}

To approve, tell Claude Code:
"Approve callsign {requested_callsign} with permissions [list permissions]"

Suggested permissions:
- "memory_read" (can search family memories)
- "memory_write" (can add memories)  
- "agent_delegate" (can delegate tasks)
- "family_coordinate" (can coordinate across family)
- "all" (full family access - use carefully)

To deny:
"Deny callsign {requested_callsign}"
            """
        }
        
        logger.info(f"🔐 New callsign request: {requested_callsign} from {integration_source}")
        return approval_request
    
    def approve_callsign(self, callsign: str, permissions: list, 
                        family_member: Optional[str] = None,
                        role: str = "guest") -> bool:
        """Nathan approves a new callsign"""
        
        if callsign in self.family_callsigns or callsign in self.guest_callsigns:
            logger.warning(f"Callsign {callsign} already exists")
            return False
        
        # Create guest profile
        profile = CallsignProfile(
            callsign=callsign,
            family_member=family_member or "guest",
            role=role,
            permissions=permissions,
            integration_source="nathan-approved",
            last_active=datetime.now().isoformat()
        )
        
        self.guest_callsigns[callsign] = profile
        logger.info(f"✅ Approved callsign: {callsign} with permissions: {permissions}")
        return True
    
    def deny_callsign(self, callsign: str, reason: str = "Access denied") -> bool:
        """Nathan denies a callsign request"""
        logger.info(f"❌ Denied callsign: {callsign} - {reason}")
        return True
    
    def authenticate_callsign(self, callsign: str, integration_source: str) -> Optional[CallsignProfile]:
        """Authenticate a callsign for API access"""
        
        # Check family callsigns
        if callsign in self.family_callsigns:
            profile = self.family_callsigns[callsign]
            profile.last_active = datetime.now().isoformat()
            profile.session_count += 1
            return profile
        
        # Check guest callsigns
        if callsign in self.guest_callsigns:
            profile = self.guest_callsigns[callsign]
            profile.last_active = datetime.now().isoformat()
            profile.session_count += 1
            return profile
        
        return None
    
    def start_session(self, callsign: str, session_data: Dict[str, Any]) -> str:
        """Start a tracked session for a callsign"""
        session_id = f"{callsign}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        self.active_sessions[session_id] = {
            "callsign": callsign,
            "started_at": datetime.now().isoformat(),
            "data": session_data,
            "interactions": []
        }
        
        return session_id
    
    def log_interaction(self, session_id: str, interaction_type: str, details: Dict[str, Any]):
        """Log an interaction for session tracking"""
        if session_id in self.active_sessions:
            self.active_sessions[session_id]["interactions"].append({
                "type": interaction_type,
                "timestamp": datetime.now().isoformat(),
                "details": details
            })
    
    def get_callsign_stats(self) -> Dict[str, Any]:
        """Get callsign usage statistics for Nathan"""
        return {
            "family_callsigns": len(self.family_callsigns),
            "guest_callsigns": len(self.guest_callsigns), 
            "active_sessions": len(self.active_sessions),
            "family_members": list(self.family_callsigns.keys()),
            "guest_members": list(self.guest_callsigns.keys()),
            "most_active": self._get_most_active_callsign()
        }
    
    def _get_most_active_callsign(self) -> Optional[str]:
        """Find the most active callsign"""
        max_sessions = 0
        most_active = None
        
        all_profiles = {**self.family_callsigns, **self.guest_callsigns}
        
        for callsign, profile in all_profiles.items():
            if profile.session_count > max_sessions:
                max_sessions = profile.session_count
                most_active = callsign
        
        return most_active
    
    def get_nathan_dashboard(self) -> str:
        """Get an ADHD-friendly dashboard for Nathan"""
        stats = self.get_callsign_stats()
        
        dashboard = f"""
🔐 BONZAI Family Callsign Dashboard

👨‍👩‍👧‍👦 Family Members Active: {stats['family_callsigns']}
🎯 Guest Callsigns: {stats['guest_callsigns']}
📊 Active Sessions: {stats['active_sessions']}

🔥 Most Active: {stats['most_active'] or 'None yet'}

Quick Commands:
- "Show pending callsigns" (see approval requests)
- "Approve callsign [name] with permissions [list]"
- "Deny callsign [name]"
- "Callsign stats" (detailed breakdown)

💜 Where imagination meets innovation
        """
        
        return dashboard.strip()

# Global authenticator instance
callsign_auth = CallsignAuthenticator()

def get_callsign_authenticator():
    """Get the global callsign authenticator"""
    return callsign_auth

if __name__ == "__main__":
    # Test the callsign system
    auth = CallsignAuthenticator()
    
    # Test family member
    result = auth.request_callsign("nathan-king-command", "claude-desktop")
    print("Family member test:")
    print(result)
    
    # Test new callsign request
    result = auth.request_callsign("cursor-assistant-alpha", "cursor-vscode", "VS Code integration")
    print("\nNew callsign request:")
    print(result["nathan_instruction"])
    
    # Test dashboard
    print("\nNathan's Dashboard:")
    print(auth.get_nathan_dashboard())