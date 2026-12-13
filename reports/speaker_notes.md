# Speaker notes

Notes for each slide of the presentation, in order.

## 1. Stock Market Data Mining

Speaker: Anas.

- Welcome everyone. Introduce the four of us and our roles: Ogooluwa collected the data, Ali cleaned it and built the features and database, Eisa did the analysis and models, Anas led the project and the report.
- One sentence on the topic: we took five years of daily stock prices and went through the full data mining pipeline, from the API to a prediction.

## 2. Can past prices predict next week’s volatility?

Speaker: Anas.

- Volatility means how much a price swings. High volatility means more risk.
- Our target: the standard deviation of daily log returns over the next 5 trading days.
- A model only counts if it beats the baseline, which assumes next week equals this week.
- Our success targets (KPIs): at least 95% of trading days present after cleaning; best model at least 10% better than the baseline in cross-validation; silhouette score of 0.3 or higher for the clusters; everything rebuildable from the code. We come back to these at the end.

## 3. Six steps from API to prediction

Speaker: Anas.

- Walk through the six steps in one breath each; the next slides go into each one.
- How we worked: one GitHub repository, a Kanban board (Backlog, To Do, In Progress, Review, Done), and every commit linked to its task.
- Hand over to Ogooluwa for the data.

## 4. 18 stocks, 6 sectors, 5 years

Speaker: Ogooluwa.

- Why 3 per sector: so the clustering has real differences to find. Examples: AAPL, MSFT, NVDA in technology; XOM, CVX, COP in energy.
- Source: Yahoo Finance through the yfinance Python library. Fixed dates, so every run downloads the same five years.
- We collected open, high, low, close, adjusted close and volume. We use the adjusted close, which corrects for dividends and stock splits.
- The S&P 500 is only used to measure how closely each stock follows the market (beta). It is not clustered or predicted.
- Terms of use: personal, non-commercial use only. The script downloads one ticker at a time, waits 1 second between requests and retries at most 3 times, about 20 requests per run. Raw data is not shared in the repository.
- Hand over to Ali for cleaning.

## 5. Clean data, and the extreme days stay

Speaker: Ali.

- Checks we ran: duplicates, missing trading days, zero volume, zero or negative prices, a high below the open or close. The raw data was in good shape, but the script would catch these in a future download.
- The zero-volume day was the S&P 500 on 24 May 2023. Gaps are filled from the previous day, at most 3 days in a row. Only forward, so no future information leaks in.
- Outliers: a return more than 5 standard deviations from the stock’s average day. A move counts as a data error if the next day undoes at least 70% of it. None did.
- Examples of real events: the sell-off on 3 April 2025, the rebound on 9 April 2025, UNH falling 22% on 17 April 2025.
- We kept them because we are predicting volatility, and these days are exactly what volatility is about.

## 6. Features built from past prices only

Speaker: Ali.

- Every feature on a day uses only prices up to that day’s close. Only the target looks forward.
- We tested it: changing all prices after day 500 did not change any feature up to day 500.
- The first 49 days of each stock are dropped because the 50-day average does not exist yet. That leaves 22,895 rows.
- The models use 9 features, standardized with the mean and standard deviation of the training data only.
- The database keeps both raw and clean prices, so you can check the effect of cleaning with one query. After loading, row counts are compared with the source files.
- Hand over to Eisa for the analysis.

## 7. Volatility comes in waves

Speaker: Eisa.

- Returns differ a lot: $100 in NVDA grew to $487, in PFE it fell to $69, in the S&P 500 it grew to $163.
- Daily volatility goes from 1.1% (KO) to 3.7% (TSLA).
- Extreme days are much more common than a normal distribution predicts: 107 moves beyond 4 standard deviations, against about 1.4 expected.
- Same-sector stocks move together: average correlation 0.51, against 0.19 across sectors.
- Main point of the chart: calm and stormy periods last for weeks. That is why predicting next week is possible at all.

## 8. Moving averages hint at risk

Speaker: Eisa.

