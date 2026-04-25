"""
Match Prediction Page v3
- Pre-toss mode (predict without toss info)
- Post-toss mode (full prediction with toss)
- Factor breakdown chart showing what influenced the prediction
- ML model info display
- Season selector
- Improved CSS throughout
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.api_client import fetch_win_prediction
from config import IPL_TEAMS, IPL_VENUES


# ── Design tokens ─────────────────────────────────────────────────────────────
NAVY    = "#0B1F3A"
BLUE    = "#1A3A6B"
BLUE2   = "#2F5FA0"
RED     = "#C0392B"
TEAL    = "#0D7A6E"
GOLD    = "#B45309"
BG      = "#F4F7FB"
CARD    = "#FFFFFF"
BORDER  = "#DDE6F0"
TEXT    = "#0A1628"
MUTED   = "#5A6E8A"
HINT    = "#8A9BB0"


def _section_heading(text: str):
    st.markdown(
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:13px;'
        'font-weight:800;color:' + BLUE + ';text-transform:uppercase;letter-spacing:2.5px;'
        'padding-bottom:8px;border-bottom:2px solid ' + BLUE + ';margin:28px 0 18px 0;">'
        + text + '</div>',
        unsafe_allow_html=True,
    )


def _get_team_logo_src(team: str) -> str:
    try:
        from assets.team_logos import get_logo
        key_map = {
            "Chennai Super Kings":          "csk",
            "Delhi Capitals":               "dc",
            "Gujarat Titans":               "gt",
            "Kolkata Knight Riders":        "kkr",
            "Lucknow Super Giants":         "lsg",
            "Mumbai Indians":               "mi",
            "Punjab Kings":                 "pk",
            "Rajasthan Royals":             "rr",
            "Royal Challengers Bengaluru":  "rcb",
            "Royal Challengers Bangalore":  "rcb",
            "Sunrisers Hyderabad":          "srh",
            "Rising Pune Supergiant":       "rps",
            "Gujarat Lions":                "gl",
            "Deccan Chargers":              "dc_old",
            "Kochi Tuskers Kerala":         "ktk",
            "Pune Warriors":                "pw",
        }
        return get_logo(key_map.get(team, ""))
    except Exception:
        return ""


def _team_avatar(team: str, size: int = 56) -> str:
    src = _get_team_logo_src(team)
    sz  = str(size)
    if src:
        return (
            '<div style="width:' + sz + 'px;height:' + sz + 'px;'
            'display:flex;align-items:center;justify-content:center;">'
            '<img src="' + src + '" style="width:' + sz + 'px;height:' + sz + 'px;'
            'object-fit:contain;" alt="' + team + '">'
            '</div>'
        )
    # Fallback — coloured initials circle
    initials = "".join(w[0] for w in team.split()[:2]).upper()
    return (
        '<div style="width:' + sz + 'px;height:' + sz + 'px;'
        'background:' + BLUE + ';border-radius:50%;'
        'display:flex;align-items:center;justify-content:center;">'
        '<span style="color:#FFF;font-size:' + str(size // 3) + 'px;'
        'font-weight:800;font-family:\'Barlow Condensed\',sans-serif;">'
        + initials + '</span>'
        '</div>'
    )


def _probability_gauge(team_a: str, team_b: str,
                        prob_a: float, prob_b: float) -> go.Figure:
    pct_a = round(prob_a * 100, 1)
    pct_b = round(prob_b * 100, 1)
    fig   = go.Figure()

    fig.add_trace(go.Bar(
        x=[pct_a], y=[""], orientation="h", name=team_a,
        marker_color=BLUE, marker_line_width=0,
        text=str(pct_a) + "%", textposition="inside",
        textfont=dict(color="#FFFFFF", size=16, family="Barlow Condensed, sans-serif"),
        hovertemplate="<b>" + team_a + "</b><br>Win probability: " + str(pct_a) + "%<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=[pct_b], y=[""], orientation="h", name=team_b,
        marker_color=RED, marker_line_width=0,
        text=str(pct_b) + "%", textposition="inside",
        textfont=dict(color="#FFFFFF", size=16, family="Barlow Condensed, sans-serif"),
        hovertemplate="<b>" + team_b + "</b><br>Win probability: " + str(pct_b) + "%<extra></extra>",
    ))

    fig.update_layout(
        barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=80,
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False,
        xaxis=dict(range=[0, 100], showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False),
        font=dict(family="Barlow Condensed, sans-serif"),
    )
    return fig


def _factor_breakdown_chart(factors: dict, team_a: str, team_b: str) -> go.Figure:
    """Horizontal grouped bar chart showing each factor's contribution."""
    label_map = {
        "head_to_head":    "Head to Head",
        "overall_form":    "Overall Form",
        "venue_record":    "Venue Record",
        "recent_form":     "Recent Form",
        "toss_advantage":  "Toss Advantage",
    }

    labels, vals_a, vals_b = [], [], []
    for key, label in label_map.items():
        if key in factors and factors[key] != "not available yet":
            val = factors[key]
            if isinstance(val, dict):
                labels.append(label)
                vals_a.append(round(val.get("team_a", 50), 1))
                vals_b.append(round(val.get("team_b", 50), 1))

    if not labels:
        return None

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name=team_a, y=labels, x=vals_a,
        orientation="h",
        marker_color=BLUE, marker_line_width=0,
        text=[str(v) + "%" for v in vals_a],
        textposition="auto",
        textfont=dict(color="#FFFFFF", size=12, family="Barlow, sans-serif"),
        hovertemplate="<b>" + team_a + "</b><br>%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name=team_b, y=labels, x=vals_b,
        orientation="h",
        marker_color=RED, marker_line_width=0,
        text=[str(v) + "%" for v in vals_b],
        textposition="auto",
        textfont=dict(color="#FFFFFF", size=12, family="Barlow, sans-serif"),
        hovertemplate="<b>" + team_b + "</b><br>%{y}: %{x:.1f}%<extra></extra>",
    ))

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        height=max(280, len(labels) * 56),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(
            orientation="h", y=1.08, x=0.5, xanchor="center",
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT, size=12, family="Barlow, sans-serif"),
        ),
        xaxis=dict(
            range=[0, 100],
            showgrid=True,
            gridcolor="#EEF2F8",
            ticksuffix="%",
            tickfont=dict(color=HINT, size=11),
            zeroline=False,
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(color=TEXT, size=12, family="Barlow, sans-serif"),
        ),
        font=dict(family="Barlow, sans-serif"),
    )
    return fig


