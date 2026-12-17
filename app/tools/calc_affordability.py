"""Affordability calculation: new loan payment, debt-to-income ratio and free income.

Pure function: no I/O, no globals mutated, Decimal arithmetic only.
"""

from decimal import ROUND_HALF_UP, Decimal, localcontext

from app.schemas import AffordabilityResult, LoanApplication

CENT = Decimal("0.01")
MONTHS_PER_YEAR = 12
ZERO_INCOME_REASON = "monthly income is zero; DTI not computable"


def annuity_payment(principal: Decimal, annual_rate: Decimal, term_months: int) -> Decimal:
    """Fixed monthly payment for an annuity loan, rounded to 0.01 with ROUND_HALF_UP."""
    with localcontext() as ctx:
        ctx.prec = 34
        if annual_rate == 0:
            payment = principal / term_months
        else:
            r = annual_rate / MONTHS_PER_YEAR
            payment = principal * r / (1 - (1 + r) ** -term_months)
        return payment.quantize(CENT, rounding=ROUND_HALF_UP)


def calc_affordability(app: LoanApplication) -> AffordabilityResult:
    payment = annuity_payment(app.requested_amount, app.annual_interest_rate, app.term_months)
    total_debt = app.existing_monthly_debt_payments + payment
    free_income = app.monthly_income - total_debt

    if app.monthly_income == 0:
        return AffordabilityResult(
            monthly_payment=payment,
            total_monthly_debt_payments=total_debt,
            dti=None,
            free_income=free_income,
            computable=False,
            reason=ZERO_INCOME_REASON,
        )

    with localcontext() as ctx:
        ctx.prec = 34
        dti = total_debt / app.monthly_income

    return AffordabilityResult(
        monthly_payment=payment,
        total_monthly_debt_payments=total_debt,
        dti=dti,
        free_income=free_income,
        computable=True,
    )
