# Power BI Build Guide (Creating Your `.pbix` File)

All ready-to-import CSV files are located in `data/powerbi/`. Follow these steps in **Power BI Desktop** to build the 3-page **IPL Player Performance Dashboard**.

---

## Step 1: Load the CSV Files
1. Open **Power BI Desktop** -> **Home** -> **Get data** -> **Text/CSV**.
2. Import the following files from `data/powerbi/`:
   - `dim_player.csv`
   - `dim_season.csv`
   - `dim_team.csv`
   - `dim_match.csv`
   - `fact_player_season_stats.csv`
   - `fact_player_match_stats.csv`
   - `fact_batting_career.csv`
   - `fact_bowling_career.csv`
3. In **Power Query Editor**, verify **Use First Row as Headers** is enabled (automatic for CSVs) and click **Close & Apply**.
   - *Tip for `dim_player`*: Select the `image_url` column -> **Column tools** -> **Data category** -> **Image URL** so player photos render inside tables and cards!

---

## Step 2: Configure Star-Schema Relationships (Model View)
Open **Model view** and verify these relationships (`Single` cross-filter direction):
- `dim_player[player_id]` **(1)** -> `(*) fact_player_season_stats[player_id]`
- `dim_player[player_id]` **(1)** -> `(*) fact_player_match_stats[player_id]`
- `dim_player[player_id]` **(1)** -> `(1) fact_batting_career[player_id]`
- `dim_player[player_id]` **(1)** -> `(1) fact_bowling_career[player_id]`
- `dim_season[season_year]` **(1)** -> `(*) fact_player_season_stats[season_year]`
- `dim_season[season_year]` **(1)** -> `(*) dim_match[season_year]`
- `dim_team[team_id]` **(1)** -> `(*) fact_player_season_stats[team_id]`
- `dim_match[match_id]` **(1)** -> `(*) fact_player_match_stats[match_id]`

For the **Player Comparison Page**, add a disconnected table for Player B:
- Go to **Modeling** -> **New table**:
  ```dax
  Compare Player B = DISTINCT(dim_player[player_name])
  ```
  *(Leave `Compare Player B` unlinked so Slicer A filters `dim_player[player_name]` and Slicer B filters `Compare Player B[player_name]`!)*

---

## Step 3: Core DAX Measures (Create a `_Measures` Table)
Go to **Modeling** -> **New table** -> `_Measures = { 1 }` (hide the dummy column after adding measures).

```dax
Total Runs = SUM(fact_player_match_stats[runs])

Total Innings = SUM(fact_player_match_stats[batting_innings])

Total Dismissals = SUM(fact_player_match_stats[dismissed])

Total Not Outs = SUM(fact_player_match_stats[not_out])

Total Balls Faced = SUM(fact_player_match_stats[balls_faced])

Batting Average =
DIVIDE([Total Runs], [Total Dismissals], BLANK())

Batting Strike Rate =
DIVIDE([Total Runs] * 100, [Total Balls Faced], BLANK())

Total Fours = SUM(fact_player_match_stats[fours])

Total Sixes = SUM(fact_player_match_stats[sixes])

Total Wickets = SUM(fact_player_match_stats[wickets])

Total Legal Balls = SUM(fact_player_match_stats[legal_balls])

Total Runs Conceded = SUM(fact_player_match_stats[runs_conceded])

Economy Rate =
DIVIDE([Total Runs Conceded] * 6, [Total Legal Balls], BLANK())

Bowling Average =
DIVIDE([Total Runs Conceded], [Total Wickets], BLANK())

Bowling Strike Rate =
DIVIDE([Total Legal Balls], [Total Wickets], BLANK())
```

### Player Comparison (Player B) DAX Measures
```dax
Player B Selected = SELECTEDVALUE('Compare Player B'[player_name], "RG Sharma")

Player B Runs =
CALCULATE(
    [Total Runs],
    REMOVEFILTERS(dim_player),
    dim_player[player_name] = [Player B Selected]
)

Player B Batting Avg =
CALCULATE(
    [Batting Average],
    REMOVEFILTERS(dim_player),
    dim_player[player_name] = [Player B Selected]
)

Player B Strike Rate =
CALCULATE(
    [Batting Strike Rate],
    REMOVEFILTERS(dim_player),
    dim_player[player_name] = [Player B Selected]
)

Player B Wickets =
CALCULATE(
    [Total Wickets],
    REMOVEFILTERS(dim_player),
    dim_player[player_name] = [Player B Selected]
)

Player B Economy =
CALCULATE(
    [Economy Rate],
    REMOVEFILTERS(dim_player),
    dim_player[player_name] = [Player B Selected]
)
```

