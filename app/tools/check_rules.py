"""Policy rule checks. Every threshold is a constant tagged with its policy clause id.

Pure function: affordability is computed here from the application itself, so the DTI
used for decisions always comes from code, never from the LLM.
"""

from collections.abc import Callable
from decimal import Decimal

from app.schemas import AffordabilityResult, CheckRulesResult, LoanApplication, RuleResult
from app.tools.calc_affordability import calc_affordability

# DTI-01: maximum debt-to-income ratio, new payment included.
MAX_DTI = Decimal("0.40")
# INC-01: minimum net monthly income.
MIN_MONTHLY_INCOME = Decimal("500")
# AGE-01: minimum age at application and maximum age at the end of the term.
MIN_AGE = 21
MAX_AGE_AT_END = 65
# EMP-01: minimum months with the current employer.
MIN_EMPLOYMENT_MONTHS = 6
# AMT-01: maximum requested amount as a multiple of monthly income.
MAX_AMOUNT_TO_INCOME = Decimal("10")
# TERM-01: allowed loan term in months.
MIN_TERM = 3
MAX_TERM = 36

RuleFn = Callable[[LoanApplication, AffordabilityResult], RuleResult]


def _dti_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    if not aff.computable or aff.dti is None:
        return RuleResult(clause_id="DTI-01", passed=False, reason=aff.reason or "DTI unknown")
    dti_shown = f"{aff.dti:.4f}"
    if aff.dti <= MAX_DTI:
        return RuleResult(
            clause_id="DTI-01", passed=True, reason=f"DTI {dti_shown} within max {MAX_DTI}"
        )
    return RuleResult(
        clause_id="DTI-01", passed=False, reason=f"DTI {dti_shown} exceeds max {MAX_DTI}"
    )


def _inc_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    passed = app.monthly_income >= MIN_MONTHLY_INCOME
    verb = "meets" if passed else "is below"
    return RuleResult(
        clause_id="INC-01",
        passed=passed,
        reason=f"monthly income {app.monthly_income} {verb} minimum {MIN_MONTHLY_INCOME}",
    )


def _age_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    if app.age < MIN_AGE:
        return RuleResult(
            clause_id="AGE-01", passed=False, reason=f"age {app.age} is below minimum {MIN_AGE}"
        )
    # Whole months, integers only: no float and no division.
    age_at_end_months = app.age * 12 + app.term_months
    limit_months = MAX_AGE_AT_END * 12
    if age_at_end_months <= limit_months:
        return RuleResult(
            clause_id="AGE-01",
            passed=True,
            reason=(
                f"age at end of term {age_at_end_months} months is within "
                f"max {limit_months} months ({MAX_AGE_AT_END} years)"
            ),
        )
    return RuleResult(
        clause_id="AGE-01",
        passed=False,
        reason=(
            f"age at end of term {age_at_end_months} months exceeds "
            f"max {limit_months} months ({MAX_AGE_AT_END} years)"
        ),
    )


def _emp_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    passed = app.employment_months >= MIN_EMPLOYMENT_MONTHS
    verb = "meets" if passed else "is below"
    return RuleResult(
        clause_id="EMP-01",
        passed=passed,
        reason=f"employment {app.employment_months} months {verb} minimum {MIN_EMPLOYMENT_MONTHS}",
    )


def _amt_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    limit = app.monthly_income * MAX_AMOUNT_TO_INCOME
    passed = app.requested_amount <= limit
    verb = "within" if passed else "exceeds"
    return RuleResult(
        clause_id="AMT-01",
        passed=passed,
        reason=(
            f"requested amount {app.requested_amount} {verb} limit {limit} "
            f"({MAX_AMOUNT_TO_INCOME}x monthly income)"
        ),
    )


def _term_01(app: LoanApplication, aff: AffordabilityResult) -> RuleResult:
    passed = MIN_TERM <= app.term_months <= MAX_TERM
    verb = "within" if passed else "outside"
    return RuleResult(
        clause_id="TERM-01",
        passed=passed,
        reason=f"term {app.term_months} months {verb} allowed {MIN_TERM}-{MAX_TERM} months",
    )


RULES: dict[str, RuleFn] = {
    "DTI-01": _dti_01,
    "INC-01": _inc_01,
    "AGE-01": _age_01,
    "EMP-01": _emp_01,
    "AMT-01": _amt_01,
    "TERM-01": _term_01,
}


def check_rules(app: LoanApplication) -> CheckRulesResult:
    aff = calc_affordability(app)
    results = [rule(app, aff) for rule in RULES.values()]
    return CheckRulesResult(
        passed=[r for r in results if r.passed],
        failed=[r for r in results if not r.passed],
        affordability=aff,
    )
