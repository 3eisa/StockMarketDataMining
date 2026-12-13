# Analysis and Modeling

*Eisa. Exploratory analysis, clustering, prediction and evaluation. Notebooks: `eda.ipynb`, `clustering.ipynb`, `prediction.ipynb`, `evaluation.ipynb`.*

## 1. Exploratory analysis

We looked at the cleaned prices of the 18 stocks before building any model.

- **Returns differ a lot, even inside a sector.** Over the 5 years, $100 became $487 in NVDA but $69 in PFE. The S&P 500 turned $100 into $163.
- **Some stocks swing much more than others.** Daily volatility ranges from 1.1% (KO) to 3.7% (TSLA). The calmest stocks are consumer staples and healthcare (KO, JNJ, PG) plus MCD.
- **Extreme days are common.** 107 stock-days moved more than 4 standard deviations. A normal (bell-curve) distribution would expect about 1.4. Daily returns have fat tails.
- **Stocks in the same sector move together.** Their average correlation is 0.51, against 0.19 for stocks in different sectors. Energy (0.82-0.85) and the large banks (JPM-BAC 0.80) are the most tightly linked.
- **Volatility comes in waves** (chart 1). Calm and stormy periods last for weeks. The median stock's volatility ranged from 15% a year (April 2024) to 56% (April 2025). This week's volatility has a correlation of 0.43 with next week's, which is what makes prediction possible.

## 2. Clustering: which stocks behave alike?

We described each stock with 4 numbers over the 5 years: yearly return, yearly volatility, maximum drawdown (worst fall from a peak) and beta (how strongly it follows the S&P 500). The numbers were standardized, because k-means measures distance and would otherwise be dominated by the largest values.

We tried k = 2 to 6. The elbow plot shows no sharp bend, so the silhouette score decided. k = 2 scored highest (0.47), but it only separated the 3 wildest stocks from the rest. k = 4 had the next-best score (0.37, above our KPI of 0.3) and gave clear groups. From k = 5, single-stock clusters appeared, which is too fine for 18 stocks.

| Cluster | Stocks | Profile |
|---|---|---|
| Defensive | CVX, JNJ, KO, MCD, PG, WMT, XOM | Calm (21% volatility), barely follow the market (beta 0.30), smallest falls (-23%), +15% a year |
| Market-like | AAPL, AMZN, BAC, COP, GS, JPM, MSFT | Move about one-for-one with the market (beta 1.04), 29% volatility |
| High risk, high beta | NVDA, TSLA | Double the market's moves (beta 2.14), 56% volatility, falls of up to -69% |
| Struggling | PFE, UNH | Lost money (-5% a year) with deep falls (-60%) but low beta (0.40): their problems were their own, not the market's |

The clusters partly follow sectors: all 3 banks are market-like and all 3 consumer staples are defensive. But sector is not the same as behavior. Energy and healthcare both split across clusters (chart 2).

## 3. Predicting next-week volatility

**Target:** the standard deviation of daily log returns over the next 5 trading days.

**Data:** 9 features per stock and day (returns, price relative to moving averages, 5- and 20-day volatility, volume ratio, daily high-low range). The data was split by date: training from February 2022 to December 2025, testing on the last 20% of days (December 2025 to November 2026). The 5 days before the split were left out, so no training target uses test prices. The features were standardized with the training data only.

**Models:**

- **Baseline:** next week's volatility equals this week's. It learns nothing; a useful model must beat it.
- **Linear regression:** a weighted sum of the features.
- **Random forest:** 300 decision trees, each leaf needing at least 50 days to limit overfitting. Its settings were chosen by hand and not tuned, so the test period was never used to make any choice.

The baseline is always a week late: its line is the actual volatility shifted one week to the right (chart 3). The models predict smoother values that stay closer to each stock's normal level. This lowers the error, but they cannot foresee sudden jumps such as NVDA in November 2026, which came from news, not from past prices.

**What the random forest relies on** (chart 5): mostly the 20-day volatility (shuffling it raises the error by 6.5%) and today's high-low range (+3.0%). The 5-day volatility adds nothing on top of these two, and the price-trend features matter little.

## 4. Evaluation

We used time-series cross-validation: 5 folds on the training period, each training on the past and validating on the next period, with a 5-day gap in between. Normal k-fold was not used, because shuffling days lets a model train on the future. The final test on the held-out period was run once.

| Model | Cross-validation RMSE | Test RMSE | Test vs. baseline |
|---|---|---|---|
| Baseline (this week) | 0.01185 | 0.01246 | n/a |
| Baseline (last 20 days) | 0.01016 | 0.01050 | 16% lower |
| Linear regression | 0.00921 | 0.00982 | 21% lower |
| **Random forest** | **0.00916** | **0.00977** | **22% lower** |

- **KPI met.** The random forest's error is 22% below the baseline on the test set (23% in cross-validation). The target was 10%. In yearly terms, the average error drops from 19.8 to 15.5 volatility points (chart 4).
- **The result is stable.** Both models beat the baseline in all 5 folds. The hardest fold for every model ends with the April 2025 sell-off.
- **A fairer comparison.** A second baseline, simply using the last 20 days' volatility, is already 16% better than the first. The models beat it by only 6-7% on the test set. Most of the gain comes from looking at a longer window; the other features add a smaller part.
- **Random forest vs. linear regression.** The forest wins 4 of 5 folds and the test, but only by about 0.5%. The simpler linear regression is almost as good and easier to explain.
- **Overfitting.** The linear regression shows none: its validation error is 3% above its training error, about the same as the baselines. The random forest's gap is 9%, a mild sign of overfitting, but it is still the best model on new data.
- **By cluster.** Risky stocks are 2-3 times harder to predict (high-risk cluster RMSE 0.0173 against 0.0064 for defensive stocks), but the forest beats the baseline by 20-23% in every cluster.

## 5. Limitations

- 18 large US stocks over one 5-year period. The clusters and results could differ for other stocks or years.
- Two clusters have only 2 stocks each.
- The models use past prices only. Volatility caused by news, earnings or announcements cannot be predicted this way.
- The random forest's settings were not tuned. Tuning them with cross-validation might improve it slightly.

**Charts** (see `charts/README.md`): 1 `eda_4_volatility_over_time.png`, 2 `cluster_2_groups.png`, 3 `pred_1_actual_vs_predicted.png`, 4 `final_model_comparison.png`, 5 `pred_2_feature_importance.png`.