def _result_card(team_a: str, team_b: str,
                  prob_a: float, prob_b: float,
                  mode: str = "post_toss",
                  model_name: str = "") -> str:
    pct_a  = round(prob_a * 100, 1)
    pct_b  = round(prob_b * 100, 1)
    winner = team_a if prob_a >= prob_b else team_b
    wpct   = max(pct_a, pct_b)

    src_a  = _get_team_logo_src(team_a)
    src_b  = _get_team_logo_src(team_b)
    src_w  = _get_team_logo_src(winner)

    logo_a = ('<img src="' + src_a + '" style="width:64px;height:64px;object-fit:contain;">'
              if src_a else
              '<div style="width:64px;height:64px;background:' + BLUE + ';border-radius:50%;'
              'display:flex;align-items:center;justify-content:center;">'
              '<span style="color:#FFF;font-size:20px;font-weight:800;">'
              + "".join(w[0] for w in team_a.split()[:2]).upper() + '</span></div>')

    logo_b = ('<img src="' + src_b + '" style="width:64px;height:64px;object-fit:contain;">'
              if src_b else
              '<div style="width:64px;height:64px;background:' + RED + ';border-radius:50%;'
              'display:flex;align-items:center;justify-content:center;">'
              '<span style="color:#FFF;font-size:20px;font-weight:800;">'
              + "".join(w[0] for w in team_b.split()[:2]).upper() + '</span></div>')

    logo_w = ('<img src="' + src_w + '" style="width:24px;height:24px;'
              'object-fit:contain;vertical-align:middle;margin-right:6px;">'
              if src_w else "")

    # Confidence label
    conf = abs(pct_a - pct_b)
    if conf >= 20:
        conf_label = "High Confidence"
        conf_color = TEAL
    elif conf >= 10:
        conf_label = "Moderate Confidence"
        conf_color = GOLD
    else:
        conf_label = "Close Match"
        conf_color = RED

    # Mode badge
    mode_badge = (
        '<span style="background:#E8F0FB;color:' + BLUE + ';font-size:10px;'
        'font-weight:700;padding:3px 10px;border-radius:3px;'
        'text-transform:uppercase;letter-spacing:1px;margin-left:8px;">'
        + ("Pre-Toss" if mode == "pre_toss" else "Post-Toss") +
        '</span>'
    )

    # Model badge
    model_badge = ""
    if model_name:
        model_badge = (
            '<span style="background:#F0F7F4;color:' + TEAL + ';font-size:10px;'
            'font-weight:700;padding:3px 10px;border-radius:3px;'
            'text-transform:uppercase;letter-spacing:1px;margin-left:6px;">'
            + ("ML Model" if "ML" in model_name or "Logistic" in model_name or "Forest" in model_name
               else "Statistical") +
            '</span>'
        )

    # Progress bars
    bar_a = (
        '<div style="background:#E0EAF5;border-radius:4px;height:8px;margin-top:14px;">'
        '<div style="background:' + BLUE + ';width:' + str(pct_a) + '%;'
        'height:8px;border-radius:4px;transition:width 0.6s ease;"></div>'
        '</div>'
    )
    bar_b = (
        '<div style="background:#FAE8E6;border-radius:4px;height:8px;margin-top:14px;">'
        '<div style="background:' + RED + ';width:' + str(pct_b) + '%;'
        'height:8px;border-radius:4px;transition:width 0.6s ease;"></div>'
        '</div>'
    )

    # Team cards
    def team_card(team, pct, logo_html, color, bar_html, is_winner):
        border = '2px solid ' + color if is_winner else '1px solid ' + BORDER
        shadow = '0 4px 16px rgba(26,58,107,0.12)' if is_winner else 'none'
        winner_crown = (
            '<div style="position:absolute;top:-10px;left:50%;transform:translateX(-50%);">'
            '<span style="background:' + color + ';color:#FFF;font-size:9px;font-weight:800;'
            'padding:2px 10px;border-radius:10px;text-transform:uppercase;letter-spacing:1px;">'
            'Predicted Winner</span></div>'
            if is_winner else ""
        )
        return (
            '<div style="background:' + CARD + ';border:' + border + ';'
            'border-radius:8px;padding:22px 18px;text-align:center;'
            'position:relative;box-shadow:' + shadow + ';">'
            + winner_crown +
            '<div style="display:flex;justify-content:center;margin-bottom:12px;">'
            + logo_html + '</div>'
            '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:14px;'
            'font-weight:700;color:' + MUTED + ';margin-bottom:4px;'
            'text-transform:uppercase;letter-spacing:0.5px;">' + team + '</div>'
            '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:52px;'
            'font-weight:800;color:' + color + ';line-height:1;">'
            + str(pct) +
            '<span style="font-size:24px;">%</span></div>'
            '<div style="color:' + HINT + ';font-size:11px;margin-top:2px;">Win Probability</div>'
            + bar_html +
            '</div>'
        )

    card_a = team_card(team_a, pct_a, logo_a, BLUE, bar_a, prob_a >= prob_b)
    card_b = team_card(team_b, pct_b, logo_b, RED,  bar_b, prob_b > prob_a)

    # VS divider
    vs_div = (
        '<div style="display:flex;align-items:center;justify-content:center;">'
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:28px;'
        'font-weight:800;color:' + BORDER + ';letter-spacing:4px;">VS</div>'
        '</div>'
    )

    # Confidence strip
    conf_strip = (
        '<div style="background:#F8FAFB;border:1px solid ' + BORDER + ';'
        'border-radius:6px;padding:10px 18px;margin-top:14px;'
        'display:flex;align-items:center;justify-content:space-between;">'
        '<div style="display:flex;align-items:center;gap:8px;">'
        '<div style="width:8px;height:8px;background:' + conf_color + ';border-radius:50%;"></div>'
        '<span style="color:' + conf_color + ';font-size:12px;font-weight:700;">'
        + conf_label + '</span>'
        '<span style="color:' + HINT + ';font-size:12px;">— ' + str(round(conf, 1)) + '% margin</span>'
        '</div>'
        '<div>' + mode_badge + model_badge + '</div>'
        '</div>'
    )

    return (
        '<div style="background:' + CARD + ';border:1px solid ' + BORDER + ';'
        'border-radius:8px;padding:24px;margin-bottom:8px;'
        'box-shadow:0 2px 12px rgba(10,22,40,0.06);">'
        '<div style="display:grid;grid-template-columns:1fr auto 1fr;'
        'gap:16px;align-items:center;">'
        + card_a + vs_div + card_b +
        '</div>'
        + conf_strip +
        '</div>'
    )


