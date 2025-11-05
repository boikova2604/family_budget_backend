from fastapi import Response

from config import cookie_cfg


def set_access_cookie(
    response: Response, token: str, max_age: int | None = None
) -> None:
    response.set_cookie(
        key=cookie_cfg.access_cookie_name,
        value=token,
        httponly=True,
        secure=cookie_cfg.secure,
        samesite=cookie_cfg.samesite_access,
        path=cookie_cfg.access_path,
        domain=cookie_cfg.domain,
        max_age=max_age,
    )


def set_refresh_cookie(
    response: Response, token: str, max_age: int | None = None
) -> None:
    response.set_cookie(
        key=cookie_cfg.refresh_cookie_name,
        value=token,
        httponly=True,
        secure=cookie_cfg.secure,
        samesite=cookie_cfg.samesite_refresh,
        path=cookie_cfg.refresh_path,
        domain=cookie_cfg.domain,
        max_age=max_age,
    )


def clear_access_cookie(response: Response) -> None:
    response.delete_cookie(
        key=cookie_cfg.access_cookie_name,
        path=cookie_cfg.access_path,
        domain=cookie_cfg.domain,
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=cookie_cfg.refresh_cookie_name,
        path=cookie_cfg.refresh_path,
        domain=cookie_cfg.domain,
    )
