# Who carried the 2025-26 Tar Heels? Makes the season table and four charts.
# Run from the unc-basketball folder.
# install.packages(c("dplyr", "ggplot2", "readr", "scales"))

library(dplyr)
library(ggplot2)
library(readr)

carolina <- "#4B9CD3"
navy     <- "#13294B"
grey     <- "#C3C7CC"
credit   <- "Source: ESPN via hoopR"

games <- read_csv("data/unc_player_game_logs_2025_26.csv", show_col_types = FALSE)
ncaa  <- read_csv("data/ncaa_free_throws_2025_26.csv", show_col_types = FALSE)

theme_unc <- theme_classic(base_size = 13) +
  theme(
    plot.title = element_text(face = "bold", color = navy),
    plot.title.position = "plot",
    plot.subtitle = element_text(color = "grey35"),
    plot.caption = element_text(color = "grey45"),
    axis.line.y = element_blank(),
    axis.ticks = element_blank()
  )

save_chart <- function(name) {
  ggsave(paste0("charts/", name, ".png"), width = 8.5, height = 5, dpi = 160, bg = "white")
}

# --- Season table -----------------------------------------------------------
# ESPN lists every rostered player for every game, so n() alone would credit
# everyone with 33 games. Keep only rows where the player got on the floor.
played <- games %>% filter(!is.na(min), min > 0)

season <- played %>%
  group_by(player) %>%
  summarise(
    games = n(),
    mpg   = mean(min),
    ppg   = mean(pts),
    rpg   = mean(reb),
    pts   = sum(pts),
    fga   = sum(fga),
    fta   = sum(fta),
    fg_pct = sum(fgm) / sum(fga),
    .groups = "drop"
  ) %>%
  # True shooting: points per shooting chance, counting threes and free throws
  mutate(ts_pct = pts / (2 * (fga + 0.44 * fta))) %>%
  arrange(desc(pts))

season %>%
  mutate(across(c(mpg, ppg, rpg), ~ round(.x, 1)),
         across(c(fg_pct, ts_pct), ~ round(.x, 3))) %>%
  write_csv("data/unc_season_summary_2025_26.csv")

# --- Chart 1: total points --------------------------------------------------
season %>%
  slice_max(pts, n = 8) %>%
  ggplot(aes(x = pts, y = reorder(player, pts), fill = player == "Henri Veesaar")) +
  geom_col(width = 0.7) +
  geom_text(aes(label = pts), hjust = -0.25, color = "grey25") +
  scale_fill_manual(values = c("TRUE" = carolina, "FALSE" = grey), guide = "none") +
  scale_x_continuous(expand = expansion(mult = c(0, 0.1)), breaks = NULL) +
  labs(
    title = "Veesaar scored the most points for the Tar Heels",
    subtitle = "Total points in 2025-26, top eight scorers",
    x = NULL, y = NULL, caption = credit
  ) +
  theme_unc +
  theme(axis.line.x = element_blank())
save_chart("01_total_points")

# --- Chart 2: running total -------------------------------------------------
# Missed games count as zero, so a flat line means the player was out
last_wilson <- played %>% filter(player == "Caleb Wilson") %>% pull(game_date) %>% max()

running <- games %>%
  filter(player %in% c("Henri Veesaar", "Caleb Wilson", "Seth Trimble")) %>%
  arrange(player, game_date) %>%
  group_by(player) %>%
  mutate(total = cumsum(coalesce(pts, 0))) %>%
  ungroup()

