# Did the Email Work? Incrementality and Targeting Analysis

**Question:** did a marketing email cause extra visits, purchases and spend, and who should receive it?

**Data:** Kevin Hillstrom's MineThatData e-mail test (2008), 64,000 customers randomly split into
Men's email, Women's email and no email.

## Run it
    pip install -r requirements.txt
    (save the dataset as data/hillstrom.csv)
    python 01_load.py
    python 02_validate.py
    python 03_test.py
    python 04_uplift.py

## Test plan (written before testing)
- Primary metric: conversion rate. Secondary: visit rate, spend per customer.
- H0: an email makes no difference compared with no email.
- Significance: 0.05 after Holm correction. Power target: 80%.
- Decision rule: send only if expected incremental profit is positive.

## Results
- The men's email raised conversion from 0.57% to 1.25% (95% CI for the lift: 0.50 to 0.86 points) and spend per customer from $0.65 to $1.42.
- The women's email raised conversion from 0.57% to 0.88% (95% CI for the lift: 0.15 to 0.48 points) and spend per customer from $0.65 to $1.08.
- All six tests stayed significant after Holm correction.

![Dashboard](outputs/dashboard.png)

![Qini curve](outputs/qini.png)

[View the interactive dashboard](https://public.tableau.com/app/profile/harshini.shori/viz/EmailIncrementalityAnalysis/Dashboard)

## Recommendation
Send the men's email to all customers. Using the full experiment, a 40% margin and $0.10 per email, it adds about $208 profit per 1,000 customers (range $92 to $320, from the 95% CI for spend).
The uplift model found customers more likely to visit, but targeting them did not increase profit on the holdout set.
Next, I would test the men's email directly against the women's email and track unsubscribes.

## Limitations
- 2008 retail data, two-week window, no long-term or unsubscribe data.
- Margin and email cost are assumptions.
- The best share to email was read off the test set, so confirm it with a new experiment.
