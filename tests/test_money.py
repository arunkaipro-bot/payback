import math

import pytest

from payback.money import (
    BROKE_EVEN,
    DID_NOT_PAY_BACK,
    INSUFFICIENT_DATA,
    PAID_BACK,
    break_even_margin,
    paid_back_share,
    required_discount,
    verdict,
)


def test_break_even_margin_worked_example():
    # 20% discount, 30% uplift -> 0.2 * 1.3 / 0.3 = 0.8667
    assert break_even_margin(0.20, 0.30) == pytest.approx(0.8667, abs=1e-4)


def test_break_even_margin_is_infinite_without_uplift():
    assert math.isinf(break_even_margin(0.20, 0.0))
    assert math.isinf(break_even_margin(0.20, -0.05))
    assert math.isinf(break_even_margin(0.20, float("nan")))


def test_required_discount_worked_example():
    # 30% margin, 30% uplift -> 0.3 * 0.3 / 1.3 = 0.0692
    assert required_discount(0.30, 0.30) == pytest.approx(0.06923, abs=1e-5)


def test_required_discount_zero_without_uplift():
    assert required_discount(0.30, 0.0) == 0.0


def test_statement_forms_agree():
    # m = d(1+u)/u and d = m u/(1+u) are the same boundary
    d, u = 0.15, 0.45
    m = break_even_margin(d, u)
    assert required_discount(m, u) == pytest.approx(d, abs=1e-12)


def test_verdict_boundaries():
    assert verdict(float("nan"), 0.2, 0.3) == INSUFFICIENT_DATA
    assert verdict(0.0, 0.2, 0.3) == DID_NOT_PAY_BACK
    assert verdict(-0.1, 0.2, 0.3) == DID_NOT_PAY_BACK
    # u=0.3 -> break-even margin 0.8667, far above 0.30
    assert verdict(0.30, 0.20, 0.30) == DID_NOT_PAY_BACK
    # u=2.0 -> break-even margin 0.30 exactly -> inside the tolerance band
    assert verdict(2.0, 0.20, 0.30) == BROKE_EVEN
    # u=3.0 -> break-even margin 0.2667, comfortably below 0.30
    assert verdict(3.0, 0.20, 0.30) == PAID_BACK


def test_paid_back_share_on_grid():
    # huge uplift pays back on nearly every assumption
    share = paid_back_share(4.0, [0.10, 0.15, 0.20], [0.20, 0.30, 0.40])
    assert 0.0 < share <= 1.0
    # tiny uplift never pays back
    assert paid_back_share(0.05, [0.10, 0.20], [0.20, 0.30]) == 0.0
    assert math.isnan(paid_back_share(float("nan"), [0.10], [0.20]))
