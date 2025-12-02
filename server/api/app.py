"""server.api.app

FastAPI application for Warden server.
Handles packet reception, alert queries, and real-time updates.
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import yaml
from pathlib import Path
import logging

# Import server components
from server.api import routes, websocket, firewall
from server.api.auth import router as auth_router

# Load configuration
config_path = Path(__file__).parent.parent / 'config' / 'server_settings.yaml'
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Initialize FastAPI app
app = FastAPI(
    title="Warden Server API",
    description="Backend API for Warden Network Security Monitoring System",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=config['api']['cors_origins'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(routes.router, prefix="/api", tags=["api"])
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(websocket.router, prefix="/ws", tags=["websocket"])
app.include_router(firewall.router, prefix="/api/firewall", tags=["firewall"])

# Setup logging
logging.basicConfig(
    level=getattr(logging, config['logging']['level']),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config['logging']['file']),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Warden Server API...")
    logger.info(f"API listening on {config['api']['host']}:{config['api']['port']}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Warden Server API...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Warden Server API",
        "version": "1.0.0",
        "status": "online"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "api": "online",
            "database": "online",
            "ai_model": "online"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host=config['api']['host'],
        port=config['api']['port'],
        reload=config['api']['debug']
    )
