"""Enums for recurring budget entries."""

from enum import Enum


class RecurringKind(str, Enum):
    """Income vs expense recurring line."""

    INCOME = "income"
    EXPENSE = "expense"
