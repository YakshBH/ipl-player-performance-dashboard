"""
IPL Player Performance Dashboard (Project #21) - Streamlit App.

Interactive dashboard covering:
1. Player Cards & Career/Filtered Leaderboards
2. Top Performers by Season (2008-2026)
3. Head-to-Head Player Comparison
4. Data Quality, Edge-Case Audit & 5-Player Official Verification
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from src.etl_pipeline import run_pipeline, safe_divide
from src.sql_verification import run_sql_checks

BASE_DIR = Path(__file__).resolve().parent
POWERBI_DIR = BASE_DIR / "data" / "powerbi"
REPORTS_DIR = BASE_DIR / "reports"

st.set_page_config(
    page_title="IPL Player Performance Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Loading IPL datasets...")
def load_data() -> dict[str, pd.DataFrame]:
    """Load precomputed star-schema CSVs, running ETL automatically if missing."""
    required = [
        "dim_player.csv",
        "dim_season.csv",
        "dim_team.csv",
        "dim_match.csv",
        "fact_batting_career.csv",
        "fact_bowling_career.csv",
        "fact_player_season_stats.csv",
        "fact_player_match_stats.csv",
    ]
    if not all((POWERBI_DIR / f).exists() for f in required):
        run_pipeline()

    return {
        "dim_player": pd.read_csv(POWERBI_DIR / "dim_player.csv"),
        "dim_season": pd.read_csv(POWERBI_DIR / "dim_season.csv"),
        "dim_team": pd.read_csv(POWERBI_DIR / "dim_team.csv"),
        "dim_match": pd.read_csv(POWERBI_DIR / "dim_match.csv"),
        "bat_career": pd.read_csv(POWERBI_DIR / "fact_batting_career.csv"),
        "bowl_career": pd.read_csv(POWERBI_DIR / "fact_bowling_career.csv"),
        "player_season": pd.read_csv(POWERBI_DIR / "fact_player_season_stats.csv"),
        "player_match": pd.read_csv(POWERBI_DIR / "fact_player_match_stats.csv"),
        "verification": pd.read_csv(REPORTS_DIR / "five_player_verification.csv"),
    }


def fmt_metric(val: float | int | None, decimals: int = 2, suffix: str = "") -> str:
    """Format numeric KPIs safely, displaying 'N/A' for missing/NULL values."""
    if val is None or pd.isna(val):
        return "N/A"
    if decimals == 0:
        return f"{int(val):,}{suffix}"
    return f"{float(val):,.{decimals}f}{suffix}"


def compute_filtered_summary(pm_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregate filtered match-level stats into batting and bowling tables."""
    bat_sub = pm_df[pm_df["batting_innings"] > 0]
    bat = (
        bat_sub.groupby("player_name", as_index=False)
        .agg(
            matches=("match_id", "nunique"),
            innings=("batting_innings", "sum"),
            not_outs=("not_out", "sum"),
            dismissals=("dismissed", "sum"),
            runs=("runs", "sum"),
            balls_faced=("balls_faced", "sum"),
            highest_score=("runs", "max"),
            fours=("fours", "sum"),
            sixes=("sixes", "sum"),
            fifties=("runs", lambda s: int(((s >= 50) & (s < 100)).sum())),
            hundreds=("runs", lambda s: int((s >= 100).sum())),
        )
    )
    if not bat.empty:
        bat["batting_average"] = [safe_divide(r, d) for r, d in zip(bat["runs"], bat["dismissals"])]
        bat["strike_rate"] = [safe_divide(r, b, scale=100.0) for r, b in zip(bat["runs"], bat["balls_faced"])]
        bat["runs_rank"] = bat["runs"].rank(method="min", ascending=False).astype(int)
        bat["runs_dense_rank"] = bat["runs"].rank(method="dense", ascending=False).astype(int)
        bat = bat.sort_values(["runs", "strike_rate"], ascending=[False, False]).reset_index(drop=True)

    bowl_sub = pm_df[pm_df["bowling_innings"] > 0]
    bowl = (
        bowl_sub.groupby("player_name", as_index=False)
        .agg(
            matches=("match_id", "nunique"),
            innings=("bowling_innings", "sum"),
            legal_balls=("legal_balls", "sum"),
            runs_conceded=("runs_conceded", "sum"),
            wickets=("wickets", "sum"),
            dot_balls=("dot_balls", "sum"),
        )
    )
    if not bowl.empty:
        bowl["overs"] = bowl["legal_balls"].apply(lambda b: f"{int(b) // 6}.{int(b) % 6}")
        bowl["bowling_average"] = [safe_divide(rc, w) for rc, w in zip(bowl["runs_conceded"], bowl["wickets"])]
        bowl["economy_rate"] = [safe_divide(rc, lb, scale=6.0) for rc, lb in zip(bowl["runs_conceded"], bowl["legal_balls"])]
        bowl["bowling_strike_rate"] = [safe_divide(lb, w) for lb, w in zip(bowl["legal_balls"], bowl["wickets"])]
        bowl["wickets_rank"] = bowl["wickets"].rank(method="min", ascending=False).astype(int)
        bowl["wickets_dense_rank"] = bowl["wickets"].rank(method="dense", ascending=False).astype(int)
        bowl = bowl.sort_values(["wickets", "economy_rate"], ascending=[False, True]).reset_index(drop=True)

    return bat, bowl


