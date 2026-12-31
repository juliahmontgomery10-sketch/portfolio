# Draws the two README charts from the survey totals.
# Run from the fox-sports-survey folder.
# install.packages(c("dplyr", "ggplot2", "readr", "scales"))

library(dplyr)
library(ggplot2)
library(readr)

carolina <- "#4B9CD3"
navy     <- "#13294B"
grey     <- "#C3C7CC"
credit   <- "Source: MEJO 466 team survey, March 2026, 103 sports viewers"

survey <- read_csv("data/survey_results.csv", show_col_types = FALSE) %>%
  mutate(share = count / base)

theme_survey <- theme_minimal(base_size = 13) +
  theme(
    plot.title = element_text(face = "bold", color = navy),
    plot.title.position = "plot",
    plot.subtitle = element_text(color = "grey35"),
    plot.caption = element_text(color = "grey45"),
    strip.text = element_text(face = "bold", hjust = 0, color = navy),
    panel.grid = element_blank(),
    axis.text.x = element_blank()
  )

# Chart 1: what would bring people to the World Cup
survey %>%
  filter(question == "What would make you more likely to watch the World Cup? (select all)") %>%
  ggplot(aes(x = share, y = reorder(option, share), fill = option == "National team")) +
  geom_col(width = 0.65) +
  geom_text(aes(label = scales::percent(share, 1)), hjust = -0.25, color = "grey25") +
  scale_fill_manual(values = c("TRUE" = carolina, "FALSE" = grey), guide = "none") +
  scale_x_continuous(expand = expansion(mult = c(0, 0.1))) +
  labs(
    title = "The national team is the draw. Nonprofit work isn't.",
    subtitle = "What would make you more likely to watch the World Cup? (select all)",
    x = NULL, y = NULL, caption = credit
  ) +
  theme_survey
ggsave("charts/01_world_cup_drivers.png", width = 8.5, height = 4.4, dpi = 160, bg = "white")

# Chart 2: using a platform against preferring it
platforms <- c("ESPN", "Streaming websites", "NBC Sports", "FOX Sports", "CBS Sports")
survey %>%
  filter(question %in% c("What platforms do you use to watch sports? (select all)",
                         "What platform do you use most to watch sports?"),
         option %in% platforms) %>%
  mutate(
    panel = factor(ifelse(grepl("most", question), "Use most", "Use at all"),
                   levels = c("Use at all", "Use most")),
    option = factor(option, levels = rev(platforms))
  ) %>%
  ggplot(aes(x = share, y = option, fill = option == "FOX Sports")) +
  geom_col(width = 0.65) +
  geom_text(aes(label = scales::percent(share, 1)), hjust = -0.2, color = "grey25") +
  facet_wrap(~panel) +
  scale_fill_manual(values = c("TRUE" = carolina, "FALSE" = grey), guide = "none") +
  scale_x_continuous(expand = expansion(mult = c(0, 0.18))) +
  labs(
    title = "4 in 10 use FOX Sports. Only 3% use it most.",
    subtitle = "Platforms used to watch sports",
    x = NULL, y = NULL, caption = credit
  ) +
  theme_survey
ggsave("charts/02_platform_use.png", width = 8.5, height = 4.4, dpi = 160, bg = "white")
