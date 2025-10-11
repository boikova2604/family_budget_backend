from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from .dal import UserDAL
from .schemas import (
    ChangePassword,
    MessageResponse,
    RefreshTokenRequest,
    ResetPasswordForm,
    ResetPasswordRequest,
    SingIn,
    SingUp,
    SingUpResponse,
    TokenResponse,
    VerifyEmail,
)
from ...security.hashing import Hasher
from ...security.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    hash_token,
    verify_refresh_token,
)
from ...services.redis.rediska import redis_manager
from ...utils.logger import get_logger

logger = get_logger(__name__)


async def _sign_up(body: SingUp, session: AsyncSession) -> SingUpResponse:
    user_dal = UserDAL(session=session)
    email_exist = await user_dal.get_user_by_email(email=body.email)
    if email_exist:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Email is already exists."
        )

    user = await user_dal.create_user(
        email=body.email,
        password=Hasher().get_password_hash(body.password),
        name=body.name,
        second_name=body.second_name,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something get wrong.",
        )

    # Создаём access и refresh токены
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )

    # Сохраняем хеши токенов в Redis
    await redis_manager.aset_tokens_pipelined(
        username=str(user.id),
        access_token_hash=hash_token(access_token),
        access_ttl=int(ACCESS_TOKEN_EXPIRE_MINUTES * 60),
        refresh_token_hash=hash_token(refresh_token),
        refresh_ttl=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )

    return SingUpResponse(
        email=user.email,
        name=user.name,
        second_name=user.second_name,
        access_token=access_token,
        refresh_token=refresh_token,
    )


async def _sign_in(body: SingIn, session: AsyncSession) -> TokenResponse:
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_email(email=body.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    if not Hasher().verify_password(body.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid password."
        )

    # Создаём access и refresh токены
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )

    # Сохраняем хеши токенов в Redis
    await redis_manager.aset_tokens_pipelined(
        username=str(user.id),
        access_token_hash=hash_token(access_token),
        access_ttl=int(ACCESS_TOKEN_EXPIRE_MINUTES * 60),
        refresh_token_hash=hash_token(refresh_token),
        refresh_ttl=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )

    return TokenResponse(
        access_token=access_token, refresh_token=refresh_token, token_type="bearer"
    )


async def _refresh_token(body: RefreshTokenRequest, session: AsyncSession) -> TokenResponse:
    """Refresh access token using refresh token.
    
    Args:
        body: Request body with refresh token
        session: Database session
        
    Returns:
        TokenResponse with new access and refresh tokens
        
    Raises:
        HTTPException: If refresh token is invalid or user not found
    """
    # Проверяем refresh token
    token_data = await verify_refresh_token(body.refresh_token)
    user_id = token_data["username"]
    
    # Проверяем, что пользователь существует
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_id(user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )
    
    # Создаём новые access и refresh токены
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )
    
    # Сохраняем новые хеши токенов в Redis (старые будут перезаписаны)
    await redis_manager.aset_tokens_pipelined(
        username=str(user.id),
        access_token_hash=hash_token(access_token),
        access_ttl=int(ACCESS_TOKEN_EXPIRE_MINUTES * 60),
        refresh_token_hash=hash_token(refresh_token),
        refresh_ttl=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )
    
    logger.info(f"Tokens refreshed for user {user.id}")
    
    return TokenResponse(
        access_token=access_token, refresh_token=refresh_token, token_type="bearer"
    )


async def _verify_email(body: VerifyEmail, session: AsyncSession) -> MessageResponse:
    # Получаем email из Redis по токену верификации
    email_bytes = await redis_manager.aget(f"email_verify:{body.token}")
    if not email_bytes:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired.",
        )

    # Помечаем email как верифицированный (если в модели будет поле is_verified)
    # В текущей модели User нет поля is_verify, поэтому просто удаляем токен
    await redis_manager.adelete(f"email_verify:{body.token}")

    return MessageResponse(message="Successfully verify.")


async def _change_password(
    body: ChangePassword, user_email: str, session: AsyncSession
) -> MessageResponse:
    user_dal = UserDAL(session=session)
    user_obj = await user_dal.get_user_by_email(email=user_email)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    if not Hasher().verify_password(body.old_password, user_obj.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid old password."
        )

    await user_dal.update_user_password(
        email=user_email,
        new_password_hash=Hasher().get_password_hash(body.new_password),
    )
    return MessageResponse(message="Successfully change password.")


async def _reset_password_request(
    body: ResetPasswordRequest, session: AsyncSession
) -> MessageResponse:
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_email(email=body.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    # TODO: Implement email service
    # Здесь надо сгенерировать токен сброса и отправить на email
    # import secrets
    # reset_token = secrets.token_urlsafe(32)
    # await redis_manager.aset(f"password_reset:{reset_token}", body.email.encode(), expire=3600)
    # await EmailService().send_reset_token(user=user, token=reset_token)

    return MessageResponse(message="Reset password token sent.")


async def _reset_password(
    body: ResetPasswordForm, session: AsyncSession
) -> MessageResponse:
    # Получаем email из Redis по токену сброса пароля
    email_bytes = await redis_manager.aget(f"password_reset:{body.token}")
    if not email_bytes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Token is invalid or expired."
        )

    email = email_bytes.decode() if isinstance(email_bytes, bytes) else email_bytes

    if body.new_password == "":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Password is empty."
        )

    await UserDAL(session=session).update_user_password(
        email=email, new_password_hash=Hasher().get_password_hash(body.new_password)
    )

    # Удаляем использованный токен
    await redis_manager.adelete(f"password_reset:{body.token}")

    return MessageResponse(message="Successfully change password.")
