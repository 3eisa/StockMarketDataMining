# Introduction, Research Question and KPIs

*Anas. Notes: `reports/research_question.md`.*

## Introduction

Stock prices move every day, but some weeks are much calmer than others. Volatility, the size of those swings, matters to anyone who holds a stock, because it measures how much the value can change in a short time. This project follows the data mining pipeline from start to finish on public stock data: we collect five years of daily prices, clean them, build features, store everything in a database, group the stocks by how they behave, and try to predict how volatile each stock will be next week.

## Research question

We asked two questions:

1. Can features built from past prices (returns, moving averages, recent volatility) predict a stock's volatility over the next week better than a simple baseline?
2. Do the stocks fall into clear groups based on how they move, in terms of return, risk and link to the market?

Next-week volatility is the standard deviation of daily log returns over the next 5 trading days. The baseline assumes next week's volatility will equal this week's. A model is only useful if it beats that guess, because the guess costs nothing.

## KPIs

We set four targets before starting the analysis, so the results could be judged against them later.

| KPI | Target | Result | Met? |
|---|---|---|---|
| Data completeness after cleaning | At least 95% of trading days for every stock, no duplicate rows | 100%: all 19 tickers have all 1,254 trading days, 0 duplicates | Yes |
| Prediction error | Best model's RMSE at least 10% below the baseline, measured with time-series cross-validation | Random forest: 23% lower in cross-validation, 22% lower on the test period | Yes |
| Cluster quality | Silhouette score of 0.3 or higher, and each cluster describable in one sentence | 0.37 with k = 4; the clusters are defensive, market-like, high risk and struggling stocks | Yes |
| Reproducibility | One person can rebuild the data, database and results from the code | Starting from the downloaded prices, a fresh copy of the repository rebuilt every table and all 12 charts, and the charts came out identical | Yes |

## Scope

The study covers 18 large US stocks, three from each of six sectors, plus the S&P 500 as a market benchmark. It uses five years of daily prices (December 2021 to November 2026) from the yfinance API. The methods are k-means clustering for the first question, and linear regression and a random forest for the second.

Trading strategies and investment advice are outside the scope, and so are intraday prices, news and sentiment data. The project had to work within the limits of a free data source, so requests were kept slow, and it was done by four people in five weeks.

## How we worked

Each member owned one part of the pipeline: Ogoluwa collected the data, Ali cleaned it and built the features and database, Eisa did the analysis and modeling, and Anas set the research question and KPIs and put the report together. All code is in one GitHub repository. Work was tracked on a Kanban board with five columns (Backlog, To Do, In Progress, Review, Done), and the rule was that a card moves to Done only after someone other than its owner has reviewed it. Every commit refers to its card number, so each result can be traced back to the task that produced it.
