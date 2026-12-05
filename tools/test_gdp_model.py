"""Unit tests for tools/gdp_model.py (acceptance checks 1 and 2, plus a short run).

    python tools/test_gdp_model.py      # or: python -m pytest tools/test_gdp_model.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gdp_model as M  # noqa: E402


def test_price_formula():
    base = np.array([20.0])
    cases = [((100, 100), 20.0), ((150, 100), 27.5), ((300, 100), 35.0), ((100, 150), 12.5),
             ((100, 300), 5.0), ((0, 0), 20.0), ((50, 0), 35.0), ((0, 50), 5.0), ((101, 100), 20.15)]
    for (buy, sell), want in cases:
        assert abs(float(M.price([buy], [sell], base)[0]) - want) < 1e-9, (buy, sell)


def test_price_bounds():
    rng = np.random.default_rng(0)
    buy, sell = rng.uniform(0, 1000, 500), rng.uniform(0, 1000, 500)
    p = M.price(buy, sell, np.full(500, 40.0))
    assert p.min() >= 10.0 - 1e-9 and p.max() <= 70.0 + 1e-9


def test_price_slope():
    """Analytic slope matches a finite difference of price(), both sides of balance, 0 at the clamps."""
    base = np.array([20.0])
    for buy, sell in ((100, 60), (100, 100.5), (100, 150), (60, 100), (150, 100)):
        ds, db = (float(x[0]) for x in M.price_slope([buy], [sell], base))
        h = 1e-6
        fs = (float(M.price([buy], [sell + h], base)[0]) - float(M.price([buy], [sell - h], base)[0])) / (2 * h)
        fb = (float(M.price([buy + h], [sell], base)[0]) - float(M.price([buy - h], [sell], base)[0])) / (2 * h)
        assert abs(ds - fs) < 1e-6 and abs(db - fb) < 1e-6, (buy, sell, ds, fs, db, fb)
    # at balance, one more unit of supply moves the price by 0.75 x base / demand
    ds, _ = M.price_slope([1000.0], [1000.0], base)
    assert abs(float(ds[0]) * 1000 + 0.75 * 20) < 1e-9
    for buy, sell in ((300, 100), (100, 300), (0, 50), (50, 0)):  # clamped: no slope
        ds, db = M.price_slope([buy], [sell], base)
        assert float(ds[0]) == 0 and float(db[0]) == 0


def test_returned_short_run():
    m = M.Model("returned").run(until=1840)
    assert m.L.sum() > m.p.start_levels
    r_p, t_w = m.returned_shares()
    assert abs(r_p - (0.6 * 0.1 + 0.25 * 0.9)) < 1e-12 and abs(t_w - 0.6 * 0.2) < 1e-12


def test_gdp_floor():
    assert M.gdp_week([100, 50, 0], [40, 80, 10]) == 60


def test_shortage_penalty():
    pen = M.shortage_penalty(np.array([0.5, 0.5 - 1e-12, 0.25, 1e-9, 0.0]))
    assert pen[0] == 0 and abs(pen[1] - 0.05) < 1e-9 and abs(pen[2] - 0.275) < 1e-9
    assert abs(pen[3] - 0.5) < 1e-6 and pen[4] == 0.75


def test_short_run():
    m = M.Model("profit").run(until=1840)
    assert m.L.sum() >= m.p.start_levels
    assert all(v > 0 for _, v in m.log["gdp"])


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
