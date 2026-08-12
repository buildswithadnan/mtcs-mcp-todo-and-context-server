"""
FastAPI application entry point.
Mounts the MCP server and provides health endpoint.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from server import mcp
import uvicorn

# Create MCP ASGI app with path="/" since we'll mount at /mcp
mcp_app = mcp.http_app(path="/")

# Initialize FastAPI app with MCP lifespan (required for session management)
app = FastAPI(
    title="MCP Todo & Context Server",
    description="A lightweight backend service for managing per-project todos and context notes via MCP",
    version="1.0.0",
    lifespan=mcp_app.lifespan
)

# Mount MCP server at /mcp endpoint
app.mount("/mcp", mcp_app)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return JSONResponse({
        "status": "healthy",
        "service": "MCP Todo & Context Server",
        "version": "1.0.0"
    })


@app.get("/")
async def root():
    """Root endpoint with service information."""
    return JSONResponse({
        "service": "MCP Todo & Context Server",
        "version": "1.0.0",
        "endpoints": {
            "mcp": "/mcp - MCP protocol endpoint",
            "health": "/health - Health check"
        },
        "documentation": "/docs - API documentation"
    })


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
