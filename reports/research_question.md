# Research Question and KPIs

## Research question

1. Can features built from past prices (returns, moving averages, recent volatility) predict a stock's volatility over the next week better than a simple baseline?
2. Do the stocks fall into clear groups based on how they move (return, risk, link to the market)?

**Next-week volatility** means the standard deviation of daily log returns over the next 5 trading days.

**Baseline** means "next week's volatility equals this week's volatility". A model is only useful if it beats this.

## KPIs and success criteria

| KPI | Target | Owner |
|---|---|---|
| Data completeness after cleaning | At least 95% of trading days present for every stock, 0 duplicate rows | Ali |
| Prediction error | Best model's RMSE is at least 10% lower than the baseline, measured with time-series cross-validation | Eisa |
| Cluster quality | Silhouette score of 0.3 or higher, and every cluster can be described in one sentence | Eisa |
| Reproducibility | One person can rebuild the data, database and results from the scripts in `src/` | Everyone |

## Scope

- 15-20 US stocks from different sectors, plus one market index for comparison
- 5 years of daily prices from the yfinance API
- Methods: k-means clustering, linear regression and random forest

## Out of scope

- Trading strategies or investment advice
- Intraday prices, news or sentiment data

## Constraints

- Free API: keep requests slow and follow Yahoo's terms of use (educational use)
- 5 weeks, 4 people
