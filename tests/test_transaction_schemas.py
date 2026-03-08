"""Tests for Transaction schemas."""

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from routers.transaction.schemas import (
    TransactionCreate,
    TransactionFilter,
    TransactionListResponse,
    TransactionResponse,
    TransactionSummaryResponse,
    TransactionUpdate,
)


class TestTransactionCreate:
    """Test cases for TransactionCreate schema."""

    def test_valid_create(self):
        cat_id = uuid4()
        data = TransactionCreate(
            amount=Decimal("100.50"),
            category_id=str(cat_id),
            description="Groceries",
        )
        assert data.amount == Decimal("100.50")
        assert data.category_id == str(cat_id)
        assert data.description == "Groceries"
        assert data.transaction_date is None

    def test_create_with_date(self):
        now = datetime.now(UTC)
        data = TransactionCreate(
            amount=Decimal("50.00"),
            category_id=str(uuid4()),
            transaction_date=now,
        )
        assert data.transaction_date == now

    def test_create_accepts_category_name(self):
        """category_id accepts category name (string) as well as UUID."""
        data = TransactionCreate(
            amount=Decimal("100.00"),
            category_id="Зарплата",
        )
        assert data.category_id == "Зарплата"

    def test_create_zero_amount_fails(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=Decimal("0"), category_id=str(uuid4())
            )

    def test_create_negative_amount_fails(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=Decimal("-10.00"), category_id=str(uuid4())
            )

    def test_create_missing_amount_fails(self):
        with pytest.raises(ValidationError):
            TransactionCreate(category_id=str(uuid4()))

    def test_create_missing_category_fails(self):
        with pytest.raises(ValidationError):
            TransactionCreate(amount=Decimal("10.00"))

    def test_create_amount_from_string(self):
        """amount accepts string and coerces to Decimal."""
        data = TransactionCreate(
            amount="150.50",
            category_id=str(uuid4()),
        )
        assert data.amount == Decimal("150.50")


class TestTransactionUpdate:
    """Test cases for TransactionUpdate schema."""

    def test_update_amount_only(self):
        data = TransactionUpdate(amount=Decimal("200.00"))
        assert data.amount == Decimal("200.00")
        assert data.description is None
        assert data.category_id is None

    def test_update_empty_body(self):
        data = TransactionUpdate()
        assert data.amount is None
        assert data.description is None

    def test_update_negative_amount_fails(self):
        with pytest.raises(ValidationError):
            TransactionUpdate(amount=Decimal("-5.00"))


class TestTransactionFilter:
    """Test cases for TransactionFilter schema."""

    def test_defaults(self):
        data = TransactionFilter()
        assert data.limit == 100
        assert data.offset == 0
        assert data.category_id is None
        assert data.start_date is None
        assert data.end_date is None

    def test_custom_values(self):
        cat_id = uuid4()
        start = datetime(2025, 1, 1, tzinfo=UTC)
        end = datetime(2025, 12, 31, tzinfo=UTC)
        data = TransactionFilter(
            category_id=cat_id,
            start_date=start,
            end_date=end,
            min_amount=Decimal("10.00"),
            max_amount=Decimal("500.00"),
            limit=50,
            offset=10,
        )
        assert data.category_id == cat_id
        assert data.limit == 50
        assert data.offset == 10

    def test_limit_too_high_fails(self):
        with pytest.raises(ValidationError):
            TransactionFilter(limit=1001)

    def test_limit_zero_fails(self):
        with pytest.raises(ValidationError):
            TransactionFilter(limit=0)

    def test_negative_offset_fails(self):
        with pytest.raises(ValidationError):
            TransactionFilter(offset=-1)


class TestTransactionResponse:
    """Test cases for TransactionResponse schema."""

    def test_valid_response(self):
        tid = uuid4()
        cid = uuid4()
        uid = uuid4()
        now = datetime.now(UTC)
        data = TransactionResponse(
            id=tid,
            amount=Decimal("99.99"),
            description="Test",
            transaction_date=now,
            category_id=cid,
            user_id=uid,
        )
        assert data.id == tid
        assert data.amount == Decimal("99.99")


class TestTransactionListResponse:
    """Test cases for TransactionListResponse schema."""

    def test_empty_list(self):
        data = TransactionListResponse(transactions=[], total=0, limit=100, offset=0)
        assert data.transactions == []
        assert data.total == 0


class TestTransactionSummaryResponse:
    """Test cases for TransactionSummaryResponse schema."""

    def test_valid_summary(self):
        data = TransactionSummaryResponse(
            total_income=Decimal("1000.00"),
            total_expense=Decimal("600.00"),
            balance=Decimal("400.00"),
            period_start=None,
            period_end=None,
        )
        assert data.balance == Decimal("400.00")

    def test_summary_with_dates(self):
        start = datetime(2025, 1, 1, tzinfo=UTC)
        end = datetime(2025, 6, 30, tzinfo=UTC)
        data = TransactionSummaryResponse(
            total_income=Decimal("0"),
            total_expense=Decimal("0"),
            balance=Decimal("0"),
            period_start=start,
            period_end=end,
        )
        assert data.period_start == start
        assert data.period_end == end