def _match_context_card(venue: str, toss_winner: str,
                         toss_decision: str, season: int,
                         team_a: str, team_b: str) -> str:
    items = [
        ("Venue",         venue or "Not specified"),
        ("Season",        str(season)),
        ("Toss Winner",   toss_winner if toss_winner else "Not yet"),
        ("Toss Decision", toss_decision.upper() if toss_decision else "Not yet"),
    ]
    cells = ""
    for label, val in items:
        cells += (
            '<div style="padding:12px 16px;border-right:1px solid ' + BORDER + ';">'
            '<div style="color:' + HINT + ';font-size:10px;text-transform:uppercase;'
            'letter-spacing:1px;margin-bottom:4px;">' + label + '</div>'
            '<div style="color:' + TEXT + ';font-size:14px;font-weight:600;">' + val + '</div>'
            '</div>'
        )
    return (
        '<div style="background:' + CARD + ';border:1px solid ' + BORDER + ';'
        'border-radius:6px;overflow:hidden;margin-top:8px;">'
        '<div style="background:#F4F7FB;padding:10px 16px;border-bottom:1px solid ' + BORDER + ';">'
        '<span style="color:' + MUTED + ';font-size:10px;text-transform:uppercase;'
        'letter-spacing:1.5px;font-weight:700;">Match Details Used for Prediction</span>'
        '</div>'
        '<div style="display:grid;grid-template-columns:repeat(4,1fr);">'
        + cells +
        '</div>'
        '</div>'
    )


