# Data Quality & Verification Report

## 1. Raw Dataset Summary
- **Source**: IPL Match & Ball-by-Ball Dataset (2008–2026) in `data/raw/matches.csv` and `data/raw/deliveries.csv`
- **Total Matches**: `1,243` across `19` seasons (`2008`–`2026`)
- **Total Raw Deliveries**: `295,732`
- **Regular Innings Deliveries (Innings 1 & 2, excluding Super Overs)**: `295,557` (`175` Super Over deliveries excluded from career/season player stats per official IPL rules)
- **Distinct Players**: `806`

## 2. Cleaning & Normalization Applied
1. **Team Name Standardization**:
   - `Royal Challengers Bangalore` -> `Royal Challengers Bengaluru`
   - `Delhi Daredevils` -> `Delhi Capitals`
   - `Kings XI Punjab` -> `Punjab Kings`
   - `Rising Pune Supergiants` -> `Rising Pune Supergiant`
2. **Missing Value Handling**:
   - Null `city` values standardized to `"Unknown"`.
   - Null numeric delivery counters (`wide_runs`, `noball_runs`, `batsman_runs`, `is_wicket`) coerced to `0`.
   - Null `dismissal_kind` coerced to empty string before bowler-wicket classification.

## 3. Key Test Cases Verified
| Test Case | Behavior Implemented | Observed Dataset Counts |
|---|---|---|
| **Not-out innings** | `not_outs = innings - dismissals`; `retired hurt` excluded from dismissals; `batting_average = NULL` when `dismissals = 0` | `53` career batters with `0` dismissals safely return `NULL` average; `MS Dhoni` (`99` not outs in `241` innings) computes `5439 / 142 = 38.30` |
| **Ties in rank** | Both `RANK()` (`min`) and `DENSE_RANK()` (`dense`) computed | `R Ashwin` & `JJ Bumrah` tied at `187` wickets (`wickets_rank = 5`, `wickets_dense_rank = 5`), next rank `DJ Bravo` = `7` / `6` |
| **Missing / zero balls data** | `safe_divide()` & SQL `NULLIF(..., 0)` prevent divide-by-zero | `1` career batter with `0` balls faced safely returns `NULL` strike rate; `86` career bowlers with `0` wickets return `NULL` bowling avg/SR |

## 4. Five-Player Official Stats Verification
All 5 benchmark players matched official IPL career records (`reports/five_player_verification.csv`):

| Player | Runs (Calc / Official) | Batting Avg | Strike Rate | Wickets | Economy | Status |
|---|---|---|---|---|---|---|
| **V Kohli** | `9336` / `9336` | `40.42` | `134.80` | `4` | `8.80` | **PASS** |
| **RG Sharma** | `7329` / `7329` | `29.91` | `132.92` | `15` | `8.02` | **PASS** |
| **MS Dhoni** | `5439` / `5439` | `38.30` | `137.45` | `0` | `NULL` | **PASS** |
| **YS Chahal** | `37` / `37` | `5.29` | `43.02` | `233` | `8.05` | **PASS** |
| **JJ Bumrah** | `75` / `75` | `9.38` | `87.21` | `187` | `7.34` | **PASS** |
