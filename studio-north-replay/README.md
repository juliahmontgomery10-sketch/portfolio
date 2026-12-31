# Studio North replay dashboard

**[Open the live dashboard](https://juliahmontgomery10-sketch.github.io/portfolio/studio-north-replay/)**

Reports show what a company knows today. This dashboard shows what it could have known at the time. Pick any month from January 2024 to December 2025 and every number uses only the data that existed by the end of that month.

![Screenshot of the dashboard set to December 2025](charts/dashboard.png)

## What it shows

1. **Retention:** what share of each month's new customers are still paying
2. **Customer mix:** which channel people came from and what they needed
3. **Newer against older customers:** whether recent customers are worth more
4. **Payback:** whether each group earns back what it cost to acquire
5. **Channel decision:** where the next marketing dollar should go

## What I learned from it

- **Newer customers were a better deal.** People who joined in January to June 2025 cost $22 less to acquire than those who joined a year earlier. After six months they were $45.80 ahead of their acquisition cost, while the earlier group was still $1.16 behind.
- **What customers want matters more than the channel.** Customers who joined to build a skill were worth more than the cost of winning them: $130 more through partners and $60 more through search. Customers who joined to save time lost money in both channels.
- **Timing matters.** The channel ranking wasn't available until tests closed in July 2025, so a confident call before then would have been a guess.

These are 12-month values, and part of each one is a forecast.

## How it was built

- `replay.py` filters the data to each month, then refits the forecasting model on that data alone
- `build_dashboard.py` combines the 24 months into one page
- `dashboard_template.html` is the design and interaction code
- `index.html` is the finished dashboard

The Python files are here to show the method. Running them needs the class project's saved output, which isn't included. The dashboard itself needs nothing else.

**Credit:** The data, forecasting model and original report come from [customer-economics-lab](https://github.com/longxiutian/customer-economics-lab) by Longxiu Tian, used under its MIT license (`LICENSE-customer-economics-lab`).

**AI use:** I built the replay and dashboard with Claude.
