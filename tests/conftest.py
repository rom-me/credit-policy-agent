from decimal import Decimal

import pytest

from app.schemas import LoanApplication

BASE = {
    "monthly_income": Decimal("2000"),
    "existing_monthly_debt_payments": Decimal("200"),
    "requested_amount": Decimal("10000"),
    "term_months": 24,
    "annual_interest_rate": Decimal("0.12"),
    "employment_months": 24,
    "age": 35,
}


@pytest.fixture
def make_app():
    """Build a valid LoanApplication, overriding any fields."""

    def _make(**overrides) -> LoanApplication:
        return LoanApplication(**{**BASE, **overrides})

    return _make
