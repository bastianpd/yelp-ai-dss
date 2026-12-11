"""Statistical helpers: Bayesian weighted rating, shrinkage, trend tests."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats


def weighted_rating(R, v, C, m):
    """IMDb/Bayesian weighted rating WR = v/(v+m)*R + m/(v+m)*C."""
    R, v = np.asarray(R, float), np.asarray(v, float)
    return v / (v + m) * R + m / (v + m) * C


def shrunk_mean(mean, n, global_mean, k=30):
    """Empirical-Bayes shrinkage of a group mean toward the global mean."""
    mean, n = np.asarray(mean, float), np.asarray(n, float)
    return n / (n + k) * mean + k / (n + k) * global_mean


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    if ok.sum() < 3:
        return float("nan"), float("nan")
    r, p = stats.spearmanr(x[ok], y[ok])
    return float(r), float(p)


def mean_ci(values, conf=0.95):
    v = np.asarray(values, float)
    v = v[~np.isnan(v)]
    if len(v) < 2:
        return float("nan"), float("nan")
    m, se = v.mean(), stats.sem(v)
    h = se * stats.t.ppf((1 + conf) / 2, len(v) - 1)
    return float(m - h), float(m + h)


def classify_trend(recent: np.ndarray, earlier: np.ndarray, min_n: int = 10, alpha: float = 0.05,
                   min_delta: float = 0.25):
    """Welch t-test between recent and earlier star ratings.
    Returns (label, delta, p). Label is only improving/deteriorating if significant AND |delta|>=min_delta."""
    recent, earlier = np.asarray(recent, float), np.asarray(earlier, float)
    if len(recent) < min_n or len(earlier) < min_n:
        return "insufficient data", float("nan"), float("nan")
    delta = float(recent.mean() - earlier.mean())
    if recent.std() == 0 and earlier.std() == 0:
        p = 0.0 if delta != 0 else 1.0
    else:
        p = float(stats.ttest_ind(recent, earlier, equal_var=False).pvalue)
    if p < alpha and delta >= min_delta:
        return "improving", delta, p
    if p < alpha and delta <= -min_delta:
        return "deteriorating", delta, p
    return "stable", delta, p
