# Kestrel Microfinance: Affordability

This document sets out how Kestrel Microfinance decides whether a loan is affordable.

## DTI-01: Debt-to-income limit

The applicant's debt-to-income ratio (DTI), including the new loan, must be at most
**40%** (0.40). A DTI of exactly 40% passes.

How it is computed:

- The new monthly payment is a fixed annuity payment:
  `P × r / (1 − (1 + r)^−n)`, where P is the requested amount, r is the annual interest
  rate divided by 12 and n is the term in months. At a 0% rate the payment is P / n.
  The payment is rounded to the nearest 0.01, with halves rounded up.
- Total monthly debt payments are the existing monthly debt payments plus the new payment.
- DTI = total monthly debt payments / net monthly income. DTI is not rounded before it is
  compared with the limit.
- Free income = net monthly income − total monthly debt payments. It is reported for
  explanation and may be negative.

If net monthly income is zero, DTI cannot be computed and this rule fails.

*Rationale:* above 40% of income, borrowers in our segment have little room for
unexpected costs and missed payments become much more likely.
