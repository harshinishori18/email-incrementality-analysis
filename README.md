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

## Test plan (write this BEFORE running 03_test.py)
- Primary metric: conversion rate. Secondary: visit rate, spend per customer.
- H0: an email makes no difference compared with no email.
- Significance: 0.05 after Holm correction. Power target: 80%.
- Decision rule: send only if expected incremental profit is positive.

## Results
(your numbers, one chart, Tableau Public link)

## Recommendation
(three sentences: what to send, to whom, expected gain)

## Limitations
- 2008 retail data, two-week window, no long-term or unsubscribe data.
- Margin and email cost are assumptions.
- The best share to email was read off the test set, so confirm it with a new experiment.
