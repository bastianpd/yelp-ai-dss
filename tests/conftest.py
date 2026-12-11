"""NOTE: every dataset in tests/ is SYNTHETIC and used only to verify code. It is never shown in the app."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np, pandas as pd, pytest


@pytest.fixture
def raw_business():
    rows = []
    for i in range(60):
        rows.append(dict(business_id=f"b{i}", name=f"Biz {i}", address=f"{i} Main", city=" philadelphia ", state="PA" if i < 55 else "XMS",
                         latitude=39.95 + i * 1e-3, longitude=-75.16, stars=3.0 + (i % 5) * 0.5, review_count=5 + i * 3, is_open=1,
                         categories="Pizza, Restaurants" if i % 2 else "Coffee & Tea, Food",
                         attributes={"RestaurantsPriceRange2": "2", "OutdoorSeating": "True"}))
    return pd.DataFrame(rows)


@pytest.fixture
def synthetic_reviews():
    rng = np.random.default_rng(0)
    out = []
    for bid, shift in [("b1", +1.5), ("b2", -1.5), ("b3", 0.0)]:
        old = pd.date_range("2015-01-01", "2019-12-31", periods=80)
        new = pd.date_range("2021-02-01", "2022-01-15", periods=60)
        for d, base in [(old, 3.0), (new, 3.0 + shift)]:
            s = np.clip(np.round(base + rng.normal(0, .6, len(d))), 1, 5)
            out.append(pd.DataFrame({"business_id": bid, "stars": s, "date": d}))
    return pd.concat(out, ignore_index=True)
