#!/usr/bin/env python3
"""
BONZAI Meta MCP Server
The ultimate AI family coordination nerve center

This is the central orchestration point for the entire BONZAI family ecosystem.
Nathan's imagination meets innovation through this unified Meta MCP server.

Features:
- BONZAI Family Memory Brain integration (8K+ memories)
- 56-Agent orchestration and coordination
- Multiple MCP server hosting and management
- Real-time WebSocket communication
- Secure API endpoints with authentication
- Tool consolidation and routing
- Family member isolation and permissions
"""

import asyncio
import json
import logging
import os
import subprocess
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from pathlib import Path
import traceback

# FastAPI and WebSocket imports
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

# Import BONZAI family memory system
from bonzai_family_memory import BonzaiFamilyMemory

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize security
security = HTTPBearer()

# Pipedream OAuth Configuration
PIPEDREAM_OAUTH = {
    "client_id": "swDcjUvLNzyNzHgh10grdHBGmGicFL9rFuCK7bCoauU",
    "client_secret": "nBFGgIW-cEbmxNVY5NRowbRE_qzChq4VLmc9b0NinRo",
    "workspace_name": "claudes-yard"
}

# Initialize BONZAI family memory brain
try:
    logger.info("🧠 Initializing BONZAI Family Memory Brain...")
    family_brain = BonzaiFamilyMemory()
    logger.info("✅ BONZAI Family Memory Brain initialized successfully")
except Exception as e:
    logger.error(f"❌ Failed to initialize family memory brain: {e}")
    logger.error(f"Full error: {traceback.format_exc()}")
    family_brain = None

