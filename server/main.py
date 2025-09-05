from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from app import users, messages, ws
import os

app = FastAPI(title="Chat Messenger")

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(messages.router)

@app.websocket("/ws")
async def websocket_route(websocket: WebSocket, token: str):
    await ws.websocket_endpoint(websocket, token)
 