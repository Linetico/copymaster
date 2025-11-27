from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
class GenerateRequest(BaseModel):
    type: str
    target_audience: Optional[str] = None
    tone: Optional[str] = 'persuasivo'
    length: Optional[str] = 'curto'
    product_features: Optional[str] = None
    example_text: Optional[str] = None
class CopyOut(BaseModel):
    id: int
    user_id: int
    type: str
    prompt: Dict[str, Any]
    result: str
    created_at: Optional[str]
    class Config:
        orm_mode = True
