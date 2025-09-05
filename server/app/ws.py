

# from fastapi import WebSocket, WebSocketDisconnect, Depends
# from app import database
# from app.auth import decode_token
# from app.users import get_current_user
# from bson import ObjectId
# import datetime
# import json

# users_col = database.get_collection("users")
# msgs_col = database.get_collection("messages")

# class ConnectionManager:
#     def __init__(self):
#         self.active_connections: dict[str, WebSocket] = {}

#     async def connect(self, user_id: str, websocket: WebSocket):
#         await websocket.accept()
#         self.active_connections[user_id] = websocket
#         # update user online status
#         await users_col.update_one(
#             {"_id": ObjectId(user_id)}, {"$set": {"is_online": True}}
#         )
#         await self.broadcast_presence(user_id, True)

#     def disconnect(self, user_id: str):
#         if user_id in self.active_connections:
#             del self.active_connections[user_id]

#     async def broadcast_presence(self, user_id: str, online: bool):
#         event = {
#             "type": "presence",
#             "user_id": user_id,
#             "online": online,
#             "last_seen": datetime.datetime.utcnow().isoformat()
#         }
#         for ws in self.active_connections.values():
#             await ws.send_json(event)

#     async def send_personal(self, user_id: str, data: dict):
#         ws = self.active_connections.get(user_id)
#         if ws:
#             await ws.send_json(data)


# manager = ConnectionManager()


# async def websocket_endpoint(websocket: WebSocket, token: str):
#     payload = decode_token(token)
#     if not payload:
#         await websocket.close(code=1008)
#         return
#     user_id = payload.get("sub")
#     await manager.connect(user_id, websocket)

#     try:
#         while True:
#             data_str = await websocket.receive_text()
#             data = json.loads(data_str)
#             if data["type"] == "message":
#                 # store message in DB
#                 chat_id = "_".join(sorted([user_id, data["to"]]))
#                 msg_doc = {
#                     "chat_id": chat_id,
#                     "sender": user_id,
#                     "receiver": data["to"],
#                     "content": data["content"],
#                     "timestamp": datetime.datetime.utcnow(),
#                     "read": False,
#                 }
#                 res = await msgs_col.insert_one(msg_doc)
#                 msg_doc["id"] = str(res.inserted_id)
#                 msg_doc["type"] = "message"

#                 # send message to both sender & receiver
#                 await manager.send_personal(user_id, msg_doc)
#                 await manager.send_personal(data["to"], msg_doc)

#     except WebSocketDisconnect:
#         manager.disconnect(user_id)
#         await users_col.update_one(
#             {"_id": ObjectId(user_id)},
#             {"$set": {"is_online": False, "last_seen": datetime.datetime.utcnow()}}
#         )
#         await manager.broadcast_presence(user_id, False)


from fastapi import WebSocket, WebSocketDisconnect
from app import database
from app.auth import decode_token
from bson import ObjectId
import datetime
import json

users_col = database.get_collection("users")
msgs_col = database.get_collection("messages")


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket

        # mark user online
        await users_col.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"is_online": True}}
        )

        # broadcast presence safely
        await self.broadcast_presence(user_id, True)

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def broadcast_presence(self, user_id: str, online: bool):
        event = {
            "type": "presence",
            "user_id": user_id,
            "online": online,
            "last_seen": datetime.datetime.utcnow().isoformat()
        }
        # copy list to avoid runtime dict change
        for uid, ws in list(self.active_connections.items()):
            try:
                await ws.send_json(event)
            except Exception:
                # remove dead websocket
                self.disconnect(uid)

    async def send_personal(self, user_id: str, data: dict):
        ws = self.active_connections.get(user_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception:
                self.disconnect(user_id)


manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, token: str):
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=1008)
        return

    user_id = payload.get("sub")
    await manager.connect(user_id, websocket)

    try:
        while True:
            data_str = await websocket.receive_text()
            data = json.loads(data_str)

            if data.get("type") == "message":
                chat_id = "_".join(sorted([user_id, data["to"]]))
                msg_doc = {
                    "chat_id": chat_id,
                    "sender": user_id,
                    "receiver": data["to"],
                    "content": data["content"],
                    "timestamp": datetime.datetime.utcnow(),
                    "read": False,
                }

                res = await msgs_col.insert_one(msg_doc)
                msg_doc["id"] = str(res.inserted_id)
                msg_doc["type"] = "message"

                # send to both sender & receiver safely
                await manager.send_personal(user_id, msg_doc)
                await manager.send_personal(data["to"], msg_doc)

    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await users_col.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"is_online": False, "last_seen": datetime.datetime.utcnow()}}
        )
        await manager.broadcast_presence(user_id, False)
