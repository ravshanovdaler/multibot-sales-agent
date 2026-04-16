from pydantic import BaseModel, ConfigDict
from typing import Optional, List

class UserBase(BaseModel):
    username: str
    company_name: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    username: Optional[str] = None
    company_name: Optional[str] = None
    password: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class BotBase(BaseModel):
    token: str
    name: str

class BotCreate(BotBase):
    pass

class BotResponse(BotBase):
    id: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

class BotUpdate(BaseModel):
    token: Optional[str] = None
    name: Optional[str] = None
    is_active: Optional[bool] = None

class DocumentResponse(BaseModel):
    id: int
    filename: str
    model_config = ConfigDict(from_attributes=True)

class DocumentList(BaseModel):
    documents: List[DocumentResponse]

class KnowledgeBase(BaseModel):
    title: str
    content: str

class KnowledgeCreate(KnowledgeBase):
    pass

class KnowledgeUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class KnowledgeResponse(KnowledgeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
