from pydantic import BaseModel, EmailStr
from typing import Optional
from pydantic_config import default_config

class SingUp(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = None
    second_name: Optional[str] = None

    model_config = default_config


class SingUpResponse(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    second_name: Optional[str] = None
    access_token: str
    refresh_token: str

    model_config = default_config 

