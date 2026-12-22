"""Who should get the email? T-learner uplift model, judged on customers it never saw."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import load, OUT, CONTROL, ARMS

df = load()
# Only information known BEFORE the email was sent
X_all = pd.get_dummies(df[["recency", "history", "mens", "womens", "newbie", "zip_code", "channel"]],
                       columns=["zip_code", "channel"], dtype=int)
# Extra terms so the model can learn that the best prospects differ by email
X_all["mens_x_womens"] = df.mens * df.womens
X_all["log_history"] = np.log1p(df.history)

MARGIN = 0.40      # ASSUMPTION: profit kept from each dollar of sales
EMAIL_COST = 0.10  # ASSUMPTION: cost per email, including unsubscribe risk
deciles, policy = [], []

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, arm in zip(axes, ARMS):
    idx = df.index[df.segment.isin([arm, CONTROL])]
    train, test = train_test_split(idx, test_size=0.4, random_state=42,
                                   stratify=df.loc[idx, ["segment", "visit"]])
    models = {}
    for group in [arm, CONTROL]:
        rows = train[df.loc[train, "segment"] == group]
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=0.1))
        models[group] = m.fit(X_all.loc[rows], df.loc[rows, "visit"])

    t = df.loc[test].copy()
    t["uplift"] = (models[arm].predict_proba(X_all.loc[test])[:, 1]
                   - models[CONTROL].predict_proba(X_all.loc[test])[:, 1])
    t = t.sort_values("uplift", ascending=False).reset_index(drop=True)
    treated = (t.segment == arm).astype(int)

    # Qini curve: extra visits gained as we email more of the ranked list
    nt = treated.cumsum()
    nc = (1 - treated).cumsum()
    qini = (t.visit * treated).cumsum() - (t.visit * (1 - treated)).cumsum() * nt / nc.replace(0, np.nan)
    qini = qini.fillna(0)
    share = np.arange(1, len(t) + 1) / len(t)
    ax.plot(share, qini, label="Model")
    ax.plot([0, 1], [0, qini.iloc[-1]], "--", label="Random")
    ax.set(title=arm, xlabel="Share of customers emailed", ylabel="Incremental visits")
    ax.legend()
    area = (qini - share * qini.iloc[-1]).mean()
    print(f"{arm}: Qini area above random = {area:.1f}")

    t["decile"] = np.minimum(np.arange(len(t)) * 10 // len(t) + 1, 10)
    for d, g in t.groupby("decile"):
        a, b = g[g.segment == arm], g[g.segment == CONTROL]
        deciles.append((arm, d, a.visit.mean() - b.visit.mean(), a.spend.mean() - b.spend.mean(), len(g)))

    for k in [0.1, 0.2, 0.3, 0.5, 0.7, 1.0]:
        g = t.head(int(len(t) * k))
        a, b = g[g.segment == arm], g[g.segment == CONTROL]
        spend_lift = a.spend.mean() - b.spend.mean()
        profit_per_1000 = (MARGIN * spend_lift - EMAIL_COST) * 1000 * k  # per 1,000 in the whole base
        policy.append((arm, k, a.visit.mean() - b.visit.mean(), spend_lift, profit_per_1000))

fig.tight_layout()
fig.savefig(OUT / "qini.png", dpi=150)
d = pd.DataFrame(deciles, columns=["campaign", "decile", "visit_lift", "spend_lift", "customers"])
p = pd.DataFrame(policy, columns=["campaign", "share_emailed", "visit_lift", "spend_lift", "profit_per_1000_customers"])
d.to_csv(OUT / "uplift_deciles.csv", index=False)
p.to_csv(OUT / "targeting_policy.csv", index=False)
print(p.round(3).to_string(index=False))
