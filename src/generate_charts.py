"""
Generate summary PNG visualizations in reports/charts/ from the cleaned Power BI CSVs.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
POWERBI_DIR = BASE_DIR / "data" / "powerbi"
CHARTS_DIR = BASE_DIR / "reports" / "charts"


def generate_all_charts(powerbi_dir: Path = POWERBI_DIR, charts_dir: Path = CHARTS_DIR) -> list[Path]:
    """Build 4 clean analytical PNG charts and return their file paths."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")

    bat = pd.read_csv(powerbi_dir / "fact_batting_career.csv")
    bowl = pd.read_csv(powerbi_dir / "fact_bowling_career.csv")
    season = pd.read_csv(powerbi_dir / "fact_player_season_stats.csv")

    created: list[Path] = []

    # 1. Top 10 All-Time Run Scorers
    top_bat = bat.head(10).sort_values("runs", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(top_bat["player_name"], top_bat["runs"], color="#1f4e78")
    ax.set_title("IPL Top 10 All-Time Run Scorers (2008–2026)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Career Runs")
    for bar, sr in zip(bars, top_bat["strike_rate"]):
        ax.text(
            bar.get_width() + 100,
            bar.get_y() + bar.get_height() / 2,
            f"{int(bar.get_width()):,} (SR {sr:.1f})",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, top_bat["runs"].max() * 1.24)
    plt.tight_layout()
    p1 = charts_dir / "01_top_10_batters.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    created.append(p1)

    # 2. Top 10 All-Time Wicket Takers
    top_bowl = bowl.head(10).sort_values("wickets", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(top_bowl["player_name"], top_bowl["wickets"], color="#6a1b9a")
    ax.set_title("IPL Top 10 All-Time Wicket Takers (2008–2026)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Career Wickets")
    for bar, econ, rk in zip(bars, top_bowl["economy_rate"], top_bowl["wickets_rank"]):
        ax.text(
            bar.get_width() + 3,
            bar.get_y() + bar.get_height() / 2,
            f"#{int(rk)} | {int(bar.get_width())} wkts (Econ {econ:.2f})",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, top_bowl["wickets"].max() * 1.28)
    plt.tight_layout()
    p2 = charts_dir / "02_top_10_bowlers.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    created.append(p2)

    # 3. Top Season Performers Trend (Orange & Purple Cap Leaders by Season)
    top_runs_season = season[season["season_runs_rank"] == 1].sort_values("season_year")
    top_wkts_season = season[season["season_wickets_rank"] == 1].drop_duplicates("season_year").sort_values("season_year")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    ax1.plot(top_runs_season["season_year"], top_runs_season["runs"], marker="o", color="#e65100", linewidth=2)
    ax1.set_title("Season Top Run-Scorer (Orange Cap Benchmark) by Year", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Runs")
    for _, row in top_runs_season.iterrows():
        ax1.annotate(row["player_name"].split()[-1], (row["season_year"], row["runs"]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.5)

    ax2.plot(top_wkts_season["season_year"], top_wkts_season["wickets"], marker="s", color="#4a148c", linewidth=2)
    ax2.set_title("Season Top Wicket-Taker (Purple Cap Benchmark) by Year", fontsize=12, fontweight="bold")
    ax2.set_ylabel("Wickets")
    ax2.set_xlabel("Season Year")
    ax2.set_xticks(top_runs_season["season_year"])
    ax2.tick_params(axis="x", rotation=45)
    for _, row in top_wkts_season.iterrows():
        ax2.annotate(row["player_name"].split()[-1], (row["season_year"], row["wickets"]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.5)

    plt.tight_layout()
    p3 = charts_dir / "03_season_top_performers.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    created.append(p3)

    # 4. Five-Player Benchmark Comparison (Average vs Strike Rate & Wickets)
    targets = ["V Kohli", "RG Sharma", "MS Dhoni", "YS Chahal", "JJ Bumrah"]
    b_sub = bat[bat["player_name"].isin(targets)].set_index("player_name").reindex(targets)
    w_sub = bowl[bowl["player_name"].isin(targets)].set_index("player_name").reindex(targets).fillna({"wickets": 0, "economy_rate": 0})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8))
    x = range(len(targets))
    ax1.bar([i - 0.18 for i in x], b_sub["batting_average"], width=0.35, label="Batting Avg", color="#1565c0")
    ax1.bar([i + 0.18 for i in x], b_sub["strike_rate"], width=0.35, label="Strike Rate", color="#ef6c00")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(targets, rotation=15)
    ax1.set_title("5 Benchmark Players: Batting Avg vs Strike Rate", fontweight="bold")
    ax1.legend()

    ax2.bar(list(x), w_sub["wickets"], width=0.45, color="#2e7d32")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(targets, rotation=15)
    ax2.set_title("5 Benchmark Players: Career Wickets", fontweight="bold")
    for i, val in enumerate(w_sub["wickets"]):
        ax2.text(i, val + 4, f"{int(val)}", ha="center", fontsize=9)

    plt.tight_layout()
    p4 = charts_dir / "04_five_player_comparison.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    created.append(p4)

    # 5. Batting Average vs Strike Rate Scatter (Min 1,500 Career Runs)
    qualified = bat[bat["runs"] >= 1500].dropna(subset=["batting_average", "strike_rate"])
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(qualified["batting_average"], qualified["strike_rate"], s=qualified["runs"] / 25, alpha=0.7, color="#1f4e78", edgecolors="white")
    for _, r in qualified.head(12).iterrows():
        ax.annotate(r["player_name"], (r["batting_average"], r["strike_rate"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
    ax.set_title("IPL Batters (1,500+ Runs): Batting Average vs Strike Rate", fontsize=13, fontweight="bold")
    ax.set_xlabel("Batting Average")
    ax.set_ylabel("Strike Rate")
    plt.tight_layout()
    p5 = charts_dir / "05_avg_vs_strike_rate.png"
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    created.append(p5)

    return created


if __name__ == "__main__":
    files = generate_all_charts()
    print("Generated charts:")
    for f in files:
        print(f"  - {f}")
