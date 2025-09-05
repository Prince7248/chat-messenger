from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str
    is_online: bool
    last_seen: Optional[datetime] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class MessageCreate(BaseModel):
   
    content: str

class MessageOut(BaseModel):
    id: str
    sender: str
    receiver: str
    content: str
    timestamp: datetime
    read: bool
