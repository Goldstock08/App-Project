"""Tests check our numbers against values we verified independently.

Replace or extend these with checks for your own formulas: a worked example (textbook,
DerivaGem, a hand calculation, a published figure), the data itself, another method, or an
identity. Name the source in a comment, as below.
"""
from math import exp

import pytest

from pricing import bs_call, bs_greeks, bs_put, intrinsic, option_price, session_year_fraction

# Hull, Options, Futures, and Other Derivatives (11th ed.), Ch. 15 worked example:
# S0 = 42, K = 40, r = 10%, sigma = 20%, T = 0.5 years -> c = 4.76, p = 0.81
S, K, R, SIGMA, T = 42.0, 40.0, 0.10, 0.20, 0.5


def test_call_matches_hull_example():
    assert bs_call(S, K, R, SIGMA, T) == pytest.approx(4.76, abs=0.005)


def test_put_matches_hull_example():
    assert bs_put(S, K, R, SIGMA, T) == pytest.approx(0.81, abs=0.005)


def test_put_call_parity():
    # c - p = S - K e^(-rT) must hold for European options on a non-dividend stock
    lhs = bs_call(S, K, R, SIGMA, T) - bs_put(S, K, R, SIGMA, T)
    rhs = S - K * exp(-R * T)
    assert lhs == pytest.approx(rhs, abs=1e-9)


def test_rejects_bad_inputs():
    with pytest.raises(ValueError):
        bs_call(S, K, R, -0.2, T)


def _price(right, spot, strike, rate, sigma, time):
    if right == "call":
        return bs_call(spot, strike, rate, sigma, time)
    return bs_put(spot, strike, rate, sigma, time)


def test_session_clock_splits_one_trading_day():
    # One session is 1/252 of a year. Thirteen half-hours fill that session.
    assert session_year_fraction(13) == pytest.approx(1 / 252)
    assert session_year_fraction(1) == pytest.approx(1 / (252 * 13))
    assert session_year_fraction(0) == 0


def test_expiry_payoff_is_intrinsic():
    assert intrinsic("call", 105, 100) == 5
    assert intrinsic("call", 95, 100) == 0
    assert intrinsic("put", 95, 100) == 5
    assert intrinsic("put", 105, 100) == 0
    assert option_price("call", 105, 100, R, SIGMA, 0) == 5
    assert option_price("put", 95, 100, R, SIGMA, 0) == 5


def test_greeks_match_finite_differences():
    # Another method: bump the Black-Scholes price. Theta is -dV/dT because
    # T is time left and theta is the derivative as calendar time moves forward.
    cases = [
        (42.0, 40.0, 0.10, 0.20, 0.5),
        (100.0, 100.0, 0.04, 0.20, 1 / 252),
    ]
    for spot, strike, rate, sigma, time in cases:
        for right in ("call", "put"):
            greeks = bs_greeks(spot, strike, rate, sigma, time, right)
            h_spot = spot * 1e-4
            up = _price(right, spot + h_spot, strike, rate, sigma, time)
            mid = _price(right, spot, strike, rate, sigma, time)
            down = _price(right, spot - h_spot, strike, rate, sigma, time)
            delta = (up - down) / (2 * h_spot)
            gamma = (up - 2 * mid + down) / h_spot**2
            h_vol = 1e-4
            vega = (
                _price(right, spot, strike, rate, sigma + h_vol, time)
                - _price(right, spot, strike, rate, sigma - h_vol, time)
            ) / (2 * h_vol)
            h_time = time * 1e-4
            theta = -(
                _price(right, spot, strike, rate, sigma, time + h_time)
                - _price(right, spot, strike, rate, sigma, time - h_time)
            ) / (2 * h_time)
            assert greeks["delta"] == pytest.approx(delta, rel=1e-4, abs=1e-5)
            assert greeks["gamma"] == pytest.approx(gamma, rel=1e-3, abs=1e-5)
            assert greeks["vega"] == pytest.approx(vega, rel=1e-4, abs=1e-5)
            assert greeks["theta"] == pytest.approx(theta, rel=1e-4, abs=1e-4)


def test_black_scholes_pde():
    # Identity: theta + 0.5 * sigma^2 * S^2 * gamma + r * S * delta - r * V = 0.
    cases = [
        (42.0, 40.0, 0.10, 0.20, 0.5),
        (100.0, 97.0, 0.04, 0.20, 1 / 252),
    ]
    for spot, strike, rate, sigma, time in cases:
        for right in ("call", "put"):
            greeks = bs_greeks(spot, strike, rate, sigma, time, right)
            value = _price(right, spot, strike, rate, sigma, time)
            residual = (
                greeks["theta"]
                + 0.5 * sigma**2 * spot**2 * greeks["gamma"]
                + rate * spot * greeks["delta"]
                - rate * value
            )
            assert residual == pytest.approx(0, abs=1e-6)


