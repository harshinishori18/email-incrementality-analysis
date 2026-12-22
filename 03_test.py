import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
from common import load, OUT, CONTROL, ARMS

df = load()
rng = np.random.default_rng(42)
c = df[df.segment == CONTROL]
rows = []

def bootstrap_diff(a, b, n=5000):
    """95% CI and two-sided p-value for a difference in means (spend is very skewed)."""
    d = np.array([rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(n)])
    p = min(1.0, 2 * min((d <= 0).sum() + 1, (d >= 0).sum() + 1) / (n + 1))
    return np.percentile(d, [2.5, 97.5]), p

for arm in ARMS:
    t = df[df.segment == arm]
    for metric in ["conversion", "visit"]:
        x = [int(t[metric].sum()), int(c[metric].sum())]
        n = [len(t), len(c)]
        _, p = proportions_ztest(x, n)
        lo, hi = confint_proportions_2indep(x[0], n[0], x[1], n[1])
        rows.append((arm, metric, c[metric].mean(), t[metric].mean(), lo, hi, p))
    (lo, hi), p = bootstrap_diff(t.spend.to_numpy(), c.spend.to_numpy())
    rows.append((arm, "spend", c.spend.mean(), t.spend.mean(), lo, hi, p))

res = pd.DataFrame(rows, columns=["campaign", "metric", "control", "treatment", "ci_low", "ci_high", "p_value"])
res["lift"] = res.treatment - res.control
res["relative_lift"] = res.lift / res.control
# Holm correction: we ran several tests, so make each one harder to pass
res["p_adjusted"] = multipletests(res.p_value, method="holm")[1]
res["significant"] = res.p_adjusted < 0.05
res.to_csv(OUT / "test_results.csv", index=False)
print(res.round(5).to_string(index=False))
