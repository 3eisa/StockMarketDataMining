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

## How we work

1. Pick a card from **To Do** on the board and move it to **In Progress**.
2. Before committing, switch to your own account: `iam <your-github-username>`.
3. Commit with the card number in the message, for example `Add data collection script (refs #5)`.
4. Move the card to **Review**. Someone else checks it before it goes to **Done**.
