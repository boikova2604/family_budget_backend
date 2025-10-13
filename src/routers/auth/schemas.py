from pydantic import BaseModel, EmailStr

from pydantic_config import default_config


# Request schemas
class SingUp(BaseModel):
    email: EmailStr
    password: str
    name: str | None = None
    second_name: str | None = None

    model_config = default_config()


class SingIn(BaseModel):
    email: EmailStr
    password: str

    model_config = default_config()


class ChangePassword(BaseModel):
    old_password: str
    new_password: str

    model_config = default_config()


class ResetPasswordRequest(BaseModel):
    email: EmailStr

    model_config = default_config()


class ResetPasswordForm(BaseModel):
    token: str
    new_password: str

    model_config = default_config()


class VerifyEmail(BaseModel):
    token: str

    model_config = default_config()


class RefreshTokenRequest(BaseModel):
    refresh_token: str

    model_config = default_config()


# Response schemas
class SingUpResponse(BaseModel):
    email: EmailStr
    name: str | None = None
    second_name: str | None = None
    access_token: str
    refresh_token: str

    model_config = default_config()


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

    model_config = default_config()


class MessageResponse(BaseModel):
    message: str

    model_config = default_config()
