"""
Chart components — ICC light theme.
All charts use white backgrounds with blue/red ICC palette.

PLAYER_COLORS[0] = deep blue  (#1A3A6B) — player 1
PLAYER_COLORS[1] = soft red   (#C0392B) — player 2
PLAYER_COLORS[2] = teal       (#0D7A6E) — player 3
PLAYER_COLORS[3] = amber      (#B45309) — player 4
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict

# ── ICC palette ───────────────────────────────────────────────────────────────
PLAYER_COLORS = ["#1A3A6B", "#C0392B", "#0D7A6E", "#B45309"]

BG_COLOR    = "#FFFFFF"
GRID_COLOR  = "#E8EDF3"
TEXT_COLOR  = "#0A1628"
SUB_COLOR   = "#5A6E8A"
TICK_COLOR  = "#7A8FA6"

# ── Base layout ───────────────────────────────────────────────────────────────
LAYOUT_BASE = dict(
    paper_bgcolor=BG_COLOR,
    plot_bgcolor=BG_COLOR,
    font=dict(family="Barlow, sans-serif", color=TEXT_COLOR, size=12),
)

LEGEND_DEFAULT = dict(
    bgcolor="rgba(255,255,255,0.95)",
    bordercolor=GRID_COLOR,
    borderwidth=1,
    font=dict(color=TEXT_COLOR, size=12),
)
LEGEND_BOTTOM = dict(
    orientation="h", yanchor="bottom", y=-0.22,
    xanchor="center", x=0.5,
    bgcolor="rgba(255,255,255,0.95)",
    bordercolor=GRID_COLOR, borderwidth=1,
    font=dict(color=TEXT_COLOR, size=12),
)
MARGIN_DEFAULT = dict(l=20, r=20, t=44, b=20)

AXIS_STYLE = dict(
    gridcolor=GRID_COLOR,
    linecolor=GRID_COLOR,
    tickcolor=GRID_COLOR,
    tickfont=dict(color=TICK_COLOR, size=11),
    title_font=dict(color=SUB_COLOR, size=12),
    zerolinecolor=GRID_COLOR,
)


def _hex_to_rgba(hex_color: str, alpha: float = 0.12) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def bar_comparison(players: List[Dict], metric: str, title: str, suffix: str = "") -> go.Figure:
    names  = [p["name"] for p in players]
    values = [p.get(metric, 0) or 0 for p in players]

    fig = go.Figure()
    for i, (name, val) in enumerate(zip(names, values)):
        color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
        fig.add_trace(go.Bar(
            name=name, x=[name], y=[val],
            marker_color=color, marker_line_width=0,
            text=[f"{val:,.1f}{suffix}"], textposition="outside",
            textfont=dict(color=TEXT_COLOR, size=12),
            hovertemplate=f"<b>{name}</b><br>{title}: %{{y:,.2f}}{suffix}<extra></extra>",
        ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text=title, font=dict(size=14, color=TEXT_COLOR, family="Barlow"), x=0.01),
        barmode="group", showlegend=False,
        xaxis=dict(**AXIS_STYLE, showgrid=False),
        yaxis=dict(**AXIS_STYLE),
        bargap=0.3, margin=MARGIN_DEFAULT, legend=LEGEND_DEFAULT,
    )
    return fig


def multi_bar_comparison(players: List[Dict], metrics: List[Dict]) -> go.Figure:
    fig = make_subplots(
        rows=1, cols=len(metrics),
        subplot_titles=[m["label"] for m in metrics],
        horizontal_spacing=0.05,
    )

    for col_idx, metric in enumerate(metrics, 1):
        for p_idx, player in enumerate(players):
            val    = player.get(metric["key"], 0) or 0
            suffix = metric.get("suffix", "")
            color  = PLAYER_COLORS[p_idx % len(PLAYER_COLORS)]
            fig.add_trace(
                go.Bar(
                    name=player["name"], x=[player["name"]], y=[val],
                    marker_color=color, marker_line_width=0,
                    text=[f"{val:,.1f}{suffix}"], textposition="outside",
                    textfont=dict(size=11, color=TEXT_COLOR),
                    showlegend=(col_idx == 1), legendgroup=player["name"],
                    hovertemplate=f"<b>{player['name']}</b><br>{metric['label']}: %{{y:,.2f}}{suffix}<extra></extra>",
                ),
                row=1, col=col_idx,
            )

    for annotation in fig.layout.annotations:
        annotation.update(font=dict(color=SUB_COLOR, size=11, family="Barlow"))

    fig.update_layout(
        **LAYOUT_BASE,
        barmode="group",
        legend=LEGEND_BOTTOM,
        margin=MARGIN_DEFAULT,
        height=340,
    )
    for i in range(1, len(metrics) + 1):
        fig.update_xaxes(**{**AXIS_STYLE, "showgrid": False, "showticklabels": False}, row=1, col=i)
        fig.update_yaxes(**AXIS_STYLE, row=1, col=i)

    return fig


def radar_chart(players: List[Dict]) -> go.Figure:
    def normalize(val, mn, mx):
        if mx == mn:
            return 50
        return round(((val - mn) / (mx - mn)) * 100, 1)

    categories = ["Runs", "Avg", "Strike Rate", "4s", "6s", "50s"]
    metrics    = ["runs", "average", "strike_rate", "fours", "sixes", "fifties"]

    ranges = {}
    for m in metrics:
        vals = [p.get(m, 0) or 0 for p in players]
        ranges[m] = (min(vals), max(vals))

    fig = go.Figure()
    for i, player in enumerate(players):
        norm  = [normalize(player.get(m, 0) or 0, *ranges[m]) for m in metrics]
        norm += norm[:1]
        cats  = categories + categories[:1]
        color = PLAYER_COLORS[i % len(PLAYER_COLORS)]

        fig.add_trace(go.Scatterpolar(
            r=norm, theta=cats, fill="toself", name=player["name"],
            line=dict(color=color, width=2),
            fillcolor=_hex_to_rgba(color, 0.1),
            hovertemplate="<b>%{theta}</b><br>Score: %{r:.1f}/100<extra></extra>",
        ))

    fig.update_layout(
        **LAYOUT_BASE,
        polar=dict(
            bgcolor="#F8FAFC",
            radialaxis=dict(
                visible=True, range=[0, 100],
                tickfont=dict(color=TICK_COLOR, size=9),
                gridcolor=GRID_COLOR, linecolor=GRID_COLOR,
                tickvals=[25, 50, 75, 100],
            ),
            angularaxis=dict(
                tickfont=dict(color=TEXT_COLOR, size=12, family="Barlow"),
                gridcolor=GRID_COLOR, linecolor=GRID_COLOR,
            ),
        ),
        title=dict(text="Performance Radar — Normalized 0–100", font=dict(size=14, color=TEXT_COLOR), x=0.01),
        height=420, margin=MARGIN_DEFAULT, legend=LEGEND_DEFAULT,
    )
    return fig


def ranking_bar(rankings: List[Dict]) -> go.Figure:
    """Legacy - uses rating column. Use ranking_bar_winpct for our API data."""
    df = pd.DataFrame(rankings)
    if "rating" not in df.columns:
        return ranking_bar_winpct(rankings)

    df = df.sort_values("rating", ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["rating"], y=df["team"], orientation="h",
        marker=dict(
            color=df["rating"],
            colorscale=[[0, "#D6E4F5"], [0.5, "#4A7EC7"], [1, "#1A3A6B"]],
            showscale=False, line_width=0,
        ),
        text=["  " + str(r) for r in df["rating"]],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR, size=12),
        hovertemplate="<b>%{y}</b><br>Rating: %{x}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Team Ratings", font=dict(size=14, color=TEXT_COLOR), x=0.01),
        xaxis=dict(**AXIS_STYLE, title="Rating", range=[0, max(df["rating"]) * 1.15]),
        yaxis=dict(**AXIS_STYLE, showgrid=False),
        height=max(320, len(rankings) * 36),
        margin=dict(l=150, r=60, t=50, b=30),
        legend=LEGEND_DEFAULT,
    )
    return fig


def ranking_bar_winpct(rankings: List[Dict]) -> go.Figure:
    """
    Horizontal bar chart using win_pct from our API.
    Works with: team, win_pct, wins, losses, matches columns.
    """
    df = pd.DataFrame(rankings)

    # Ensure required columns exist
    if "win_pct" not in df.columns:
        df["win_pct"] = 50.0
    if "team" not in df.columns:
        df["team"] = df.get("team_name", "Unknown")

    df = df.sort_values("win_pct", ascending=True).copy()

    # Color scale based on win %
    colors = []
    for pct in df["win_pct"]:
        if pct >= 60:
            colors.append("#1A3A6B")
        elif pct >= 50:
            colors.append("#2F5FA0")
        elif pct >= 40:
            colors.append("#5A89C4")
        else:
            colors.append("#C0392B")

    # Build hover text with W/L record
    hover_texts = []
    for _, row in df.iterrows():
        text = "<b>" + str(row["team"]) + "</b>"
        text += "<br>Win %: " + "{:.1f}%".format(float(row["win_pct"]))
        if "wins" in row:
            text += "<br>Wins: " + str(int(row.get("wins", 0)))
        if "losses" in row:
            text += "<br>Losses: " + str(int(row.get("losses", 0)))
        if "matches" in row:
            text += "<br>Matches: " + str(int(row.get("matches", 0)))
        hover_texts.append(text + "<extra></extra>")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["win_pct"],
        y=df["team"],
        orientation="h",
        marker=dict(color=colors, line_width=0),
        text=["  {:.1f}%".format(float(v)) for v in df["win_pct"]],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR, size=12, family="Barlow, sans-serif"),
        hovertemplate=hover_texts,
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(
            text="Team Win Percentage",
            font=dict(size=14, color=TEXT_COLOR, family="Barlow"),
            x=0.01
        ),
        xaxis=dict(
            **AXIS_STYLE,
            title="Win %",
            range=[0, max(df["win_pct"]) * 1.18],
            ticksuffix="%",
        ),
        yaxis=dict(**AXIS_STYLE, showgrid=False),
        height=max(360, len(rankings) * 38),
        margin=dict(l=180, r=60, t=50, b=30),
        legend=LEGEND_DEFAULT,
    )
    return fig


def season_trend(players: List[Dict]) -> go.Figure:
    fig = go.Figure()

    for i, player in enumerate(players):
        season_data = player.get("season_runs") or player.get("season_wickets") or {}
        if not season_data:
            continue
        seasons = sorted(season_data.keys())
        values  = [season_data[s] for s in seasons]
        label   = "Runs" if "season_runs" in player else "Wickets"
        color   = PLAYER_COLORS[i % len(PLAYER_COLORS)]

        fig.add_trace(go.Scatter(
            x=seasons, y=values, mode="lines+markers",
            name=player["name"],
            line=dict(color=color, width=2.5),
            marker=dict(size=7, color=color, line=dict(width=1.5, color=BG_COLOR)),
            fill="tozeroy", fillcolor=_hex_to_rgba(color, 0.06),
            hovertemplate=f"<b>{player['name']}</b><br>Season: %{{x}}<br>{label}: %{{y}}<extra></extra>",
        ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Season Performance Trend", font=dict(size=14, color=TEXT_COLOR), x=0.01),
        xaxis=dict(**AXIS_STYLE, title="Season"),
        yaxis=dict(**AXIS_STYLE, title="Value"),
        height=340, margin=MARGIN_DEFAULT, legend=LEGEND_DEFAULT,
    )
    return fig


def boundary_donut(player: Dict) -> go.Figure:
    fours_runs = player.get("fours", 0) * 4
    sixes_runs = player.get("sixes", 0) * 6
    total      = player.get("runs", 0)
    other      = max(0, total - fours_runs - sixes_runs)

    fig = go.Figure(go.Pie(
        values=[fours_runs, sixes_runs, other],
        labels=["Fours", "Sixes", "Other"],
        hole=0.58,
        marker_colors=["#1A3A6B", "#C0392B", "#E4E9F0"],
        textinfo="label+percent",
        textfont=dict(color=TEXT_COLOR, size=12, family="Barlow"),
        hovertemplate="<b>%{label}</b><br>Runs: %{value}<br>Share: %{percent}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(
            text=player['name'] + "<br><sup>Run Distribution</sup>",
            font=dict(size=13, color=TEXT_COLOR), x=0.5, xanchor="center",
        ),
        showlegend=True,
        legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center",
                    bgcolor="rgba(255,255,255,0.9)", font=dict(color=TEXT_COLOR, size=11)),
        height=300, margin=dict(l=10, r=10, t=60, b=10),
    )
    return fig

def season_trend_runs(players: List[Dict]) -> go.Figure:
    """Line chart of runs per season for each player."""
    fig = go.Figure()

    for i, player in enumerate(players):
        season_data = player.get("season_runs", {})
        if not season_data:
            continue
        seasons = [str(s) for s in sorted(season_data.keys(), key=lambda x: int(x))]
        values  = [season_data[s] for s in seasons]
        color   = PLAYER_COLORS[i % len(PLAYER_COLORS)]

        fig.add_trace(go.Scatter(
            x=seasons, y=values,
            mode="lines+markers",
            name=player["name"],
            line=dict(color=color, width=2.5),
            marker=dict(size=7, color=color,
                        line=dict(width=1.5, color=BG_COLOR)),
            fill="tozeroy",
            fillcolor=_hex_to_rgba(color, 0.06),
            hovertemplate=(
                "<b>" + player["name"] + "</b><br>"
                "Season: %{x}<br>"
                "Runs: %{y}<extra></extra>"
            ),
        ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(
            text="Runs Per Season",
            font=dict(size=14, color=TEXT_COLOR, family="Barlow"),
            x=0.01
        ),
        xaxis=dict(**AXIS_STYLE, title="Season",
           tickmode="array",
           tickvals=list(range(2008, 2027)),
           ticktext=[str(y) for y in range(2008, 2027)]),
        yaxis=dict(**AXIS_STYLE, title="Runs"),
        height=340,
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )
    return fig


def season_trend_wickets(players: List[Dict]) -> go.Figure:
    """Line chart of wickets per season for each player."""
    fig = go.Figure()

    for i, player in enumerate(players):
        season_data = player.get("season_wickets", {})
        if not season_data:
            continue
        seasons = [str(s) for s in sorted(season_data.keys(), key=lambda x: int(x))]
        values  = [season_data[s] for s in seasons]
        color   = PLAYER_COLORS[i % len(PLAYER_COLORS)]

        fig.add_trace(go.Scatter(
            x=seasons, y=values,
            mode="lines+markers",
            name=player["name"],
            line=dict(color=color, width=2.5),
            marker=dict(size=7, color=color,
                        line=dict(width=1.5, color=BG_COLOR)),
            fill="tozeroy",
            fillcolor=_hex_to_rgba(color, 0.06),
            hovertemplate=(
                "<b>" + player["name"] + "</b><br>"
                "Season: %{x}<br>"
                "Wickets: %{y}<extra></extra>"
            ),
        ))

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(
            text="Wickets Per Season",
            font=dict(size=14, color=TEXT_COLOR, family="Barlow"),
            x=0.01
        ),
        xaxis=dict(**AXIS_STYLE, title="Season",
           tickmode="array",
           tickvals=list(range(2008, 2027)),
           ticktext=[str(y) for y in range(2008, 2027)]),
        yaxis=dict(**AXIS_STYLE, title="Wickets"),
        height=340,
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )
    return fig
