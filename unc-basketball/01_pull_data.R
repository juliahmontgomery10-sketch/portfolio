# Pulls the 2025-26 season from ESPN through hoopR and saves two small files.
# Run from the unc-basketball folder. Only needed to refresh the data:
# 02_analysis.R works from the saved files.
# install.packages(c("hoopR", "dplyr", "readr"))

library(hoopR)
library(dplyr)
library(readr)

# hoopR names a season by the year it ends, so 2026 means 2025-26
player_box <- load_mbb_player_box(seasons = 2026)
team_box   <- load_mbb_team_box(seasons = 2026)

# One row per UNC player per game. Players who sat out have blank stats.
unc_games <- player_box %>%
  filter(team_short_display_name == "North Carolina") %>%
  arrange(game_date, desc(minutes)) %>%
  mutate(
    result  = ifelse(team_winner, "W", "L"),
    matchup = paste(ifelse(home_away == "home", "vs", "@"), opponent_team_location)
  ) %>%
  select(
    game_date, matchup, result, team_score, opponent_team_score,
    player = athlete_display_name, position = athlete_position_abbreviation, starter,
    min = minutes, pts = points, reb = rebounds,
    oreb = offensive_rebounds, dreb = defensive_rebounds,
    ast = assists, stl = steals, blk = blocks, tov = turnovers, pf = fouls,
    fgm = field_goals_made, fga = field_goals_attempted,
    fg3m = three_point_field_goals_made, fg3a = three_point_field_goals_attempted,
    ftm = free_throws_made, fta = free_throws_attempted
  )

# National free throw average: total makes over total attempts
ncaa_ft <- team_box %>%
  summarise(
    ftm = sum(free_throws_made, na.rm = TRUE),
    fta = sum(free_throws_attempted, na.rm = TRUE)
  ) %>%
  mutate(ft_pct = ftm / fta)

write_csv(unc_games, "data/unc_player_game_logs_2025_26.csv", na = "")
write_csv(ncaa_ft, "data/ncaa_free_throws_2025_26.csv")
