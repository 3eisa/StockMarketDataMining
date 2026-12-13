# Charts

## Final 5 charts for the report and slides

Use these in this order. Each one tells one step of the story; the caption can be copied as is.

| # | File | Pipeline step | Caption |
|---|---|---|---|
| 1 | `eda_4_volatility_over_time.png` | Exploration | Volatility comes in waves: calm and stormy periods last for weeks. The median stock ranged from 15% (Apr 2024) to 56% (Apr 2025). This is why past volatility can help predict next week's. |
| 2 | `cluster_2_groups.png` | Clustering | K-means (k = 4) splits the 18 stocks into defensive, market-like, high-risk and struggling groups. The groups only partly follow sectors. |
| 3 | `pred_1_actual_vs_predicted.png` | Prediction | The baseline ("same as this week") is always a week late. The random forest stays closer to each stock's normal level, but cannot foresee sudden jumps such as NVDA in November 2026. |
| 4 | `final_model_comparison.png` | Evaluation | On the test period (Dec 2025 to Nov 2026), the random forest's error is 22% lower than the baseline's. A simple 20-day average already gets 16% of the way. |
| 5 | `pred_2_feature_importance.png` | Interpretation | The forest relies mostly on the last 20 days' volatility and today's high-low range. Price trends add little. |

## Extra charts (appendix or backup slides)

| File | Shows |
|---|---|
| `eda_1_growth_by_sector.png` | Growth of $100 per stock, by sector |
| `eda_2_daily_return_spread.png` | Daily return spread per stock, calmest to wildest |
| `eda_3_correlation_heatmap.png` | Correlation of daily returns; same-sector stocks move together |
| `cluster_1_choose_k.png` | Elbow and silhouette score for k = 2 to 6 |
| `cluster_3_profiles.png` | Average return, volatility, drawdown and beta per cluster |
| `eval_1_cv_folds.png` | Cross-validation error in each of the 5 time periods |
| `eval_2_train_vs_validation.png` | Training vs. validation error (overfitting check) |

## Where each chart comes from

| Prefix | Notebook |
|---|---|
| `eda_` | `notebooks/eda.ipynb` |
| `cluster_` | `notebooks/clustering.ipynb` |
| `pred_` | `notebooks/prediction.ipynb` |
| `eval_` | `notebooks/evaluation.ipynb` |
| `final_` | `notebooks/final_charts.ipynb` |

All charts share one style: the same fonts and quiet gridlines, blue for the main result, and a fixed color order that was checked for color-blind readers. Charts with several colors also use direct labels or marker shapes, so color is never the only cue.
