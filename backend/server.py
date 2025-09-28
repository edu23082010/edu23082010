from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
from mcstatus import JavaServer
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Minecraft server config
MINECRAFT_SERVER_HOST = "sd-br1.blazebr.com"
MINECRAFT_SERVER_PORT = 26681

# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

class MinecraftServerStatus(BaseModel):
    online: bool
    players_online: int
    max_players: int
    ping: Optional[float] = None
    motd: Optional[str] = None
    version: Optional[str] = None
    error_message: Optional[str] = None

# Minecraft server status endpoint
@api_router.get("/server-status", response_model=MinecraftServerStatus)
async def get_minecraft_server_status():
    try:
        # Create server instance
        server = JavaServer(MINECRAFT_SERVER_HOST, MINECRAFT_SERVER_PORT)
        
        # Get server status with timeout
        status = await asyncio.wait_for(
            asyncio.to_thread(server.status), 
            timeout=10.0
        )
        
        # Get ping
        ping = None
        try:
            ping = await asyncio.wait_for(
                asyncio.to_thread(server.ping),
                timeout=5.0
            )
        except:
            pass
            
        return MinecraftServerStatus(
            online=True,
            players_online=status.players.online,
            max_players=status.players.max,
            ping=ping,
            motd=status.description if hasattr(status, 'description') else None,
            version=status.version.name if hasattr(status, 'version') else None
        )
        
    except asyncio.TimeoutError:
        return MinecraftServerStatus(
            online=False,
            players_online=0,
            max_players=0,
            error_message="Timeout connecting to server"
        )
    except Exception as e:
        logger.error(f"Error checking server status: {str(e)}")
        return MinecraftServerStatus(
            online=False,
            players_online=0,
            max_players=0,
            error_message=f"Server offline or unreachable"
        )

# Basic routes
@api_router.get("/")
async def root():
    return {"message": "Nite Minecraft Server Status API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
