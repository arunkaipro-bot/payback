"""Promotion payback arithmetic.

All functions here are pure and unit-tested. They encode one model:

    List price P, unit cost C = P * (1 - m) where m is gross margin on list price.
    A promotion cuts price by a fraction d and lifts volume by a fraction u.

    Profit without the promotion:  V * P * m
    Profit with the promotion:     V * (1 + u) * P * (m - d)

    The promotion pays for itself when (1 + u)(m - d) >= m, i.e.

        m >= d * (1 + u) / u          (break-even margin)
        d <= m * u / (1 + u)          (maximum defensible discount)

Both forms are the same inequality solved for different unknowns. Neither the
discount nor the margin is present in the source data, so both are *assumptions*
and must always be reported as a band, never as a measured value.
"""

from __future__ import annotations

import math

PAID_BACK = "paid_back"
BROKE_EVEN = "broke_even"
DID_NOT_PAY_BACK = "did_not_pay_back"
INSUFFICIENT_DATA = "insufficient_data"


def break_even_margin(discount: float, uplift: float) -> float:
    """Gross margin (fraction of list price) needed for the promo to pay back.

    Returns math.inf when there is no positive uplift: no margin rescues a
    promotion that sold no extra units.
    """
    if discount < 0 or discount > 1:
        raise ValueError("discount must be a fraction between 0 and 1")
    if uplift is None or math.isnan(uplift) or uplift <= 0:
        return math.inf
    return discount * (1.0 + uplift) / uplift


def required_discount(margin: float, uplift: float) -> float:
    """Largest average discount that still pays back at the given margin."""
    if margin < 0 or margin > 1:
        raise ValueError("margin must be a fraction between 0 and 1")
    if uplift is None or math.isnan(uplift) or uplift <= 0:
        return 0.0
    return margin * uplift / (1.0 + uplift)


def verdict(
    uplift: float,
    discount: float,
    margin: float,
    tolerance: float = 0.02,
) -> str:
    """Classify a promotion at a stated discount and margin assumption."""
    if uplift is None or (isinstance(uplift, float) and math.isnan(uplift)):
        return INSUFFICIENT_DATA
    if uplift <= 0:
        return DID_NOT_PAY_BACK
    m_star = break_even_margin(discount, uplift)
    if m_star <= margin - tolerance:
        return PAID_BACK
    if m_star <= margin + tolerance:
        return BROKE_EVEN
    return DID_NOT_PAY_BACK


def paid_back_share(
    uplift: float,
    discounts: list[float],
    margins: list[float],
    tolerance: float = 0.02,
) -> float:
    """Fraction of a (discount, margin) assumption grid on which the promo paid back.

    With neither discount nor margin in the data, a single verdict is false
    precision. This is the honest summary: "paid back on 6 of 20 assumptions".
    """
    if uplift is None or (isinstance(uplift, float) and math.isnan(uplift)):
        return float("nan")
    cells = [
        verdict(uplift, d, m, tolerance) == PAID_BACK for d in discounts for m in margins
    ]
    return sum(cells) / len(cells)
