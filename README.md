# Stock Market Data Mining

Data Mining course, Project 2.

We collect 5 years of daily prices for 15-20 stocks with the yfinance API, clean the data, build features, and store everything in SQLite. Then we group the stocks with k-means and predict next-week volatility.

**Kanban board:** https://github.com/users/3eisa/projects/2

## Team

| Member | GitHub | Role |
|---|---|---|
| Anas | @boicodingteez | Lead, research question and KPIs, final report, slides |
| Ogoluwa | @adeniranogooluwa-creator | Data acquisition (stock list, yfinance script, data source) |
| Ali | @Assembler02 | Cleaning, features, SQLite database |
| Eisa | @3eisa | Exploratory analysis, clustering, prediction, charts |

## Folders

| Folder | What goes there |
|---|---|
| `data/raw/` | Downloaded prices (not committed, run the script to get them) |
| `data/processed/` | Cleaned data and features (not committed) |
| `src/` | Python scripts: collection, cleaning, features, database |
| `notebooks/` | Exploratory analysis and modeling |
| `reports/` | Research question, data source notes, report sections |
| `charts/` | Final PNG charts for the report and slides |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then run the scripts in this order:

1. `python src/collect.py`: downloads the prices to `data/raw/prices.csv` (about 30 seconds)
2. `python src/clean.py`: removes duplicates, fills short gaps, fixes types and flags extreme moves, saves `data/processed/prices_clean.csv`
3. `python src/features.py`: builds returns, moving averages, volatility and the next-week volatility target, saves `data/processed/features.csv`
4. `python src/load_db.py`: loads everything into the SQLite database `data/stocks.db`

Then run the notebooks in this order. Each one needs files made by the steps before it. To run one without opening Jupyter: `jupyter nbconvert --to notebook --execute --inplace notebooks/<name>.ipynb`

5. `notebooks/eda.ipynb`: exploratory analysis, 4 charts
6. `notebooks/clustering.ipynb`: k-means clustering, 3 charts. Also saves `data/processed/stock_clusters.csv`
7. `notebooks/prediction.ipynb`: the 3 volatility models, 2 charts
8. `notebooks/evaluation.ipynb`: cross-validation and final test, 2 charts. Needs `stock_clusters.csv` from step 6
9. `notebooks/final_charts.ipynb`: the model comparison chart

The 5 charts for the report and slides are listed in `charts/README.md`.

## Database

`data/stocks.db` has 4 tables: `stocks` (ticker, sector), `prices_raw`, `prices_clean` and `features`. Each price table has one row per (ticker, date). Open it with `sqlite3 data/stocks.db`.

Average yearly volatility per sector:

```sql
SELECT s.sector,
       ROUND(AVG(f.vol_20) * SQRT(252) * 100, 1) AS avg_annual_vol_pct
FROM features f JOIN stocks s USING (ticker)
WHERE s.is_benchmark = 0
GROUP BY s.sector
ORDER BY avg_annual_vol_pct DESC;
```

The 5 biggest daily moves:

```sql
SELECT date, ticker, ROUND(log_return * 100, 1) AS move_pct
FROM features
WHERE extreme_move = 1
ORDER BY ABS(log_return) DESC
LIMIT 5;
```

Load a table into pandas:

```python
import sqlite3, pandas as pd
con = sqlite3.connect("data/stocks.db")
df = pd.read_sql("SELECT * FROM features WHERE ticker = 'AAPL'", con, parse_dates=["date"])
```

## How we work

1. Pick a card from **To Do** on the board and move it to **In Progress**.
2. Before committing, switch to your own account: `iam <your-github-username>`.
3. Commit with the card number in the message, for example `Add data collection script (refs #5)`.
4. Move the card to **Review**. Someone else checks it before it goes to **Done**.
