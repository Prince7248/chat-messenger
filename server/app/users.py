# from fastapi import APIRouter, Depends, HTTPException
# from app import database, auth, schemas
# from fastapi import Header, HTTPException
# from bson import ObjectId
# import datetime

# router = APIRouter(prefix="/auth", tags=["Auth"])

# users_col = database.get_collection("users")

# @router.post("/register", response_model=schemas.UserOut)
# async def register(user: schemas.UserCreate):
#     exists = await users_col.find_one({"username": user.username})
#     if exists:
#         raise HTTPException(status_code=400, detail="Username already taken")

#     hashed = auth.get_password_hash(user.password)
#     doc = {
#         "username": user.username,
#         "password": hashed,
#         "is_online": False,
#         "last_seen": None,
#     }
#     res = await users_col.insert_one(doc)
#     return schemas.UserOut(
#         id=str(res.inserted_id),
#         username=user.username,
#         is_online=False,
#         last_seen=None,
#     )

# @router.post("/login", response_model=schemas.Token)
# async def login(user: schemas.UserLogin):
#     db_user = await users_col.find_one({"username": user.username})
#     if not db_user or not auth.verify_password(user.password, db_user["password"]):
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     token = auth.create_access_token({"sub": str(db_user["_id"])})
#     return schemas.Token(access_token=token)

# # async def get_current_user(token: str) -> dict:
#     payload = auth.decode_token(token)
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid token")

#     user_id = payload.get("sub")
#     user = await users_col.find_one({"_id": ObjectId(user_id)})
#     if not user:
#         raise HTTPException(status_code=401, detail="User not found")
#     return user


# async def get_current_user(authorization: str = Header(...)) -> dict:
#     """
#     Read JWT token from Authorization header: 'Bearer <token>'
#     """
#     if not authorization or not authorization.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Missing or invalid token")
    
#     token = authorization.split(" ")[1]  # Extract token after 'Bearer '
#     payload = auth.decode_token(token)
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid token")

#     user_id = payload.get("sub")
#     user = await users_col.find_one({"_id": ObjectId(user_id)})
#     if not user:
#         raise HTTPException(status_code=401, detail="User not found")
    
#     return user

# app/users.py
from fastapi import APIRouter, Header, HTTPException
from bson import ObjectId
from app import auth, database, schemas

router = APIRouter(prefix="/auth", tags=["Auth"])
users_col = database.get_collection("users")

# -------------------------
# Register
# -------------------------
@router.post("/register", response_model=schemas.UserOut)
async def register(user: schemas.UserCreate):
    exists = await users_col.find_one({"username": user.username})
    if exists:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed = auth.get_password_hash(user.password)
    doc = {
        "username": user.username,
        "password": hashed,
        "is_online": False,
        "last_seen": None,
    }
    res = await users_col.insert_one(doc)
    return schemas.UserOut(
        id=str(res.inserted_id),
        username=user.username,
        is_online=False,
        last_seen=None,
    )

# -------------------------
# Login
# -------------------------
@router.post("/login", response_model=schemas.Token)
async def login(user: schemas.UserLogin):
    db_user = await users_col.find_one({"username": user.username})
    if not db_user or not auth.verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = auth.create_access_token({"sub": str(db_user["_id"])})
    return schemas.Token(access_token=token)

# -------------------------
# Get current user (from header)
# -------------------------
async def get_current_user(authorization: str = Header(...)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    
    token = authorization.split(" ")[1]
    payload = auth.decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")
    user = await users_col.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user
