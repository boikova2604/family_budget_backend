from dataclasses import dataclass

from routers.auth.router import router as auth_router
from routers.category.routers import router as category_router
from routers.deposit.router import router as deposit_router
from routers.goal.router import router as goal_router
from routers.health.router import router as health_router
from routers.loan.router import router as loan_router
from routers.recurring.router import router as recurring_router
from routers.transaction.router import router as transaction_router


@dataclass(frozen=True)
class Router:
    routers = [
        # App applies global '/api' prefix; keep local prefixes without '/api'
        (health_router, "", ["health"]),
        (auth_router, "/auth", ["auth"]),
        (category_router, "/category", ["category"]),
        (transaction_router, "/transaction", ["transaction"]),
        (loan_router, "/loan", ["loan"]),
        (deposit_router, "/deposit", ["deposit"]),
        (recurring_router, "/recurring", ["recurring"]),
        (goal_router, "/goal", ["goal"]),
    ]
