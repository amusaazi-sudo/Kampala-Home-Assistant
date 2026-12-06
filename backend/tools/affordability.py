from typing import Literal, Optional

from langchain_core.tools import tool

RENT_GUIDELINE = 0.30      # rent should be at most 30% of income
MORTGAGE_GUIDELINE = 0.35  # mortgage should be at most 35% of income


def monthly_mortgage_payment(loan: int, annual_rate: float, years: int) -> int:
    """Standard loan repayment formula (fixed monthly payments)."""
    n_payments = years * 12
    monthly_rate = annual_rate / 100 / 12
    if monthly_rate == 0:
        return round(loan / n_payments)
    return round(loan * monthly_rate / (1 - (1 + monthly_rate) ** -n_payments))


def mortgage_breakdown(price, deposit_percent, annual_rate, years):
    """Return (monthly payment, explanation lines) for buying with a mortgage."""
    deposit = round(price * deposit_percent / 100)
    loan = price - deposit
    monthly = monthly_mortgage_payment(loan, annual_rate, years)
    lines = [
        f"Price: UGX {price:,}",
        f"Deposit ({deposit_percent:g}%): UGX {deposit:,}",
        f"Loan amount: UGX {loan:,}",
        f"Assumptions: {annual_rate:g}% interest per year, {years} years",
        f"Estimated monthly mortgage payment: UGX {monthly:,}",
        f"Total interest over the loan: UGX {monthly * years * 12 - loan:,}",
    ]
    return monthly, lines


def income_check(monthly_cost, income, guideline):
    """Compare a monthly cost with income, or say what income is needed."""
    if income:
        share = monthly_cost / income
        verdict = "within" if share <= guideline else "above"
        return (f"This is {share:.0%} of a monthly income of UGX {income:,}, "
                f"{verdict} the common guideline of {guideline:.0%}.")
    return (f"Income needed to stay within the {guideline:.0%} guideline: "
            f"about UGX {round(monthly_cost / guideline):,} per month.")


@tool
def check_affordability(
    price_ugx: int,
    listing_type: Literal["rent", "sale"],
    monthly_income_ugx: Optional[int] = None,
    deposit_percent: float = 20.0,
    annual_interest_rate: float = 17.0,
    loan_years: int = 20,
) -> str:
    """Calculate what a property would really cost the user each month.

    Use this for any question about affordability, mortgages, monthly payments
    or "can I afford it". Never do this maths yourself; always call this tool.
    - price_ugx: monthly rent (for rent) or full price (for sale)
    - listing_type: "rent" or "sale"
    - monthly_income_ugx: the user's monthly income, if they shared it
    - deposit_percent, annual_interest_rate, loan_years: mortgage assumptions
      (defaults are rough estimates; use the user's numbers if they give them)
    """
    if price_ugx <= 0:
        return "Price must be a positive number."

    if listing_type == "rent":
        monthly, guideline = price_ugx, RENT_GUIDELINE
        lines = [f"Monthly rent: UGX {price_ugx:,}",
                 f"Typical upfront payment (3 months' rent): UGX {price_ugx * 3:,}"]
    else:
        if not 0 <= deposit_percent < 100 or loan_years <= 0 or annual_interest_rate < 0:
            return "Invalid mortgage inputs: check deposit %, interest rate and loan years."
        guideline = MORTGAGE_GUIDELINE
        monthly, lines = mortgage_breakdown(
            price_ugx, deposit_percent, annual_interest_rate, loan_years
        )

    lines.append(income_check(monthly, monthly_income_ugx, guideline))
    lines.append("These are estimates only, not financial advice.")
    return "\n".join(lines)