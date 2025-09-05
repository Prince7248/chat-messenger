# 

# app/messages.py
from fastapi import APIRouter, Depends, HTTPException


from app import database, schemas, utils
from app.users import get_current_user
from bson import ObjectId
from typing import List
import datetime

router = APIRouter(prefix="/messages", tags=["Messages"])
users_col = database.get_collection("users")
msgs_col = database.get_collection("messages")

# -------------------------
# Get all users
# -------------------------
# @router.get("/users", response_model=List[schemas.UserOut])
# async def list_users(current_user: dict = Depends(get_current_user)):
#     cursor = users_col.find({}, {"password": 0})
#     users = []
#     async for u in cursor:
#         users.append(
#             schemas.UserOut(
#                 id=str(u["_id"]),
#                 username=u["username"],
#                 is_online=u.get("is_online", False),
#                 last_seen=u.get("last_seen"),
#             )
#         )
#     return users

@router.get("/users", response_model=List[schemas.UserOut])
async def list_users(current_user: dict = Depends(get_current_user)):
    cursor = users_col.find({}, {"password": 0})
    users = []
    async for u in cursor:
        if str(u["_id"]) == str(current_user["_id"]):
            continue  # skip self user
        users.append(
            schemas.UserOut(
                id=str(u["_id"]),
                username=u["username"],
                is_online=u.get("is_online", False),
                last_seen=u.get("last_seen"),
            )
        )
    return users


# -------------------------
# Get chat with a user
# -------------------------
# @router.get("/{other_id}", response_model=List[schemas.MessageOut])
# async def get_chat(other_id: str, current_user: dict = Depends(get_current_user)):
#     cid = utils.chat_id(str(current_user["_id"]), other_id)
#     cursor = msgs_col.find({"chat_id": cid}).sort("timestamp", 1)
#     msgs = []
#     async for m in cursor:
#         msgs.append(
#             schemas.MessageOut(
#                 id=str(m["_id"]),
#                 sender=m["sender"],
#                 receiver=m["receiver"],
#                 content=m["content"],
#                 timestamp=m["timestamp"],
#                 read=m.get("read", False),
#             )
#         )
#     return msgs


@router.get("/{other_id}", response_model=List[schemas.MessageOut])
async def get_chat(other_id: str, current_user: dict = Depends(get_current_user)):
    cid = utils.chat_id(str(current_user["_id"]), other_id)
    cursor = msgs_col.find({"chat_id": cid}).sort("timestamp", 1)
    msgs = []
    async for m in cursor:
        msgs.append(
            schemas.MessageOut(
                id=str(m["_id"]),
                sender=m["sender"],
                receiver=m["receiver"],
                content=m["content"],
                timestamp=m["timestamp"],
                read=m.get("read", False),
            )
        )
    return msgs

# -------------------------
# Send message
# -------------------------
@router.post("/{other_id}", response_model=schemas.MessageOut)
async def send_message(
    other_id: str, 
    body: schemas.MessageCreate, 
    current_user: dict = Depends(get_current_user)
):
    if not ObjectId.is_valid(other_id):
        raise HTTPException(status_code=400, detail="Invalid user id")

    cid = utils.chat_id(str(current_user["_id"]), other_id)
    doc = {
        "chat_id": cid,
        "sender": str(current_user["_id"]),
        "receiver": other_id,
        "content": body.content,
        "timestamp": datetime.datetime.utcnow(),
        "read": False,
    }
    res = await msgs_col.insert_one(doc)
    return schemas.MessageOut(id=str(res.inserted_id), **doc)


# -------------------------
# Mark message as read
# -------------------------
@router.post("/{msg_id}/read")
async def mark_read(msg_id: str, current_user: dict = Depends(get_current_user)):
    await msgs_col.update_one({"_id": ObjectId(msg_id)}, {"$set": {"read": True}})
    return {"status": "ok"}


@router.get("/test_users")
async def test_users():
    all_users = []
    async for u in users_col.find():
        all_users.append(u)
    return all_users


# In your delete_message endpoint
@router.delete("/{msg_id}")
async def delete_message(msg_id: str, current_user=Depends(get_current_user)):
    try:
        obj_id = ObjectId(msg_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid message ID")

    msg = await msgs_col.find_one({"_id": obj_id})
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")

    # Use username instead of id
    if msg["sender"] != current_user["username"]:
        raise HTTPException(status_code=403, detail="Not allowed to delete this message")

    await msgs_col.delete_one({"_id": obj_id})


    return {"detail": "Message deleted successfully"}


