"""Business cleaning – mirrors the data-quality decisions of the notebook."""
from __future__ import annotations
import json
import re
import pandas as pd
from .config import INVALID_STATES, ATTR_TAGS


def _norm_city(c):
    if not isinstance(c, str):
        return None
    c = re.sub(r"\s+", " ", c.strip())
    return c.title() if c else None


def _flatten_attrs(a: dict) -> list[str]:
    tags = []
    if not isinstance(a, dict):
        return tags
    for k in ATTR_TAGS:
        v = a.get(k)
        if v in (None, "None", "False", "no", "'no'", "u'no'"):
            continue
        v = str(v).strip("'u").lower()
        if v in ("true",):
            tags.append(k.lower())
        elif k == "RestaurantsPriceRange2":
            tags.append(f"price{v}")
        else:
            tags.append(f"{k.lower()}_{v}")
    return tags


def load_business_json(path, nrows=None) -> pd.DataFrame:
    rows = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if nrows and i >= nrows:
                break
            rows.append(json.loads(line))
    return pd.DataFrame(rows)


def clean_business(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    n0 = len(df)
    df["city"] = df["city"].map(_norm_city)
    df["state"] = df["state"].astype(str).str.upper().str.strip()
    df = df[~df["state"].isin(INVALID_STATES)]
    df = df.dropna(subset=["stars", "review_count", "city"])
    df = df.drop_duplicates(subset=["name", "address", "city", "state"])
    df["categories_list"] = df["categories"].map(
        lambda s: [c.strip() for c in s.split(",")] if isinstance(s, str) else [])
    df["tags"] = df["attributes"].map(lambda a: " ".join(_flatten_attrs(a)))
    price = df["attributes"].map(lambda a: a.get("RestaurantsPriceRange2") if isinstance(a, dict) else None)
    df["price_range"] = pd.to_numeric(price, errors="coerce")
    df["review_count"] = df["review_count"].astype(int)
    df["stars"] = df["stars"].astype(float)
    df.attrs["dropped"] = n0 - len(df)
    keep = ["business_id", "name", "city", "state", "latitude", "longitude", "stars",
            "review_count", "is_open", "categories_list", "tags", "price_range"]
    return df[keep].reset_index(drop=True)
