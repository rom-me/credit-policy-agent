"""Pydantic v2 models for every tool input and output.

Money is always `Decimal`, never float. Amounts are monthly unless stated otherwise.
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# Input bounds. They reject absurd values and keep Decimal arithmetic small; policy limits
# (e.g. TERM-01) are stricter and live in app/tools/check_rules.py.
MAX_MONEY = Decimal("1000000000")
MONEY_DECIMAL_PLACES = 2
RATE_DECIMAL_PLACES = 4
MAX_TERM_MONTHS = 600
MAX_EMPLOYMENT_MONTHS = 1200


class LoanApplication(_Strict):
    """A loan application. All fields are untrusted data supplied by the applicant."""

    monthly_income: Decimal = Field(
        ge=0,
        le=MAX_MONEY,
        decimal_places=MONEY_DECIMAL_PLACES,
        description="Net monthly income.",
    )
    existing_monthly_debt_payments: Decimal = Field(
        ge=0,
        le=MAX_MONEY,
        decimal_places=MONEY_DECIMAL_PLACES,
        description="Sum of monthly payments on existing debts.",
    )
    requested_amount: Decimal = Field(
        gt=0,
        le=MAX_MONEY,
        decimal_places=MONEY_DECIMAL_PLACES,
        description="Requested loan principal.",
    )
    term_months: int = Field(gt=0, le=MAX_TERM_MONTHS, description="Loan term in months.")
    annual_interest_rate: Decimal = Field(
        ge=0,
        le=1,
        decimal_places=RATE_DECIMAL_PLACES,
        description="Nominal annual rate as a fraction: 0.24 means 24%.",
    )
    employment_months: int = Field(
        ge=0, le=MAX_EMPLOYMENT_MONTHS, description="Months with the current employer."
    )
    age: int = Field(ge=18, le=100, description="Applicant age in whole years.")


class AffordabilityResult(_Strict):
    monthly_payment: Decimal = Field(description="New loan payment, rounded to 0.01.")
    total_monthly_debt_payments: Decimal = Field(description="Existing payments + new payment.")
    dti: Decimal | None = Field(
        description="Debt-to-income ratio, unrounded. None when not computable."
    )
    free_income: Decimal = Field(description="Income minus all debt payments; may be negative.")
    computable: bool = Field(description="False when DTI cannot be computed (zero income).")
    reason: str | None = Field(default=None, description="Why DTI is not computable.")


class RuleResult(_Strict):
    clause_id: str = Field(description="Policy clause id, e.g. DTI-01.")
    passed: bool
    reason: str = Field(description="Human-readable explanation of the outcome.")


class CheckRulesResult(_Strict):
    passed: list[RuleResult]
    failed: list[RuleResult]
    affordability: AffordabilityResult
