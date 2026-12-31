# Julia Montgomery: data projects

I'm a master's student at UNC Chapel Hill, finishing an M.S. in Management in May 2027. I use data to work out what is going on with customers and audiences, then explain it clearly.

| Project | Question | Tools |
|---|---|---|
| [Customer value forecast](customer-ltv-forecast) | How much profit will a subscription business's current customers bring in next year? | Python, pandas, SciPy |
| [Studio North replay dashboard](studio-north-replay) | What could a company have known about its customers each month? | JavaScript, Python, DuckDB |
| [FOX Sports World Cup survey](fox-sports-survey) | What would get students to watch the World Cup? | Qualtrics, R, ggplot2 |
| [Tar Heels scoring analysis](unc-basketball) | Who carried UNC men's basketball in 2025-26? | R, dplyr, ggplot2, hoopR, Flourish |

## Customer value forecast

A class assignment where I built our team's entry with Claude. It predicts 2026 profit from about 5,700 customers of a subscription business. My professor scored our error at 4.68%, lower than the 5.13% for his own benchmark model. In my earlier tests on past data, it averaged 4.2%, compared with 28.5% for the example model provided with the assignment. The main finding for a marketer: why someone joined predicts whether they stay, and their demographics don't.

![Bar chart of forecast error for five models. The example model is at 28.5% and the final model is at 4.2%.](customer-ltv-forecast/charts/01_forecast_error.png)

## Studio North replay dashboard

An interactive dashboard for the same subscription business. Pick any month from January 2024 to December 2025 to see only what the company could have known then: who was staying, whether new customers were paying back their cost and where to spend next.

[![Screenshot of the replay dashboard set to December 2025](studio-north-replay/charts/dashboard.png)](studio-north-replay)

## FOX Sports World Cup survey

Survey research behind my team's first-place campaign for FOX Sports. Almost no one knew about the network's community work, but fixing that wouldn't have brought in many viewers. The national team would.

![Bar chart of what would make people more likely to watch the World Cup. National team leads at 76% and nonprofit engagement is last at 10%.](fox-sports-survey/charts/01_world_cup_drivers.png)

## Tar Heels scoring analysis

Caleb Wilson scored more per game, but Henri Veesaar finished with more points, shot more efficiently and took on more of the offense once Wilson was hurt.

![Line chart of running point totals. Wilson leads until his last game in February, then Veesaar passes him in March.](unc-basketball/charts/02_running_points.png)

## How I use AI

I use Claude to write and debug code. Each project page says where.
