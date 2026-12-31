# Customer value forecast

**Full code:** [studio-north-faq8-team](https://github.com/juliahmontgomery10-sketch/studio-north-faq8-team)

Studio North is the subscription business used in a class forecasting challenge. My professor provided the data and instructions. I built our team's entry with Claude. The task was to use customer records through December 2025 to predict how much profit (contribution) existing customers would generate in 2026.

**My forecast: $1,050,473.**

**Result:** My professor scored our error at 4.68%, lower than the 5.13% for his own benchmark model.

## What I found

**Why people joined matters most.** Members who joined to save time had twice the churn odds of members who joined to build a skill. Members who came from search had 1.2 times the churn odds of members who came through a partner. Age, household type and region made no clear difference.

![Churn odds by customer group. Joined to save time is 2.01x and came from search is 1.20x. Age, household, region and plan are all close to 1.](charts/02_churn_drivers.png)

**Premium members are worth more, but not because they stay longer.** They bring in $39.71 a month in contribution, against $22.23 for standard members. Once time as a member is accounted for, their churn is about the same.

For a marketing team, this points to partner channels and "build a skill" messaging. These are patterns in past data, not proof that changing the message would change behavior, so I would test it first.

## How the model works

1. **Retention:** New members cancel at higher rates than long-time members. The model (a shifted beta-geometric) lets churn fall the longer someone stays, instead of assuming one rate for everyone.
2. **Profit per member:** Two versions estimate this differently. One follows the overall trend. The other builds it up from plan prices, upgrades, add-ons and costs.
3. **Final forecast:** The average of the two versions.

## How I tested it

I hid the most recent 12, 6 and 3 months of data in turn, forecast them and compared the results with what happened.

![Forecast error by model, falling from 28.5% for the example model to 4.2% for the final one.](charts/01_forecast_error.png)

## Limits

- I compared more than 30 model versions on the same three tests, so the 4.2% from my own testing is a little optimistic. My professor's 4.68% is the better measure.
- The forecast assumes add-on and upgrade trends continue. Without them, the total drops 5.8% to $989,213.

## In this folder

- `results/`: test scores, scenarios and customer group results copied from the full project
- `make_charts.py`: draws the two charts (`pip install -r requirements.txt`, then `python make_charts.py`)

**AI use:** Claude wrote the model code with me, and I used UNC's course AI tool to review the design. The forecast itself runs without any AI.
