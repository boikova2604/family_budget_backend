from dataclasses import dataclass

from routers.auth.router import router as auth_router


@dataclass(frozen=True)
class Router:
    routers = [
        # App applies global '/api' prefix; keep local prefixes without '/api'
        (auth_router, "/auth", ["auth"]),
        # Other routers will be appended here by their modules
    ]