def _how_it_works_card() -> str:
    features = [
        ("H2H Record",     "Head-to-head win % between the two teams"),
        ("Overall Form",   "Career win % for each team across all seasons"),
        ("Venue Record",   "Win % at this specific ground"),
        ("Recent Form",    "Win % in last 10 matches"),
        ("Toss Advantage", "Historical win % when winning toss (bat/field)"),
        ("ML Model",       "Logistic Regression trained on 1,146 IPL matches"),
    ]
    rows = ""
    for i, (label, desc) in enumerate(features):
        bg = CARD if i % 2 == 0 else "#F8FAFB"
        rows += (
            '<tr style="background:' + bg + ';">'
            '<td style="padding:10px 16px;font-size:12px;font-weight:700;'
            'color:' + BLUE + ';white-space:nowrap;">' + label + '</td>'
            '<td style="padding:10px 16px;font-size:12px;color:' + MUTED + ';">' + desc + '</td>'
            '</tr>'
        )
    return (
        '<div style="background:' + CARD + ';border:1px solid ' + BORDER + ';'
        'border-radius:6px;overflow:hidden;">'
        '<div style="background:linear-gradient(108deg,' + NAVY + ',' + BLUE + ');'
        'padding:12px 18px;">'
        '<span style="color:#FFF;font-size:11px;font-weight:800;'
        'text-transform:uppercase;letter-spacing:2px;">How the Prediction Works</span>'
        '</div>'
        '<table style="width:100%;border-collapse:collapse;">'
        + rows +
        '</table>'
        '</div>'
    )