- The course task asks us to analyze volatility and moving averages, so this slide is the moving-average part.
- Days above the 50-day average range from 46% for PFE to 70% for WMT, which matches their weak and strong trends.
- Below the average, the next week tends to be rougher. Far from the average (more than 10%, which happens on 14% of days), it is clearly rougher.
- But per single day, the correlation with next-week volatility is only around -0.1 for the 5, 20 and 50-day averages. So the model will barely use them, as we’ll see.

## 9. Four kinds of stock

Speaker: Eisa.

- Each stock is described by 4 numbers: yearly return, yearly volatility, maximum drawdown (worst fall from a peak) and beta (how much it follows the S&P 500). Standardized, because k-means uses distance.
- We tried k = 2 to 6. k = 2 had the best silhouette (0.47) but only split off the three wildest stocks. k = 4 scored 0.37, above our 0.3 target, and gives groups you can describe.
- Defensive: 21% volatility, beta 0.30, smallest falls (-23%), +15% a year.
- Market-like: beta 1.04, 29% volatility.
- High risk: beta 2.14, 56% volatility, falls up to -69%.
- Struggling: -5% a year, falls of -60%, beta 0.40.
- Sectors only partly match: all banks are market-like and all staples defensive, but energy and healthcare are split across two clusters.

## 10. The baseline is always one week late

Speaker: Eisa.

- Split by date, never shuffled. 5 days left out before the test period, so no training target uses test prices.
- The random forest settings were chosen by hand, not tuned on the test period.
- In the chart: the orange baseline line is just the actual line shifted one week to the right. The blue random forest line is smoother and stays near each stock’s normal level, which lowers the error.
- It still misses sudden jumps like NVDA in November 2026: nothing in past prices signaled it.

## 11. 22% lower error than the baseline

Speaker: Eisa.

- This is the main answer to the research question: yes, past prices predict next-week volatility better than the baseline.
- In yearly terms the average error drops from 19.8 to 15.5 volatility points.
- Both models beat the baseline in all five cross-validation folds.
- Be honest about the size: the random forest is only about 0.5% better than linear regression.

## 12. Most of the gain comes from a longer window

Speaker: Eisa.

- Evaluation method: time-series cross-validation with 5 folds. Each fold trains on the past and validates on the period after it, with a 5-day gap. Normal k-fold would shuffle days and let the model train on the future.
- The final test on the held-out period was run once.
- We added a second, stronger baseline: plain 20-day volatility. It already gets 16% of the way. The models beat it by 6% to 7%.
- Overfitting: linear regression’s validation error is 3% above its training error, the random forest’s gap is 9%. Mild, and it is still the best on new data.

## 13. Recent volatility matters most

Speaker: Eisa.

- How to read it: we shuffle one feature and see how much worse the error gets.
- 20-day volatility (+6.5%) and the daily high-low range (+3.0%) do most of the work.
- Moving averages add little: the 50-day one +0.7%, the 5 and 20-day ones 0.1% or less. The volatility features already carry the same information.
- By cluster: risky stocks are harder (error 0.0173 for high risk against 0.0064 for defensive), but the random forest beats the baseline by 20% to 23% in every cluster.
- Hand back to Anas for the conclusion.

## 14. All four targets met

Speaker: Anas.

- Answer both questions in one sentence each:
- 1. Past prices predict next-week volatility 22% better than the baseline, mostly through the 20-day volatility and the daily range.
- 2. The stocks form four groups (defensive, market-like, high risk, struggling) that only partly follow their sectors.
- Moving averages: prices far from the 50-day average are followed by rougher weeks, but they add little once recent volatility is known.
- Limitations: only 18 large US stocks and one five-year period, and two clusters have just two stocks. Models use past prices only, so news-driven jumps are missed. The random forest was not tuned; tuning with cross-validation might help slightly.

## 15. Questions?

Speaker: Anas.

- Thank the audience and open questions.
- Who answers what: data source and collection, Ogooluwa; cleaning, features and database, Ali; analysis, clustering and models, Eisa; project setup and overall results, Anas.