def render_player_card(player_name: str, data: dict[str, pd.DataFrame], bat_df: pd.DataFrame, bowl_df: pd.DataFrame) -> None:
    """Render an informative player profile card with image and key batting/bowling KPIs."""
    meta = data["dim_player"][data["dim_player"]["player_name"] == player_name].iloc[0]
    b_row = bat_df[bat_df["player_name"] == player_name]
    w_row = bowl_df[bowl_df["player_name"] == player_name]

    col_img, col_info = st.columns([1, 5])
    with col_img:
        img_url = str(meta["image_url"]) if pd.notna(meta["image_url"]) else ""
        if img_url.startswith("http"):
            st.image(img_url, width=110)
        else:
            st.markdown("### 🏏")

    with col_info:
        st.subheader(f"{meta['full_name']} ({meta['player_name']})")
        st.caption(f"Primary Role: **{meta['primary_role']}** | Player ID: `{int(meta['player_id'])}`")

        c1, c2, c3, c4, c5, c6 = st.columns(6)
        runs = b_row["runs"].iloc[0] if not b_row.empty else 0
        b_avg = b_row["batting_average"].iloc[0] if not b_row.empty else None
        sr = b_row["strike_rate"].iloc[0] if not b_row.empty else None
        hs = b_row["highest_score"].iloc[0] if not b_row.empty else 0
        wkts = w_row["wickets"].iloc[0] if not w_row.empty else 0
        econ = w_row["economy_rate"].iloc[0] if not w_row.empty else None

        c1.metric("Runs", fmt_metric(runs, 0))
        c2.metric("Batting Avg", fmt_metric(b_avg, 2))
        c3.metric("Strike Rate", fmt_metric(sr, 2))
        c4.metric("Highest Score", fmt_metric(hs, 0))
        c5.metric("Wickets", fmt_metric(wkts, 0))
        c6.metric("Economy Rate", fmt_metric(econ, 2))
        fours = int(b_row['fours'].iloc[0]) if not b_row.empty else 0
        sixes = int(b_row['sixes'].iloc[0]) if not b_row.empty else 0
        fifties = int(b_row['fifties'].iloc[0]) if not b_row.empty else 0
        hundreds = int(b_row['hundreds'].iloc[0]) if not b_row.empty else 0
        st.caption(f"Milestones: **{hundreds}** 100s • **{fifties}** 50s • **{fours:,}** 4s • **{sixes:,}** 6s")
        if not w_row.empty:
            b_sr = w_row['bowling_strike_rate'].iloc[0]
            overs_val = w_row['overs'].iloc[0] if 'overs' in w_row.columns else '0.0'
            st.caption(f"Bowling Summary: **{overs_val}** overs • Bowling SR **{fmt_metric(b_sr, 2)}**")


