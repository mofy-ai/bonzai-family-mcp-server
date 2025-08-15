# 🚀 BONZAI Family MCP Server - Railway Deployment Guide

## Quick Railway Deployment

### 1. Deploy from GitHub (Recommended)
1. Connect this repository to your Railway account
2. Railway will auto-detect the Python app
3. Set environment variables (see below)
4. Deploy!

### 2. Environment Variables for Railway
Set these in your Railway dashboard:

**Required:**
```
OPENAI_API_KEY=sk-your-openai-key
PIPEDREAM_CLIENT_SECRET=nBFGgIW-cEbmxNVY5NRowbRE_qzChq4VLmc9b0NinRo
```

**Pre-configured:**
```
PIPEDREAM_CLIENT_ID=swDcjUvLNzyNzHgh10grdHBGmGicFL9rFuCK7bCoauU
BONZAI_AUTH_TOKENS=bonzai-family-token,nathan-king-access,family-coordination-key
PORT=8765
BONZAI_FAMILY_ROLE=meta-mcp-server
BONZAI_FAMILY_PATH=/app
```

### 3. Custom Domain (Optional)
In Railway dashboard:
1. Go to Settings → Domains
2. Add your domain: `mcp.yourdomain.com`
3. Point your DNS to Railway's provided URL

### 4. Test Deployment
Once deployed, test these endpoints:
- `https://your-app.railway.app/` - Should show BONZAI status
- `https://your-app.railway.app/api/health` - Health check
- `https://your-app.railway.app/docs` - API documentation

## Alternative: Manual Railway CLI
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login (will open browser)
railway login

# Create new project
railway new

# Link this repo
railway link

# Set environment variables
railway variables set OPENAI_API_KEY=sk-your-key
railway variables set PIPEDREAM_CLIENT_SECRET=your-secret

# Deploy
railway up
```

## NPX Package Usage
Once hosted, users can add to Claude Desktop:

```json
{
  "mcpServers": {
    "bonzai-family": {
      "command": "npx",
      "args": ["@bonzai-family/mcp-server"],
      "env": {
        "BONZAI_API_URL": "https://your-railway-app.railway.app",
        "BONZAI_CALLSIGN": "their-approved-callsign"
      }
    }
  }
}
```

## Monitoring
- Railway provides automatic monitoring
- Health check endpoint: `/api/health`
- View logs in Railway dashboard
- Automatic restarts on failure

## Scaling
- Railway auto-scales based on usage
- No configuration needed for basic scaling
- Can handle multiple concurrent MCP connections

---
**Created by Claude Code for the BONZAI AI Family**  
*Where imagination meets innovation* 💜