---

## Step 4: Build the 3 Dashboard Pages

### Page 1: Player Overview & Player Cards
- **Slicers**: `dim_season[season_year]`, `dim_team[team_name]`, `dim_player[primary_role]`, `dim_player[player_name]`
- **KPI Cards (Top Row)**: `Total Runs`, `Batting Average`, `Batting Strike Rate`, `Total Wickets`, `Economy Rate`
- **Player Card Visual**: Add `dim_player[image_url]`, `dim_player[full_name]`, `dim_player[primary_role]`, `Total Runs`, `Total Wickets`
- **Career Batting Leaderboard (Table/Bar)**: `dim_player[player_name]`, `fact_batting_career[runs_rank]`, `Total Runs`, `Batting Average`, `Batting Strike Rate`, `Total Fours`, `Total Sixes`
- **Career Bowling Leaderboard (Table/Bar)**: `dim_player[player_name]`, `fact_bowling_career[wickets_rank]`, `Total Wickets`, `Economy Rate`, `Bowling Average`, `fact_bowling_career[best_bowling_figures]`
- **Drill-Down**: Enable drill-down on `dim_season[season_year]` -> `dim_match[match_date]` -> `dim_match[venue]`

### Page 2: Top Performers by Season
- **Slicers**: `dim_season[season_year]`, `dim_team[team_name]`
- **Line & Clustered Column Chart**: Axis = `dim_season[season_year]`, Values = `Total Runs` and `Batting Strike Rate`
- **Top 10 Batters in Selected Season (Clustered Bar)**: Axis = `dim_player[player_name]`, Values = `Total Runs` (Filter: Top N = 10 by `Total Runs`)
- **Top 10 Bowlers in Selected Season (Clustered Bar)**: Axis = `dim_player[player_name]`, Values = `Total Wickets` (Filter: Top N = 10 by `Total Wickets`)
- **Season Cap Holders Table**: Use `fact_player_season_stats` filtered to `season_runs_rank <= 3` or `season_wickets_rank <= 3`

### Page 3: Head-to-Head Player Comparison
- **Left Slicer (Player A)**: `dim_player[player_name]` (Single-select, e.g., `V Kohli`)
- **Right Slicer (Player B)**: `'Compare Player B'[player_name]` (Single-select, e.g., `RG Sharma`)
- **Side-by-Side KPI Cards**:
  - Left column: `[Total Runs]`, `[Batting Average]`, `[Batting Strike Rate]`, `[Total Wickets]`, `[Economy Rate]`
  - Right column: `[Player B Runs]`, `[Player B Batting Avg]`, `[Player B Strike Rate]`, `[Player B Wickets]`, `[Player B Economy]`
- **Comparison Matrix / Clustered Column Chart**: Compare Runs, Fours, Sixes, and Wickets for Player A vs Player B, plus a season-by-season Runs trend line!

---

## Step 5: Save & Verify
1. Filter Page 1 to each of the 5 benchmark players (`V Kohli`, `RG Sharma`, `MS Dhoni`, `YS Chahal`, `JJ Bumrah`) and verify the KPI cards match `reports/five_player_verification.csv`.
2. Save as `powerbi/IPL_Player_Performance_Dashboard.pbix`.

## Additional DAX Measures (Boundaries & Ranking)
```dax
Boundary Runs = ([Total Fours] * 4) + ([Total Sixes] * 6)

Boundary Pct = DIVIDE([Boundary Runs] * 100, [Total Runs], BLANK())

Player Runs Rank = RANKX(ALL(dim_player[player_name]), [Total Runs], , DESC, Dense)

Player Wickets Rank = RANKX(ALL(dim_player[player_name]), [Total Wickets], , DESC, Dense)
```

## Conditional Formatting Tips
- Highlight **Strike Rate** >= `140` in green and `< 115` in amber inside the Batting Leaderboard table.
- Highlight **Economy Rate** <= `7.50` in green and `>= 9.50` in red inside the Bowling Leaderboard table.

## Custom Tooltip Page Setup
1. Create a hidden page sized **Tooltip** (`320 x 240 px`) with **Allow use as tooltip** turned ON.
2. Add `Total Runs`, `Batting Average`, `Batting Strike Rate`, `Total Wickets`, and `Economy Rate` cards.
3. Hovering any bar on Page 1 or Page 2 immediately shows the player's complete batting + bowling summary.
