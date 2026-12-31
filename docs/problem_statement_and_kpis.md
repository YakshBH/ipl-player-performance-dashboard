# Problem Statement & KPI Definitions

## Problem Statement
Franchise analysts, coaches, and cricket fans need a single interactive analytics dashboard to evaluate IPL batting and bowling performance across all seasons (2008–2026), compare two players head-to-head, and verify that calculated metrics match official IPL records without distortion from Super Overs, not-out innings, or missing ball counts.

## KPI Definitions

### Batting KPIs
| KPI | Formula | Edge-Case Handling |
|---|---|---|
| **Runs** | `SUM(batsman_runs)` (regular innings 1 & 2) | Super Overs excluded |
| **Innings** | Count of unique `(match_id, inning)` batted or dismissed | Includes non-striker run-outs |
| **Not Outs** | `Innings - Dismissals` | `retired hurt` is not counted as a dismissal |
| **Batting Average** | `Runs / Dismissals` | Returns `NULL` when `Dismissals = 0` |
| **Strike Rate** | `(Runs * 100) / Balls Faced` | Wides excluded from `Balls Faced`; returns `NULL` if `Balls Faced = 0` |
| **Boundary %** | `((Fours * 4 + Sixes * 6) * 100) / Runs` | Returns `NULL` if `Runs = 0` |

### Bowling KPIs
| KPI | Formula | Edge-Case Handling |
|---|---|---|
| **Wickets** | Bowler-credited dismissals | Excludes `run out`, `retired hurt`, `retired out`, `obstructing the field` |
| **Legal Balls** | Count of balls where `wide_runs = 0` and `noball_runs = 0` | Used for overs & economy calculation |
| **Overs** | `FLOOR(Legal Balls / 6) . (Legal Balls MOD 6)` | Standard cricket notation (e.g., `672.5`) |
| **Economy Rate** | `(Runs Conceded * 6) / Legal Balls` | Excludes byes, legbyes & penalty runs; returns `NULL` if `Legal Balls = 0` |
| **Bowling Average** | `Runs Conceded / Wickets` | Returns `NULL` if `Wickets = 0` |
| **Bowling Strike Rate** | `Legal Balls / Wickets` | Returns `NULL` if `Wickets = 0` |

## Scope & Modeling Assumptions
- Covers IPL seasons **2008 through 2026** (`1,243` matches, `295,557` regular-innings balls).
- **Super Over deliveries (`175` rows)** are excluded from career and season batting/bowling averages per official IPL statistics conventions.
- Historical franchise renames (e.g., *Delhi Daredevils* -> *Delhi Capitals*, *Kings XI Punjab* -> *Punjab Kings*, *Royal Challengers Bangalore* -> *Royal Challengers Bengaluru*) are normalized for longitudinal team comparisons.

## Acceptance Criteria Checklist
- [x] Runs, batting average, and strike rate verified for 5 sample players
- [x] Top performers by season (Orange & Purple Cap views)
- [x] Interactive player comparison page (Player A vs Player B)
- [x] Edge cases handled cleanly: not-out innings, rank ties, zero/missing balls
