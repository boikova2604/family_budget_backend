from enum import Enum


class CategoryType(str, Enum):
    """Category type enumeration."""
    INCOME = "income"
    EXPENSE = "expense"

