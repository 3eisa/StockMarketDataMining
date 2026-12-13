# Analysis and Modeling

*Eisa. Exploratory analysis, clustering, prediction and evaluation. Notebooks: `eda.ipynb`, `clustering.ipynb`, `prediction.ipynb`, `evaluation.ipynb`.*

## 1. Exploratory analysis

We looked at the cleaned prices of the 18 stocks before building any model.

Returns differ a lot, even inside a sector. Over the five years, $100 became $487 in NVDA but $69 in PFE, while the S&P 500 turned $100 into $163. The size of the daily swings also varies: daily volatility ranges from 1.1% for KO to 3.7% for TSLA, and the calmest stocks are consumer staples and healthcare (KO, JNJ, PG) plus MCD.

Extreme days are far more common than a bell curve predicts. 107 stock-days moved more than 4 standard deviations, where a normal distribution would expect about 1.4. Daily returns have fat tails.

Stocks in the same sector move together. Their average correlation is 0.51, against 0.19 for stocks in different sectors, and the energy stocks (0.82 to 0.85) and the large banks (0.80 for JPM and BAC) are the most tightly linked.

Volatility comes in waves (chart 1). Calm and stormy periods last for weeks, and the median stock's volatility ranged from 15% a year in April 2024 to 56% in April 2025. This week's volatility has a correlation of 0.43 with next week's, which is what makes prediction possible.

## 2. Clustering: which stocks behave alike?

We described each stock with four numbers over the five years: yearly return, yearly volatility, maximum drawdown (the worst fall from a peak) and beta (how strongly it follows the S&P 500). The numbers were standardized first, because k-means measures distance and would otherwise be dominated by the largest values.

We tried k = 2 to 6. The elbow plot has no sharp bend, so the silhouette score decided. k = 2 scored highest (0.47), but it only separated the three wildest stocks from the rest. k = 4 had the next-best score, 0.37, above our KPI of 0.3, and gave groups that are easy to describe. From k = 5 on, clusters with a single stock appeared, which is too fine for 18 stocks.

| Cluster | Stocks | Profile |
|---|---|---|
| Defensive | CVX, JNJ, KO, MCD, PG, WMT, XOM | Calm (21% volatility), barely follow the market (beta 0.30), smallest falls (-23%), +15% a year |
| Market-like | AAPL, AMZN, BAC, COP, GS, JPM, MSFT | Move about one-for-one with the market (beta 1.04), 29% volatility |
| High risk, high beta | NVDA, TSLA | Double the market's moves (beta 2.14), 56% volatility, falls of up to -69% |
| Struggling | PFE, UNH | Lost money (-5% a year) with deep falls (-60%) but a low beta (0.40), so their losses came from their own problems more than from the market |

The clusters partly follow sectors. All three banks are market-like and all three consumer staples are defensive, but energy and healthcare are each split across two clusters (chart 2), so a stock's sector does not fully predict how it behaves.

## 3. Predicting next-week volatility

The target is the standard deviation of daily log returns over the next 5 trading days. Each stock and day has 9 features: returns, the price relative to its moving averages, 5- and 20-day volatility, a volume ratio and the day's high-low range.

The data was split by date. The models train on February 2022 to December 2025 and are tested on the last 20% of days, December 2025 to November 2026. The 5 days before the split were left out so that no training target uses test prices, and the features were standardized with the training data only.

We compared three models. The baseline says next week's volatility will equal this week's; it learns nothing, and a useful model has to beat it. Linear regression predicts with a weighted sum of the features. The random forest averages 300 decision trees, each leaf needing at least 50 days to limit overfitting. Its settings were chosen by hand and not tuned, so the test period played no part in any choice.

The baseline is always a week late: its line is the actual volatility shifted one week to the right (chart 3). The models predict smoother values that stay closer to each stock's normal level, which lowers the error. They still miss sudden jumps such as NVDA's in November 2026, which nothing in the past prices signaled.

The random forest relies mostly on the 20-day volatility (shuffling it raises the error by 6.5%) and on today's high-low range (+3.0%), as chart 5 shows. The 5-day volatility adds nothing on top of these two, and the price-trend features matter little.

## 4. Evaluation

We used time-series cross-validation: five folds on the training period, each training on the past and validating on the period after it, with a 5-day gap in between. Normal k-fold was not used, because shuffling the days would let a model train on the future. The final test on the held-out period was run once.

| Model | Cross-validation RMSE | Test RMSE | Test vs. baseline |
|---|---|---|---|
| Baseline (this week) | 0.01185 | 0.01246 | n/a |
| Baseline (last 20 days) | 0.01016 | 0.01050 | 16% lower |
| Linear regression | 0.00921 | 0.00982 | 21% lower |
| Random forest | 0.00916 | 0.00977 | 22% lower |

The random forest met the KPI. Its error is 22% below the baseline on the test set and 23% below it in cross-validation, against a target of 10%. In yearly terms, the average error drops from 19.8 to 15.5 volatility points (chart 4). Both models beat the baseline in all five folds. The hardest fold for every model ends with the April 2025 sell-off.

A second baseline puts this in perspective. Simply using the last 20 days' volatility is already 16% better than the first baseline, and the models beat it by only 6% to 7% on the test set. Most of the gain comes from looking at a longer window, and the other features add a smaller part.

The random forest wins four of the five folds and the test, but only by about 0.5% over linear regression, which is almost as good and easier to explain. Linear regression shows no overfitting: its validation error is 3% above its training error, about the same as for the baselines. The random forest's gap is 9%, a mild sign of overfitting, but it is still the best model on new data.

Risky stocks are two to three times harder to predict. The RMSE is 0.0173 for the high-risk cluster against 0.0064 for the defensive one. Even so, the random forest beats the baseline by 20% to 23% in every cluster.

## 5. Limitations

The study covers 18 large US stocks over one five-year period, so the clusters and results could differ for other stocks or years, and two of the clusters have only two stocks each. The models see past prices only, so they cannot predict volatility caused by news, earnings or announcements. The random forest's settings were not tuned; tuning them with cross-validation might improve it slightly.

Charts (listed in `charts/README.md`): 1 `eda_4_volatility_over_time.png`, 2 `cluster_2_groups.png`, 3 `pred_1_actual_vs_predicted.png`, 4 `final_model_comparison.png`, 5 `pred_2_feature_importance.png`.
