# Who carried the 2025-26 Tar Heels?

Caleb Wilson was the bigger name and averaged more points. I wanted to see whether Henri Veesaar had the better case over the whole season. This began as my final project for a sports data class (MEJO 390) and was first published as a [Flourish story](https://public.flourish.studio/story/3664729/).

## What I found

| | Games | Points | Points per game | Field goal % | True shooting % |
|---|---:|---:|---:|---:|---:|
| Henri Veesaar | 31 | 528 | 17.0 | 60.8% | 67.1% |
| Caleb Wilson | 24 | 476 | 19.8 | 57.8% | 63.7% |

True shooting counts threes and free throws as well as regular shots.

**Wilson was the better scorer per game. Veesaar gave UNC more over the season.** Wilson's last game was February 10, and Veesaar passed his point total in March.

![Running point totals for Veesaar, Wilson and Trimble](charts/02_running_points.png)

**Veesaar did more without him.** He averaged 19.3 points in the seven games he played after Wilson went out, up from 16.4 in games they played together. He also took about three more shots a game and was slightly less efficient. Seven games is a small sample.

**He was the most efficient scorer in the rotation.**

![Shots per game against true shooting percentage](charts/03_efficiency.png)

**Free throws were a weak spot for the team.** UNC made 68.2%, below the NCAA average of 72.2%, and fell short of it in 22 of 33 games. That doesn't explain the losses, though: the average was about 70% in losses and 69% in wins.

![Team free throw percentage by game against the NCAA average](charts/04_free_throws.png)

## A mistake I fixed

My first version counted rows to get games played and showed all 16 players with 33 games. ESPN's data includes a blank row for each player who sits out. The code now counts only games where a player got on the floor, which gives Wilson 24 and Veesaar 31.

## Run it

`02_analysis.R` works from the saved data, so you can run it from this folder without downloading anything:

```
Rscript 02_analysis.R
```

`01_pull_data.R` downloads the season again through [hoopR](https://github.com/sportsdataverse/hoopR). The data comes from ESPN.

**AI use:** I chose the question and the argument. Claude wrote the original code that turns ESPN's data into game logs, then helped me rebuild the project for this repo.