def render_match_prediction():
    st.markdown(
        '<p style="color:' + MUTED + ';font-size:14px;margin:0 0 20px 0;">'
        'Select match details to get an ML-powered win probability prediction '
        'based on historical IPL data processed by Apache Spark + HDFS.</p>',
        unsafe_allow_html=True,
    )

    # ── Match Details ──────────────────────────────────────────────────────────
    _section_heading("Match Details")

    tc1, tc2 = st.columns(2)
    with tc1:
        team_a = st.selectbox("Team A", IPL_TEAMS, index=0, key="pred_team_a")
        src_a  = _get_team_logo_src(team_a)
        if src_a:
            st.markdown(
                '<div style="text-align:center;margin-top:6px;">'
                '<img src="' + src_a + '" style="width:56px;height:56px;'
                'object-fit:contain;"></div>',
                unsafe_allow_html=True,
            )

    with tc2:
        default_b = 1 if len(IPL_TEAMS) > 1 else 0
        team_b = st.selectbox("Team B", IPL_TEAMS, index=default_b, key="pred_team_b")
        src_b  = _get_team_logo_src(team_b)
        if src_b:
            st.markdown(
                '<div style="text-align:center;margin-top:6px;">'
                '<img src="' + src_b + '" style="width:56px;height:56px;'
                'object-fit:contain;"></div>',
                unsafe_allow_html=True,
            )

    if team_a == team_b:
        st.warning("Team A and Team B must be different.")
        return

    st.markdown("<br>", unsafe_allow_html=True)

    vc1, vc2 = st.columns(2)
    with vc1:
        venue  = st.selectbox("Venue", IPL_VENUES, index=0, key="pred_venue")
    with vc2:
        season = st.selectbox(
            "Season",
            list(range(2026, 2007, -1)),
            index=0,
            key="pred_season"
        )

    # ── Toss Section ───────────────────────────────────────────────────────────
    _section_heading("Toss Details (Optional)")

    st.markdown(
        '<p style="color:' + MUTED + ';font-size:13px;margin:-10px 0 12px 0;">'
        'Leave blank to predict before toss. Fill in after toss for updated prediction.</p>',
        unsafe_allow_html=True,
    )

    toss_col1, toss_col2, toss_col3 = st.columns(3)
    with toss_col1:
        toss_known = st.toggle("Toss has happened", value=False, key="toss_known")
    with toss_col2:
        toss_winner = ""
        if toss_known:
            toss_winner = st.selectbox(
                "Toss Winner", [team_a, team_b], index=0, key="pred_toss_winner"
            )
    with toss_col3:
        toss_decision = ""
        if toss_known:
            toss_decision = st.selectbox(
                "Toss Decision", ["bat", "field"], index=0, key="pred_toss_decision"
            )

    # Show toss status
    if toss_known and toss_winner:
        st.markdown(
            '<div style="background:#E8F4F0;border:1px solid #B8DDD6;border-radius:5px;'
            'padding:10px 16px;margin:8px 0;display:flex;align-items:center;gap:10px;">'
            '<div style="width:8px;height:8px;background:' + TEAL + ';border-radius:50%;"></div>'
            '<span style="color:' + TEAL + ';font-size:13px;font-weight:600;">'
            + toss_winner + ' won the toss and elected to ' + toss_decision +
            '</span></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="background:#FFF8E8;border:1px solid #F5DFA0;border-radius:5px;'
            'padding:10px 16px;margin:8px 0;display:flex;align-items:center;gap:10px;">'
            '<div style="width:8px;height:8px;background:' + GOLD + ';border-radius:50%;"></div>'
            '<span style="color:' + GOLD + ';font-size:13px;font-weight:600;">'
            'Pre-toss prediction — based on historical data only'
            '</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Predict Button ─────────────────────────────────────────────────────────
    btn_col, _ = st.columns([2, 5])
    with btn_col:
        predict_clicked = st.button(
            "Predict Winner",
            type="primary",
            use_container_width=True,
            key="predict_btn"
        )

    if not predict_clicked:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(_how_it_works_card(), unsafe_allow_html=True)
        return

    # ── Prediction ─────────────────────────────────────────────────────────────
    _section_heading("Prediction Result")

    with st.spinner("Running ML model on historical IPL data..."):
        try:
            result = fetch_win_prediction(
                team_a=team_a,
                team_b=team_b,
                venue=venue,
                toss_winner=toss_winner,
                toss_decision=toss_decision,
                format="IPL",
                season=season,
            )
        except Exception as e:
            st.error("Prediction failed: " + str(e))
            return

    if not result:
        st.error("No prediction returned from backend.")
        return

    prob_a     = result.get("team_a_win_prob", 0.5)
    prob_b     = result.get("team_b_win_prob", 0.5)
    mode       = result.get("mode", "post_toss" if toss_known else "pre_toss")
    model_name = result.get("model", "")
    factors    = result.get("factors", {})
    features   = result.get("features", {})

    # Result card
    st.markdown(
        _result_card(team_a, team_b, prob_a, prob_b, mode, model_name),
        unsafe_allow_html=True,
    )

    # Gauge bar
    st.plotly_chart(
        _probability_gauge(team_a, team_b, prob_a, prob_b),
        use_container_width=True,
    )

    # ── Factor Breakdown ───────────────────────────────────────────────────────
    if factors:
        _section_heading("Prediction Factor Breakdown")

        fig = _factor_breakdown_chart(factors, team_a, team_b)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    # ── ML Feature Values ──────────────────────────────────────────────────────
    if features:
        _section_heading("ML Model Input Features")

        feature_labels = {
            "h2h_win_pct":           ("Head-to-Head Win %",   BLUE),
            "team_a_overall_pct":    ("Overall Win % (Team A)", BLUE),
            "team_b_overall_pct":    ("Overall Win % (Team B)", RED),
            "venue_win_pct_a":       ("Venue Win % (Team A)",  TEAL),
            "recent_win_pct_a":      ("Recent Form (Team A)",  BLUE),
            "recent_win_pct_b":      ("Recent Form (Team B)",  RED),
            "toss_advantage":        ("Toss Advantage",        GOLD),
            "overall_win_pct_diff":  ("Win % Difference",      MUTED),
            "recent_win_pct_diff":   ("Recent Form Difference",MUTED),
        }

        cols = st.columns(3)
        for i, (key, (label, color)) in enumerate(feature_labels.items()):
            if key in features:
                val = features[key]
                pct = round(float(val) * 100, 1) if abs(float(val)) <= 1.0 else round(float(val), 1)
                with cols[i % 3]:
                    st.markdown(
                        '<div style="background:' + CARD + ';border:1px solid ' + BORDER + ';'
                        'border-top:3px solid ' + color + ';border-radius:6px;'
                        'padding:12px 14px;margin-bottom:10px;">'
                        '<div style="color:' + HINT + ';font-size:10px;text-transform:uppercase;'
                        'letter-spacing:1px;margin-bottom:4px;">' + label + '</div>'
                        '<div style="color:' + color + ';font-size:22px;font-weight:800;'
                        'font-family:\'Barlow Condensed\',sans-serif;">'
                        + str(pct) + '%'
                        '</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )

    # ── Match context recap ────────────────────────────────────────────────────
    st.markdown(
        _match_context_card(venue, toss_winner, toss_decision, season, team_a, team_b),
        unsafe_allow_html=True,
    )

    # ── Disclaimer ────────────────────────────────────────────────────────────
    st.markdown(
        '<div style="color:' + HINT + ';font-size:11px;margin-top:12px;'
        'padding:8px 12px;border-left:3px solid ' + BORDER + ';">'
        'Prediction powered by a Logistic Regression model trained on 1,146 historical IPL matches '
        'stored in HDFS and processed by Apache Spark. '
        'AUC-ROC: 0.6346 | Accuracy: 59.1% on 2023-2026 test data. '
        'Cricket has inherent unpredictability — use as reference only.'
        '</div>',
        unsafe_allow_html=True,
    )