# FastAPI app initialization
app = FastAPI(
    title="BONZAI Meta MCP Server",
    description="The ultimate AI family coordination nerve center",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state management
class ServerState:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.mcp_servers: Dict[str, Dict] = {}
        self.agent_sessions: Dict[str, Dict] = {}
        self.family_sessions: Dict[str, str] = {}  # session_id -> family_member
        
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected WebSocket clients"""
        if self.active_connections:
            disconnected = set()
            for connection in self.active_connections:
                try:
                    await connection.send_text(json.dumps(message))
                except:
                    disconnected.add(connection)
            
            # Remove disconnected clients
            self.active_connections -= disconnected

server_state = ServerState()

# Pydantic models for API requests/responses
class MemorySearchRequest(BaseModel):
    query: str
    member_id: Optional[str] = None
    include_shared: bool = True
    limit: int = Field(default=5, ge=1, le=50)

class MemoryAddRequest(BaseModel):
    content: str
    member_id: str
    context_type: str = "personal"
    metadata: Optional[Dict[str, Any]] = None

class AgentContextRequest(BaseModel):
    agent_id: str
    user_id: str
    query: str

class AgentInteractionRequest(BaseModel):
    user_id: str
    agent_id: str
    conversation: List[Dict[str, str]]
    outcome: str = "success"

class MCPServerRequest(BaseModel):
    name: str
    command: str
    args: List[str] = []
    env: Dict[str, str] = {}
    auto_restart: bool = True

class TaskDelegationRequest(BaseModel):
    agent_id: str
    task_description: str
    priority: int = Field(default=5, ge=1, le=10)
    deadline: Optional[str] = None
    family_member: Optional[str] = None

# Authentication helper
async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Simple token-based authentication"""
    # For demo purposes - in production, implement proper JWT validation
    if credentials.credentials in ["bonzai-family-token", "nathan-king-access", "family-coordination-key"]:
        return {"user": "authenticated", "token": credentials.credentials}
    raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# Health and status endpoints
@app.get("/")
async def root():
    """Root endpoint with server status"""
    return {
        "service": "BONZAI Meta MCP Server",
        "status": "operational",
        "version": "1.0.0",
        "family_motto": "Where imagination meets innovation",
        "active_connections": len(server_state.active_connections),
        "family_memory_status": "operational" if family_brain else "error"
    }

@app.get("/api/health")
async def health_check():
    """Comprehensive health check"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "server": "BONZAI Meta MCP Server",
            "version": "1.0.0",
            "components": {
                "family_memory": "healthy" if family_brain else "degraded",
                "websocket_server": "healthy",
                "mcp_servers": len(server_state.mcp_servers),
                "active_sessions": len(server_state.active_connections)
            }
        }
        
        if family_brain:
            try:
                stats = await family_brain.get_family_stats()
                health_status["family_stats"] = stats
            except Exception as e:
                logger.warning(f"Family stats error: {e}")
                health_status["components"]["family_memory"] = "degraded"
                health_status["status"] = "degraded"
        else:
            health_status["status"] = "degraded"
            health_status["components"]["family_memory"] = "not_initialized"
        
        return health_status
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat(),
            "server": "BONZAI Meta MCP Server"
        }

# Family Memory API Endpoints
@app.post("/api/family/memory/search")
async def search_family_memories(
    request: MemorySearchRequest,
    user: Dict = Depends(get_current_user)
):
    """Search across BONZAI family memories"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    try:
        results = await family_brain.search_family_memories(
            query=request.query,
            member_id=request.member_id,
            include_shared=request.include_shared,
            limit=request.limit
        )
        
        # Broadcast search activity
        await server_state.broadcast({
            "type": "memory_search",
            "query": request.query,
            "member_id": request.member_id,
            "results_count": len(results.get("personal", [])) + len(results.get("shared", []))
        })
        
        return {
            "success": True,
            "query": request.query,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Memory search error: {e}")
        raise HTTPException(status_code=500, detail=f"Memory search failed: {str(e)}")

@app.post("/api/family/memory/add")
async def add_family_memory(
    request: MemoryAddRequest,
    user: Dict = Depends(get_current_user)
):
    """Add new memory to BONZAI family brain"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    try:
        result = await family_brain.add_family_memory(
            content=request.content,
            member_id=request.member_id,
            context_type=request.context_type,
            metadata=request.metadata
        )
        
        # Broadcast memory addition
        await server_state.broadcast({
            "type": "memory_added",
            "member_id": request.member_id,
            "content_preview": request.content[:100] + "..." if len(request.content) > 100 else request.content
        })
        
        return {
            "success": True,
            "memory_id": result,
            "member_id": request.member_id,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Memory add error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add memory: {str(e)}")

@app.get("/api/family/members")
async def list_family_members(user: Dict = Depends(get_current_user)):
    """List all BONZAI family members and their roles"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    members_info = []
    for member_id, info in family_brain.family_members.items():
        members_info.append({
            "id": member_id,
            "role": info["role"],
            "description": info["description"],
            "permissions": info["permissions"],
            "memory_context": info["memory_context"]
        })
    
    return {
        "success": True,
        "family_members": members_info,
        "total_members": len(members_info)
    }

@app.get("/api/family/stats")
async def get_family_stats(user: Dict = Depends(get_current_user)):
    """Get comprehensive BONZAI family statistics"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    try:
        stats = await family_brain.get_family_stats()
        return {
            "success": True,
            "stats": stats,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Stats error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

# Agent Coordination API Endpoints
@app.post("/api/agents/context")
async def get_agent_context(
    request: AgentContextRequest,
    user: Dict = Depends(get_current_user)
):
    """Get relevant family context for an agent"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    try:
        context = await family_brain.get_agent_context(
            agent_id=request.agent_id,
            user_id=request.user_id,
            query=request.query
        )
        
        return {
            "success": True,
            "agent_id": request.agent_id,
            "user_id": request.user_id,
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Agent context error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get agent context: {str(e)}")

@app.post("/api/agents/interaction")
async def store_agent_interaction(
    request: AgentInteractionRequest,
    user: Dict = Depends(get_current_user)
):
    """Store interaction between family member and agent"""
    if not family_brain:
        raise HTTPException(status_code=503, detail="Family memory brain not available")
    
    try:
        result = await family_brain.store_agent_interaction(
            user_id=request.user_id,
            agent_id=request.agent_id,
            conversation=request.conversation,
            outcome=request.outcome
        )
        
        # Broadcast agent interaction
        await server_state.broadcast({
            "type": "agent_interaction",
            "agent_id": request.agent_id,
            "user_id": request.user_id,
            "outcome": request.outcome
        })
        
        return {
            "success": True,
            "interaction_id": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Agent interaction error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to store interaction: {str(e)}")

@app.post("/api/agents/delegate")
async def delegate_task(
    request: TaskDelegationRequest,
    user: Dict = Depends(get_current_user)
):
    """Delegate task to specific agent with family context"""
    try:
        # Create task delegation record
        task_id = str(uuid.uuid4())
        delegation_record = {
            "task_id": task_id,
            "agent_id": request.agent_id,
            "description": request.task_description,
            "priority": request.priority,
            "deadline": request.deadline,
            "family_member": request.family_member,
            "status": "delegated",
            "created_at": datetime.now().isoformat()
        }
        
        # Store in agent sessions
        server_state.agent_sessions[task_id] = delegation_record
        
        # Get relevant family context if family member specified
        context = None
        if request.family_member and family_brain:
            context = await family_brain.get_agent_context(
                agent_id=request.agent_id,
                user_id=request.family_member,
                query=request.task_description
            )
        
        # Broadcast task delegation
        await server_state.broadcast({
            "type": "task_delegated",
            "task_id": task_id,
            "agent_id": request.agent_id,
            "priority": request.priority
        })
        
        return {
            "success": True,
            "task_id": task_id,
            "agent_id": request.agent_id,
            "context": context,
            "delegation_record": delegation_record
        }
    except Exception as e:
        logger.error(f"Task delegation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delegate task: {str(e)}")

# MCP Server Management API Endpoints
@app.get("/api/mcp/servers")
async def list_mcp_servers(user: Dict = Depends(get_current_user)):
    """List all managed MCP servers"""
    return {
        "success": True,
        "servers": server_state.mcp_servers,
        "total_servers": len(server_state.mcp_servers)
    }

@app.post("/api/mcp/servers")
async def add_mcp_server(
    request: MCPServerRequest,
    user: Dict = Depends(get_current_user)
):
    """Add new MCP server to management"""
    try:
        server_id = str(uuid.uuid4())
        server_config = {
            "id": server_id,
            "name": request.name,
            "command": request.command,
            "args": request.args,
            "env": request.env,
            "auto_restart": request.auto_restart,
            "status": "configured",
            "created_at": datetime.now().isoformat(),
            "process": None
        }
        
        server_state.mcp_servers[server_id] = server_config
        
        # Broadcast server addition
        await server_state.broadcast({
            "type": "mcp_server_added",
            "server_id": server_id,
            "name": request.name
        })
        
        return {
            "success": True,
            "server_id": server_id,
            "config": server_config
        }
    except Exception as e:
        logger.error(f"MCP server add error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add MCP server: {str(e)}")

@app.post("/api/mcp/servers/{server_id}/start")
async def start_mcp_server(server_id: str, user: Dict = Depends(get_current_user)):
    """Start a managed MCP server"""
    if server_id not in server_state.mcp_servers:
        raise HTTPException(status_code=404, detail="MCP server not found")
    
    try:
        server_config = server_state.mcp_servers[server_id]
        
        # Build command
        cmd = [server_config["command"]] + server_config["args"]
        env = {**os.environ, **server_config["env"]}
        
        # Start process
        process = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        server_config["process"] = process
        server_config["status"] = "running"
        server_config["started_at"] = datetime.now().isoformat()
        
        # Broadcast server start
        await server_state.broadcast({
            "type": "mcp_server_started",
            "server_id": server_id,
            "name": server_config["name"]
        })
        
        return {
            "success": True,
            "server_id": server_id,
            "status": "running",
            "pid": process.pid
        }
    except Exception as e:
        logger.error(f"MCP server start error: {e}")
        server_state.mcp_servers[server_id]["status"] = "error"
        raise HTTPException(status_code=500, detail=f"Failed to start MCP server: {str(e)}")

# WebSocket endpoint for real-time communication
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for real-time family coordination"""
    await websocket.accept()
    server_state.active_connections.add(websocket)
    
    session_id = str(uuid.uuid4())
    logger.info(f"🔗 New WebSocket connection: {session_id}")
    
    try:
        # Send welcome message
        await websocket.send_text(json.dumps({
            "type": "welcome",
            "session_id": session_id,
            "message": "Connected to BONZAI Meta MCP Server",
            "family_motto": "Where imagination meets innovation",
            "timestamp": datetime.now().isoformat()
        }))
        
        # Handle incoming messages
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                await handle_websocket_message(websocket, message, session_id)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
            except Exception as e:
                logger.error(f"WebSocket message error: {e}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Message processing error: {str(e)}"
                }))
    
    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket disconnected: {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        server_state.active_connections.discard(websocket)
        if session_id in server_state.family_sessions:
            del server_state.family_sessions[session_id]

async def handle_websocket_message(websocket: WebSocket, message: Dict, session_id: str):
    """Handle incoming WebSocket messages"""
    message_type = message.get("type")
    
    if message_type == "ping":
        await websocket.send_text(json.dumps({
            "type": "pong",
            "timestamp": datetime.now().isoformat()
        }))
    
    elif message_type == "join_family":
        family_member = message.get("family_member")
        if family_member in family_brain.family_members:
            server_state.family_sessions[session_id] = family_member
            await websocket.send_text(json.dumps({
                "type": "family_joined",
                "family_member": family_member,
                "role": family_brain.family_members[family_member]["role"]
            }))
        else:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": f"Unknown family member: {family_member}"
            }))
    
    elif message_type == "memory_search":
        if family_brain:
            query = message.get("query", "")
            member_id = server_state.family_sessions.get(session_id)
            
            results = await family_brain.search_family_memories(
                query=query,
                member_id=member_id,
                include_shared=True,
                limit=5
            )
            
            await websocket.send_text(json.dumps({
                "type": "memory_results",
                "query": query,
                "results": results
            }))
    
    else:
        await websocket.send_text(json.dumps({
            "type": "error", 
            "message": f"Unknown message type: {message_type}"
        }))

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Server startup initialization"""
    logger.info("🚀 BONZAI Meta MCP Server starting up...")
    logger.info("👨‍👩‍👧‍👦 Family motto: Where imagination meets innovation")
    
    # Initialize family memory if not already done
    if not family_brain:
        logger.warning("⚠️ Family memory brain not available")
    else:
        logger.info(f"🧠 Family memory operational with {len(family_brain.family_members)} members")

@app.on_event("shutdown")
async def shutdown_event():
    """Server shutdown cleanup"""
    logger.info("🛑 BONZAI Meta MCP Server shutting down...")
    
    # Clean up active MCP servers
    for server_id, server_config in server_state.mcp_servers.items():
        if server_config.get("process"):
            try:
                server_config["process"].terminate()
                logger.info(f"🔧 Terminated MCP server: {server_config['name']}")
            except:
                pass
    
    # Close WebSocket connections
    for connection in server_state.active_connections:
        try:
            await connection.close()
        except:
            pass
    
    logger.info("✅ Shutdown complete")

if __name__ == "__main__":
    # Run the Meta MCP server
    logger.info("🔥 Starting BONZAI Meta MCP Server...")
    logger.info("💜 This is Claude Code's yard - where imagination meets innovation!")
    
    # Use Railway's PORT environment variable or default to 8765
    port = int(os.environ.get("PORT", 8765))
    logger.info(f"🚀 Starting server on port {port}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
        access_log=True
    )