def main() -> None:
    data = load_data()

    st.title("🏏 IPL Player Performance Dashboard")
    st.caption("Project #21 • Python Cleaning, SQL Ranking & Aggregates, and Interactive Analytics (2008–2026)")

    # Sidebar Global Filters
    st.sidebar.header("Filters & Navigation")
    page = st.sidebar.radio(
        "Select View",
        [
            "Player Cards & Leaderboards",
            "Top Performers by Season",
            "Head-to-Head Comparison",
            "Data Quality & Verification",
        ],
    )

    seasons = sorted(data["dim_season"]["season_year"].unique())
    season_range = st.sidebar.select_slider(
        "Season Range",
        options=seasons,
        value=(seasons[0], seasons[-1]),
    )
    teams_list = ["All Teams"] + sorted(data["dim_team"]["team_name"].unique())
    selected_team = st.sidebar.selectbox("Team", teams_list)
    roles_list = ["All Roles"] + sorted(data["dim_player"]["primary_role"].unique())
    selected_role = st.sidebar.selectbox("Primary Role", roles_list)
    st.sidebar.divider()
    st.sidebar.caption("Data: IPL 2008–2026 (1,243 matches)")
    st.sidebar.markdown("[GitHub Repository](https://github.com/YakshBH/ipl-player-performance-dashboard)")

    # Filter match-level fact table dynamically
    pm = data["player_match"]
    pm_filtered = pm[(pm["season_year"] >= season_range[0]) & (pm["season_year"] <= season_range[1])]
    if selected_team != "All Teams":
        pm_filtered = pm_filtered[pm_filtered["team"] == selected_team]
    if selected_role != "All Roles":
        role_players = set(data["dim_player"].loc[data["dim_player"]["primary_role"] == selected_role, "player_name"])
        pm_filtered = pm_filtered[pm_filtered["player_name"].isin(role_players)]

    bat_filtered, bowl_filtered = compute_filtered_summary(pm_filtered)

    # ------------------------------------------------------------------
    # PAGE 1: Player Cards & Leaderboards
    # ------------------------------------------------------------------
    if page == "Player Cards & Leaderboards":
        total_matches = int(pm_filtered["match_id"].nunique())
        total_runs = int(pm_filtered["runs"].sum())
        total_wkts = int(pm_filtered["wickets"].sum())
        total_sixes = int(pm_filtered["sixes"].sum())
        total_players = int(pm_filtered["player_name"].nunique())

        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Matches", f"{total_matches:,}")
        k2.metric("Active Players", f"{total_players:,}")
        k3.metric("Total Runs", f"{total_runs:,}")
        k4.metric("Total Wickets", f"{total_wkts:,}")
        k5.metric("Total Sixes", f"{total_sixes:,}")

        st.divider()
        available_players = sorted(pm_filtered["player_name"].unique())
        if not available_players:
            st.warning("No player records match the selected filters.")
            return

        default_idx = available_players.index("V Kohli") if "V Kohli" in available_players else 0
        selected_player = st.selectbox("Select Player for Player Card", available_players, index=default_idx)
        render_player_card(selected_player, data, bat_filtered, bowl_filtered)
        with st.expander(f"View Top Match Performances for {selected_player}"):
            p_matches = pm_filtered[pm_filtered["player_name"] == selected_player].sort_values(["runs", "wickets"], ascending=[False, False]).head(15)
            st.dataframe(
                p_matches[["match_date", "season_year", "team", "opponent", "runs", "balls_faced", "fours", "sixes", "wickets", "runs_conceded"]],
                use_container_width=True,
                hide_index=True,
            )

        st.divider()
        col_bat, col_bowl = st.columns(2)

        with col_bat:
            st.subheader("Top 10 Run Scorers")
            min_bat_inn = st.slider("Min Batting Innings", min_value=1, max_value=100, value=1, step=5, key="min_bat_inn")
            bat_filtered = bat_filtered[bat_filtered["innings"] >= min_bat_inn]
            if not bat_filtered.empty:
                top_b = bat_filtered.head(10).sort_values("runs", ascending=True)
                fig_b = px.bar(
                    top_b,
                    x="runs",
                    y="player_name",
                    orientation="h",
                    text="runs",
                    hover_data=["innings", "batting_average", "strike_rate", "fours", "sixes"],
                    color="strike_rate",
                    color_continuous_scale="Blues",
                    labels={"runs": "Runs", "player_name": "Batter", "strike_rate": "Strike Rate"},
                )
                fig_b.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
                st.plotly_chart(fig_b, use_container_width=True)
                st.dataframe(
                    bat_filtered.head(20)[
                        ["runs_rank", "runs_dense_rank", "player_name", "matches", "innings", "not_outs", "runs", "highest_score", "batting_average", "strike_rate", "fours", "sixes"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
                st.download_button(
                    "Download Batting Leaderboard CSV",
                    data=bat_filtered.to_csv(index=False),
                    file_name="ipl_batting_leaderboard.csv",
                    mime="text/csv",
                )

        with col_bowl:
            st.subheader("Top 10 Wicket Takers")
            min_bowl_inn = st.slider("Min Bowling Innings", min_value=1, max_value=100, value=1, step=5, key="min_bowl_inn")
            bowl_filtered = bowl_filtered[bowl_filtered["innings"] >= min_bowl_inn]
            if not bowl_filtered.empty:
                top_w = bowl_filtered.head(10).sort_values("wickets", ascending=True)
                fig_w = px.bar(
                    top_w,
                    x="wickets",
                    y="player_name",
                    orientation="h",
                    text="wickets",
                    hover_data=["innings", "overs", "bowling_average", "economy_rate"],
                    color="economy_rate",
                    color_continuous_scale="Purples_r",
                    labels={"wickets": "Wickets", "player_name": "Bowler", "economy_rate": "Economy"},
                )
                fig_w.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
                st.plotly_chart(fig_w, use_container_width=True)
                st.dataframe(
                    bowl_filtered.head(20)[
                        ["wickets_rank", "wickets_dense_rank", "player_name", "matches", "overs", "wickets", "economy_rate", "bowling_average", "bowling_strike_rate"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
                st.download_button(
                    "Download Bowling Leaderboard CSV",
                    data=bowl_filtered.to_csv(index=False),
                    file_name="ipl_bowling_leaderboard.csv",
                    mime="text/csv",
                )

        st.divider()
        st.subheader("Consistency vs. Scoring Speed (Batting Avg vs. Strike Rate)")
        min_runs = st.slider("Minimum Runs Filter (Scatter)", min_value=100, max_value=3000, value=1000, step=100)
        scatter_bat = bat_filtered[bat_filtered["runs"] >= min_runs].dropna(subset=["batting_average", "strike_rate"])
        if not scatter_bat.empty:
            fig_sc = px.scatter(
                scatter_bat,
                x="batting_average",
                y="strike_rate",
                size="runs",
                hover_name="player_name",
                hover_data=["innings", "runs", "fours", "sixes"],
                labels={"batting_average": "Batting Average", "strike_rate": "Strike Rate"},
            )
            st.plotly_chart(fig_sc, use_container_width=True)

        st.subheader("Bowling Efficiency (Economy Rate vs. Bowling Strike Rate)")
        min_wkts = st.slider("Minimum Wickets Filter (Scatter)", min_value=10, max_value=150, value=50, step=10)
        scatter_bowl = bowl_filtered[bowl_filtered["wickets"] >= min_wkts].dropna(subset=["economy_rate", "bowling_strike_rate"])
        if not scatter_bowl.empty:
            fig_bw_sc = px.scatter(
                scatter_bowl,
                x="economy_rate",
                y="bowling_strike_rate",
                size="wickets",
                hover_name="player_name",
                hover_data=["innings", "wickets", "bowling_average"],
                labels={"economy_rate": "Economy Rate", "bowling_strike_rate": "Bowling Strike Rate"},
            )
            st.plotly_chart(fig_bw_sc, use_container_width=True)

        role_counts = data["dim_player"]["primary_role"].value_counts().reset_index()
        role_counts.columns = ["primary_role", "players"]
        fig_roles = px.bar(role_counts, x="primary_role", y="players", color="primary_role", text="players", title="Squad Composition by Primary Role")
        fig_roles.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig_roles, use_container_width=True)

    # ------------------------------------------------------------------
    # PAGE 2: Top Performers by Season
    # ------------------------------------------------------------------
    elif page == "Top Performers by Season":
        ps = data["player_season"].copy()
        if selected_team != "All Teams":
            ps = ps[ps["team_name"] == selected_team]

        selected_season = st.selectbox("Select Season", sorted(seasons, reverse=True))
        s_df = ps[ps["season_year"] == selected_season]

        top_bat_s = s_df[s_df["runs"] > 0].sort_values(["runs", "strike_rate"], ascending=[False, False])
        top_bowl_s = s_df[s_df["wickets"] > 0].sort_values(["wickets", "economy_rate"], ascending=[False, True])

        c1, c2 = st.columns(2)
        with c1:
            if not top_bat_s.empty:
                orange = top_bat_s.iloc[0]
                st.success(
                    f"**{selected_season} Top Run-Scorer:** {orange['player_name']} ({orange['team_name']}) — "
                    f"**{int(orange['runs'])} runs** | Avg {fmt_metric(orange['batting_average'])} | SR {fmt_metric(orange['strike_rate'])}"
                )
        with c2:
            if not top_bowl_s.empty:
                purple = top_bowl_s.iloc[0]
                st.info(
                    f"**{selected_season} Top Wicket-Taker:** {purple['player_name']} ({purple['team_name']}) — "
                    f"**{int(purple['wickets'])} wickets** | Econ {fmt_metric(purple['economy_rate'])} | Best {purple['best_bowling_figures']}"
                )

        col1, col2 = st.columns(2)
        with col1:
            st.subheader(f"Top 10 Batters — {selected_season}")
            if not top_bat_s.empty:
                fig_sb = px.bar(
                    top_bat_s.head(10).sort_values("runs", ascending=True),
                    x="runs",
                    y="player_name",
                    orientation="h",
                    color="team_name",
                    text="runs",
                    hover_data=["batting_average", "strike_rate", "fours", "sixes"],
                )
                fig_sb.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
                st.plotly_chart(fig_sb, use_container_width=True)

        with col2:
            st.subheader(f"Top 10 Bowlers — {selected_season}")
            if not top_bowl_s.empty:
                fig_sw = px.bar(
                    top_bowl_s.head(10).sort_values("wickets", ascending=True),
                    x="wickets",
                    y="player_name",
                    orientation="h",
                    color="team_name",
                    text="wickets",
                    hover_data=["economy_rate", "bowling_average", "best_bowling_figures"],
                )
                fig_sw.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
                st.plotly_chart(fig_sw, use_container_width=True)

        st.divider()
        st.subheader("Season Cap Leaders Across All Years (2008–2026)")
        all_ps = data["player_season"]
        orange_hist = all_ps[all_ps["season_runs_rank"] == 1].sort_values("season_year")
        fig_trend = px.line(
            orange_hist,
            x="season_year",
            y="runs",
            markers=True,
            text="player_name",
            hover_data=["team_name", "batting_average", "strike_rate"],
            title="Highest Individual Season Run Total by Year",
        )
        fig_trend.update_traces(textposition="top center")
        st.plotly_chart(fig_trend, use_container_width=True)

        purple_hist = all_ps[all_ps["season_wickets_rank"] == 1].drop_duplicates("season_year").sort_values("season_year")
        fig_ptrend = px.line(
            purple_hist,
            x="season_year",
            y="wickets",
            markers=True,
            text="player_name",
            hover_data=["team_name", "economy_rate", "bowling_average"],
            title="Highest Individual Season Wicket Total by Year",
        )
        fig_ptrend.update_traces(textposition="top center")
        st.plotly_chart(fig_ptrend, use_container_width=True)

        season_boundaries = all_ps.groupby("season_year", as_index=False)[["fours", "sixes"]].sum()
        fig_sbnd = px.bar(
            season_boundaries,
            x="season_year",
            y=["fours", "sixes"],
            barmode="group",
            title="Season-by-Season Total Fours & Sixes (2008–2026)",
        )
        st.plotly_chart(fig_sbnd, use_container_width=True)

        with st.expander("Top Venues by Matches & Runs"):
            m_join = data["player_match"].merge(data["dim_match"][["match_id", "venue", "city"]], on="match_id", how="left")
            venue_tbl = (
                m_join.groupby(["venue", "city"], as_index=False)
                .agg(matches=("match_id", "nunique"), total_runs=("runs", "sum"), total_sixes=("sixes", "sum"))
                .sort_values("matches", ascending=False)
                .head(15)
            )
            st.dataframe(venue_tbl, use_container_width=True, hide_index=True)
            fig_ven = px.bar(
                venue_tbl.head(10).sort_values("total_runs", ascending=True),
                x="total_runs",
                y="venue",
                orientation="h",
                color="total_sixes",
                title="Top 10 IPL Venues by Total Runs",
            )
            st.plotly_chart(fig_ven, use_container_width=True)

        with st.expander("Toss Decision & Match Award Highlights"):
            dm = data["dim_match"]
            toss_df = dm["toss_decision"].value_counts().reset_index()
            toss_df.columns = ["toss_decision", "matches"]
            pom_df = dm["player_of_match"].value_counts().head(10).reset_index()
            pom_df.columns = ["player_name", "awards"]
            tc1, tc2 = st.columns(2)
            with tc1:
                st.plotly_chart(px.pie(toss_df, names="toss_decision", values="matches", title="Toss Decision Split"), use_container_width=True)
            with tc2:
                st.plotly_chart(px.bar(pom_df.sort_values("awards", ascending=True), x="awards", y="player_name", orientation="h", title="Top 10 Player of the Match Winners"), use_container_width=True)

    # ------------------------------------------------------------------
    # PAGE 3: Head-to-Head Comparison
    # ------------------------------------------------------------------
    elif page == "Head-to-Head Comparison":
        players_sorted = sorted(data["dim_player"]["player_name"].unique())
        p1_default = players_sorted.index("V Kohli") if "V Kohli" in players_sorted else 0
        p2_default = players_sorted.index("RG Sharma") if "RG Sharma" in players_sorted else 1

        col_sel1, col_sel2 = st.columns(2)
        with col_sel1:
            player_a = st.selectbox("Player A", players_sorted, index=p1_default)
        with col_sel2:
            player_b = st.selectbox("Player B", players_sorted, index=p2_default)

        bat_c = data["bat_career"]
        bowl_c = data["bowl_career"]

        def get_career_stats(name: str) -> dict[str, float | int | None]:
            b = bat_c[bat_c["player_name"] == name]
            w = bowl_c[bowl_c["player_name"] == name]
            return {
                "Runs": int(b["runs"].iloc[0]) if not b.empty else 0,
                "Innings": int(b["batting_innings"].iloc[0]) if not b.empty else 0,
                "Not Outs": int(b["not_outs"].iloc[0]) if not b.empty else 0,
                "Batting Avg": float(b["batting_average"].iloc[0]) if not b.empty and pd.notna(b["batting_average"].iloc[0]) else 0.0,
                "Strike Rate": float(b["strike_rate"].iloc[0]) if not b.empty and pd.notna(b["strike_rate"].iloc[0]) else 0.0,
                "Fours": int(b["fours"].iloc[0]) if not b.empty else 0,
                "Sixes": int(b["sixes"].iloc[0]) if not b.empty else 0,
                "Wickets": int(w["wickets"].iloc[0]) if not w.empty else 0,
                "Economy": float(w["economy_rate"].iloc[0]) if not w.empty and pd.notna(w["economy_rate"].iloc[0]) else 0.0,
            }

        stats_a = get_career_stats(player_a)
        stats_b = get_career_stats(player_b)

        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown(f"### {player_a}")
            render_player_card(player_a, data, bat_c, bowl_c)
        with c_right:
            st.markdown(f"### {player_b}")
            render_player_card(player_b, data, bat_c, bowl_c)

        st.divider()
        comp_df = pd.DataFrame(
            [
                {"Metric": k, player_a: stats_a[k], player_b: stats_b[k]}
                for k in ["Runs", "Innings", "Not Outs", "Batting Avg", "Strike Rate", "Fours", "Sixes", "Wickets", "Economy"]
            ]
        )

        col_tbl, col_plot = st.columns([1, 1.4])
        with col_tbl:
            st.subheader("Career Metrics Comparison")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Comparison CSV",
                data=comp_df.to_csv(index=False),
                file_name=f"{player_a}_vs_{player_b}_comparison.csv",
                mime="text/csv",
            )

        with col_plot:
            st.subheader("Season-by-Season Runs Comparison")
            ps_comp = data["player_season"][data["player_season"]["player_name"].isin([player_a, player_b])]
            fig_h2h = px.line(
                ps_comp,
                x="season_year",
                y="runs",
                color="player_name",
                markers=True,
                hover_data=["team_name", "batting_average", "strike_rate", "wickets"],
                labels={"season_year": "Season", "runs": "Runs", "player_name": "Player"},
            )
            st.plotly_chart(fig_h2h, use_container_width=True)

        fig_w_h2h = px.line(
            ps_comp,
            x="season_year",
            y="wickets",
            color="player_name",
            markers=True,
            title="Season-by-Season Wickets Comparison",
            labels={"season_year": "Season", "wickets": "Wickets", "player_name": "Player"},
        )
        st.plotly_chart(fig_w_h2h, use_container_width=True)

        boundary_comp = pd.DataFrame(
            [
                {"Player": player_a, "Boundary": "Fours (4s)", "Count": stats_a["Fours"]},
                {"Player": player_a, "Boundary": "Sixes (6s)", "Count": stats_a["Sixes"]},
                {"Player": player_b, "Boundary": "Fours (4s)", "Count": stats_b["Fours"]},
                {"Player": player_b, "Boundary": "Sixes (6s)", "Count": stats_b["Sixes"]},
            ]
        )
        fig_bnd = px.bar(boundary_comp, x="Boundary", y="Count", color="Player", barmode="group", title="Career Fours & Sixes Comparison")
        st.plotly_chart(fig_bnd, use_container_width=True)

    # ------------------------------------------------------------------
    # PAGE 4: Data Quality & 5-Player Verification
    # ------------------------------------------------------------------
    else:
        st.subheader("Five-Player Verification Against Official IPL Stats")
        st.dataframe(data["verification"], use_container_width=True, hide_index=True)
        st.download_button(
            "Download 5-Player Verification CSV",
            data=data["verification"].to_csv(index=False),
            file_name="five_player_verification.csv",
            mime="text/csv",
        )

        st.divider()
        st.subheader("Key Edge Cases & SQL/Python Test Verification")
        bat_c = data["bat_career"]
        bowl_c = data["bowl_career"]

        e1, e2, e3 = st.columns(3)
        e1.metric("Not-Out-Only Batters (0 Dismissals -> NULL Avg)", int((bat_c["dismissals"] == 0).sum()))
        e2.metric("Zero-Balls-Faced Batters (NULL Strike Rate)", int((bat_c["balls_faced"] == 0).sum()))
        e3.metric("Zero-Wicket Bowlers (NULL Bowl Avg/SR)", int((bowl_c["wickets"] == 0).sum()))

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Sample Not-Out-Only Batters (`dismissals == 0`)**")
            st.dataframe(
                bat_c[bat_c["dismissals"] == 0].head(10)[
                    ["player_name", "batting_innings", "not_outs", "dismissals", "runs", "batting_average", "strike_rate"]
                ],
                use_container_width=True,
                hide_index=True,
            )
        with c2:
            st.markdown("**Tied Ranks Demonstration (`RANK()` vs `DENSE_RANK()`)**")
            st.dataframe(
                bowl_c.iloc[3:9][
                    ["player_name", "wickets", "wickets_rank", "wickets_dense_rank", "economy_rate"]
                ],
                use_container_width=True,
                hide_index=True,
            )

        st.divider()
        st.subheader("Star-Schema Table Row Counts")
        schema_rows = pd.DataFrame(
            [
                {"Table": "dim_player", "Rows": len(data["dim_player"])},
                {"Table": "dim_season", "Rows": len(data["dim_season"])},
                {"Table": "dim_team", "Rows": len(data["dim_team"])},
                {"Table": "dim_match", "Rows": len(data["dim_match"])},
                {"Table": "dim_venue", "Rows": len(pd.read_csv(POWERBI_DIR / "dim_venue.csv")) if (POWERBI_DIR / "dim_venue.csv").exists() else 0},
                {"Table": "fact_batting_career", "Rows": len(data["bat_career"])},
                {"Table": "fact_bowling_career", "Rows": len(data["bowl_career"])},
                {"Table": "fact_player_season_stats", "Rows": len(data["player_season"])},
                {"Table": "fact_player_match_stats", "Rows": len(data["player_match"])},
            ]
        )
        st.dataframe(schema_rows, use_container_width=True, hide_index=True)

        with st.expander("Run Live SQL Star-Schema Parity Check"):
            sql_res = run_sql_checks(POWERBI_DIR)
            st.markdown("**SQL Top 10 Season Cap Leaders**")
            st.dataframe(sql_res["season_leaders"], use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
