"""Category router for managing budget categories."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_categories():
    """List all categories for the current user."""
    return {"message": "Categories endpoint - coming soon"}


@router.post("/")
async def create_category():
    """Create a new category."""
    return {"message": "Create category endpoint - coming soon"}