ggplot(running, aes(x = game_date, y = total, color = player)) +
  geom_vline(xintercept = last_wilson, linetype = "dashed", color = "grey60") +
  annotate("text", x = last_wilson - 2, y = 60, label = "Wilson's last game",
           hjust = 1, color = "grey35", size = 3.8) +
  geom_line(linewidth = 1.1) +
  geom_text(
    data = filter(running, game_date == max(game_date)),
    aes(label = paste(player, total)), hjust = 0, nudge_x = 2, size = 4, color = "grey20"
  ) +
  scale_color_manual(
    values = c("Henri Veesaar" = carolina, "Caleb Wilson" = navy, "Seth Trimble" = "#9AA0A6"),
    guide = "none"
  ) +
  scale_x_date(date_labels = "%b", date_breaks = "1 month",
               expand = expansion(mult = c(0.02, 0.27))) +
  labs(
    title = "Wilson led until he got hurt, then Veesaar passed him",
    subtitle = "Running point total by game date",
    x = NULL, y = NULL, caption = credit
  ) +
  theme_unc
save_chart("02_running_points")

# --- Chart 3: volume and efficiency -----------------------------------------
season %>%
  filter(games >= 20, mpg >= 10) %>%
  mutate(fga_pg = fga / games) %>%
  ggplot(aes(x = fga_pg, y = ts_pct, color = player == "Henri Veesaar")) +
  geom_point(size = 4) +
  geom_text(aes(label = player, vjust = ifelse(player == "Jonathan Powell", 2.1, -1.1)),
            color = "grey20", size = 3.8) +
  scale_color_manual(values = c("TRUE" = carolina, "FALSE" = "#9AA0A6"), guide = "none") +
  scale_x_continuous(limits = c(3, 13.5)) +
  scale_y_continuous(labels = scales::percent_format(accuracy = 1), limits = c(0.44, 0.70)) +
  labs(
    title = "Veesaar was the most efficient scorer in the rotation",
    subtitle = "True shooting percentage and shots per game, players averaging 10 or more minutes",
    x = "Field goal attempts per game", y = "True shooting", caption = credit
  ) +
  theme_unc
save_chart("03_efficiency")

# --- Chart 4: team free throws by game --------------------------------------
team_ft <- played %>%
  group_by(game_date, matchup, result) %>%
  summarise(ft_pct = sum(ftm) / sum(fta), .groups = "drop") %>%
  mutate(below = ft_pct < ncaa$ft_pct)

season_ft <- sum(played$ftm) / sum(played$fta)
n_below   <- sum(team_ft$below)

ggplot(team_ft, aes(x = game_date, y = ft_pct, fill = below)) +
  geom_hline(yintercept = ncaa$ft_pct, color = navy, linetype = "dashed") +
  geom_point(shape = 21, size = 4, color = "white") +
  annotate("text", x = max(team_ft$game_date) + 4, y = ncaa$ft_pct,
           label = paste0("NCAA average\n", scales::percent(ncaa$ft_pct, 0.1)),
           hjust = 0, color = navy, size = 3.8) +
  scale_fill_manual(values = c("TRUE" = grey, "FALSE" = carolina), guide = "none") +
  scale_x_date(date_labels = "%b", date_breaks = "1 month",
               expand = expansion(mult = c(0.03, 0.2))) +
  scale_y_continuous(labels = scales::percent_format(accuracy = 1), limits = c(0.4, 1)) +
  labs(
    title = paste("UNC shot free throws below the NCAA average in", n_below, "of", nrow(team_ft), "games"),
    subtitle = paste0("Team free throw percentage by game. Season: ", scales::percent(season_ft, 0.1)),
    x = NULL, y = NULL, caption = credit
  ) +
  theme_unc
save_chart("04_free_throws")

# --- Numbers quoted in the README -------------------------------------------
print(season, n = 8)
with_wilson <- played %>% filter(player == "Caleb Wilson") %>% pull(game_date)
played %>%
  filter(player == "Henri Veesaar") %>%
  group_by(wilson_played = game_date %in% with_wilson) %>%
  summarise(games = n(), ppg = mean(pts), shots = mean(fga),
            ts = sum(pts) / (2 * (sum(fga) + 0.44 * sum(fta)))) %>%
  print()
team_ft %>% group_by(result) %>% summarise(games = n(), avg_ft = mean(ft_pct)) %>% print()
cat("UNC FT", season_ft, "NCAA FT", ncaa$ft_pct, "below in", n_below, "\n")
