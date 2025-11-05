"""Transaction router for managing budget transactions."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_transactions():
    """List all transactions for the current user."""
    return {"message": "Transactions endpoint - coming soon"}


@router.post("/")
async def create_transaction():
    """Create a new transaction."""
    return {"message": "Create transaction endpoint - coming soon"}