def test_call_delta_exceeds_put_delta_by_one():
    # Identity for European options with no dividend: delta_call - delta_put = 1.
    call = bs_greeks(S, K, R, SIGMA, T, "call")
    put = bs_greeks(S, K, R, SIGMA, T, "put")
    assert call["delta"] - put["delta"] == pytest.approx(1, abs=1e-12)
    assert call["gamma"] == pytest.approx(put["gamma"], abs=1e-12)
    assert call["vega"] == pytest.approx(put["vega"], abs=1e-12)


def test_breakeven_matches_class_example():
    # Class worked example (Ch. 10 slides, S0 = 400, K = 405): call premium 17.65 ->
    # breakeven 422.65; put premium 20 -> breakeven 385. Hand calculation: K +/- premium.
    from pricing import breakeven

    assert breakeven("call", 405.0, 17.65) == pytest.approx(422.65)
    assert breakeven("put", 405.0, 20.0) == pytest.approx(385.0)
    # At the breakeven the expiry payoff equals the premium, so profit is zero.
    assert intrinsic("call", 422.65, 405.0) - 17.65 == pytest.approx(0, abs=1e-9)
    assert intrinsic("put", 385.0, 405.0) - 20.0 == pytest.approx(0, abs=1e-9)
    with pytest.raises(ValueError):
        breakeven("straddle", 405.0, 17.65)
    with pytest.raises(ValueError):
        breakeven("call", 405.0, -1.0)


def test_theta_per_step_is_only_a_first_order_estimate():
    # What theta times one half-hour can and cannot tell you. Early in the session it is
    # close to the actual repricing over the next step (spot unchanged); in the last
    # half-hour at the money the option loses all of its time value, about twice theta * dt,
    # because the price is proportional to sqrt(T) and its slope is steepest at T -> 0.
    dt = session_year_fraction(1)
    spot = strike = 100.0
    rate, sigma = 0.04, 0.20

    def step_decay(steps_left):
        now = option_price("call", spot, strike, rate, sigma, session_year_fraction(steps_left))
        later = option_price("call", spot, strike, rate, sigma, session_year_fraction(steps_left - 1))
        return later - now

    def theta_dt(steps_left):
        return bs_greeks(spot, strike, rate, sigma, session_year_fraction(steps_left), "call")["theta"] * dt

    assert step_decay(13) == pytest.approx(theta_dt(13), rel=0.03)
    assert step_decay(1) / theta_dt(1) == pytest.approx(2.0, rel=0.01)


def test_greeks_scale_with_time_left_at_the_money():
    # At the money, gamma and theta grow like 1/sqrt(T) and vega shrinks like sqrt(T) (Hull, Ch. 19).
    # 09:30 -> 15:30 cuts T by 13, so expect ratios of sqrt(13) and 1/sqrt(13).
    spot = strike = 100.0
    rate, sigma = 0.04, 0.20
    open_ = bs_greeks(spot, strike, rate, sigma, session_year_fraction(13), "call")
    last = bs_greeks(spot, strike, rate, sigma, session_year_fraction(1), "call")
    root13 = 13 ** 0.5

    assert last["gamma"] / open_["gamma"] == pytest.approx(root13, rel=0.01)
    assert last["vega"] / open_["vega"] == pytest.approx(1 / root13, rel=0.01)

    # Theta checked at r = 0: the r*K term doesn't scale with time and is off by about 2% at r = 4%.
    theta_open = bs_greeks(spot, strike, 0.0, sigma, session_year_fraction(13), "call")["theta"]
    theta_last = bs_greeks(spot, strike, 0.0, sigma, session_year_fraction(1), "call")["theta"]
    assert theta_last / theta_open == pytest.approx(root13, rel=0.01)

    # Hand formula for at-the-money gamma
    T = session_year_fraction(13)
    assert open_["gamma"] == pytest.approx(1 / (spot * sigma * (2 * 3.141592653589793 * T) ** 0.5), rel=0.01)

    # Identity: vega = S^2 * sigma * T * gamma
    for steps_left in (13, 7, 1):
        T = session_year_fraction(steps_left)
        g = bs_greeks(spot, strike, rate, sigma, T, "put")
        assert g["vega"] == pytest.approx(spot**2 * sigma * T * g["gamma"], rel=1e-9)