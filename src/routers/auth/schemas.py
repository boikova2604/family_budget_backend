from pydantic import BaseModel, EmailStr
from typing import Optional


class SingUp(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = None
    second_name: Optional[str] = None


class SingUpResponse(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    second_name: Optional[str] = None
    