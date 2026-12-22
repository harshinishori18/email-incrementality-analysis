"""Can this experiment be trusted? Run this BEFORE looking at any lift."""
import numpy as np
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest
from common import load, CONTROL, ARMS

df = load()

# 1. Sample ratio mismatch: were the three groups really split 1/3 each?
counts = df["segment"].value_counts()
p = stats.chisquare(counts.values).pvalue
print(counts.to_string())
print(f"SRM p-value = {p:.3f} ->", "OK" if p > 0.001 else "PROBLEM: stop and investigate")

# 2. Covariate balance: standardized mean difference, |SMD| < 0.1 is balanced
print("\nBalance (SMD vs control)")
ctrl = df[df.segment == CONTROL]
for arm in ARMS:
    t = df[df.segment == arm]
    for col in ["recency", "history", "mens", "womens", "newbie"]:
        smd = (t[col].mean() - ctrl[col].mean()) / np.sqrt((t[col].var() + ctrl[col].var()) / 2)
        print(f"  {arm:14s} {col:8s} {smd:+.3f}")

# 3. Power: the smallest conversion lift this test can reliably detect
base = ctrl.conversion.mean()
h = NormalIndPower().solve_power(nobs1=len(ctrl), alpha=0.05 / 2, power=0.8, ratio=1.0)
lifts = np.arange(0.0001, 0.05, 0.0001)
mde = next(d for d in lifts if proportion_effectsize(base + d, base) >= h)
print(f"\nControl conversion = {base:.3%}; minimum detectable lift = {mde*100:.2f} points")

# 4. A/A test: split the control group at random many times.
#    There is no real difference, so about 5% of tests should be "significant".
rng = np.random.default_rng(42)
y = ctrl.visit.to_numpy()
hits = 0
for _ in range(2000):
    mask = rng.random(len(y)) < 0.5
    _, pv = proportions_ztest([y[mask].sum(), y[~mask].sum()], [mask.sum(), (~mask).sum()])
    hits += pv < 0.05
print(f"A/A false positive rate = {hits/2000:.1%} (expected about 5%)")
