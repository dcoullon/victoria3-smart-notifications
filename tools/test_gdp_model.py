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
