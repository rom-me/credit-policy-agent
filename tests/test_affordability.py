from decimal import Decimal

from app.tools.calc_affordability import ZERO_INCOME_REASON, annuity_payment, calc_affordability


def test_known_annuity_payment():
    # 10,000 at 12% a year over 24 months: 470.7347... -> 470.73
    assert annuity_payment(Decimal("10000"), Decimal("0.12"), 24) == Decimal("470.73")


def test_zero_interest_payment_is_principal_over_term():
    assert annuity_payment(Decimal("1200"), Decimal("0"), 12) == Decimal("100.00")


def test_payment_is_rounded_to_cents():
    assert annuity_payment(Decimal("1000"), Decimal("0"), 3) == Decimal("333.33")


def test_rounding_is_half_up_not_bankers():
    # 100.01 / 2 = 50.005: ROUND_HALF_UP gives 50.01, banker's rounding would give 50.00
    assert annuity_payment(Decimal("100.01"), Decimal("0"), 2) == Decimal("50.01")


def test_results_are_decimal(make_app):
    result = calc_affordability(make_app())
    for value in (
        result.monthly_payment,
        result.total_monthly_debt_payments,
        result.dti,
        result.free_income,
    ):
        assert isinstance(value, Decimal)


def test_dti_and_free_income(make_app):
    result = calc_affordability(make_app())
    assert result.computable is True
    assert result.reason is None
    assert result.monthly_payment == Decimal("470.73")
    assert result.total_monthly_debt_payments == Decimal("670.73")
    assert result.dti == Decimal("670.73") / Decimal("2000")
    assert result.free_income == Decimal("1329.27")


def test_dti_is_not_rounded(make_app):
    result = calc_affordability(
        make_app(
            monthly_income=Decimal("1000"),
            existing_monthly_debt_payments=Decimal("300.01"),
            requested_amount=Decimal("1200"),
            term_months=12,
            annual_interest_rate=Decimal("0"),
        )
    )
    assert result.dti == Decimal("0.40001")


def test_free_income_can_be_negative(make_app):
    result = calc_affordability(
        make_app(monthly_income=Decimal("500"), existing_monthly_debt_payments=Decimal("400"))
    )
    assert result.free_income == Decimal("500") - Decimal("400") - Decimal("470.73")
    assert result.free_income < 0


def test_zero_income_is_not_computable_and_does_not_raise(make_app):
    result = calc_affordability(make_app(monthly_income=Decimal("0")))
    assert result.computable is False
    assert result.dti is None
    assert result.reason == ZERO_INCOME_REASON
    assert result.monthly_payment == Decimal("470.73")
    assert result.free_income == Decimal("-670.73")
