"""
Player Comparison v5 — fixes:
1. No HTML comments (<!-- -->) inside st.markdown strings — they render as raw text
2. Player photos enlarged to 130px (cut-off ICC style, not circular crop)
3. All HTML built via string concatenation, no f-string quoting issues
4. Brand logo watermark in header
"""

import streamlit as st
from typing import List, Dict

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.api_client import fetch_player_list, fetch_compare_players, fetch_player_h2h
from utils.player_images import get_player_image_url, PLACEHOLDER_URL
from components.charts import (
    multi_bar_comparison, radar_chart, season_trend,
    season_trend_runs, season_trend_wickets,
    boundary_donut, PLAYER_COLORS
)
from utils.api_client import fetch_player_list, fetch_compare_players, fetch_player_h2h, fetch_player_season_trend

try:
    from assets.brand_logo import BRAND_LOGO
except Exception:
    BRAND_LOGO = ""


def _section_heading(text: str):
    st.markdown(
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:14px;'
        'font-weight:800;color:#1A3A6B;text-transform:uppercase;letter-spacing:2px;'
        'padding-bottom:8px;border-bottom:2px solid #1A3A6B;margin:24px 0 16px 0;">'
        + text + '</div>',
        unsafe_allow_html=True,
    )


def _player_photo_html(name: str, size: int = 130) -> str:
    """
    ICC-style player photo: tall rectangle, not circle.
    Cut from top (shows face/shoulders), slight shadow.
    """
    url = get_player_image_url(name)
    # Use string concat to avoid f-string quoting issues with base64 PLACEHOLDER_URL
    return (
        '<div style="width:' + str(size) + 'px;height:' + str(int(size * 1.15)) + 'px;'
        'overflow:hidden;flex-shrink:0;border-radius:8px;'
        'box-shadow:0 4px 16px rgba(0,0,0,0.35);">'
        '<img src="' + url + '" alt="' + name + '" '
        'style="width:100%;height:100%;object-fit:cover;object-position:top center;" '
        'onerror="this.src=\'' + PLACEHOLDER_URL + '\'">'
        '</div>'
    )


def _build_player_header_html(players_data: List[Dict], format_filter: str) -> str:
    """
    ICC-style two-player dark comparison banner.
    Uses string concatenation instead of f-strings to avoid HTML comment and
    base64 quoting issues.
    """
    n = len(players_data)

    # Brand watermark (subtle, like ICC's pattern)
    watermark = ""
    if BRAND_LOGO:
        watermark = (
            '<img src="' + BRAND_LOGO + '" alt="" '
            'style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);'
            'width:320px;height:auto;opacity:0.04;pointer-events:none;">'
        )

    if n == 2:
        p1, p2 = players_data[0], players_data[1]
        c1, c2 = PLAYER_COLORS[0], PLAYER_COLORS[1]

        ph1 = _player_photo_html(p1["name"], 130)
        ph2 = _player_photo_html(p2["name"], 130)

        ipl1 = ""
        if p1.get("ipl_team") and format_filter == "IPL":
            ipl1 = (
                '<span style="background:rgba(255,255,255,0.12);'
                'border:1px solid rgba(255,255,255,0.2);color:#D0DFF0;'
                'font-size:10px;padding:2px 8px;border-radius:3px;margin-left:6px;">'
                + p1["ipl_team"] + '</span>'
            )
        ipl2 = ""
        if p2.get("ipl_team") and format_filter == "IPL":
            ipl2 = (
                '<span style="background:rgba(255,255,255,0.12);'
                'border:1px solid rgba(255,255,255,0.2);color:#D0DFF0;'
                'font-size:10px;padding:2px 8px;border-radius:3px;margin-left:6px;">'
                + p2["ipl_team"] + '</span>'
            )

        html = (
            '<div style="background:linear-gradient(108deg,#081320 0%,#1A3A6B 100%);'
            'border-radius:6px;padding:28px 32px;margin-bottom:20px;'
            'box-shadow:0 2px 10px rgba(10,22,40,0.20);position:relative;overflow:hidden;">'
            + watermark +
            '<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:16px;">'

            # Player 1 — LEFT (photo on left, text on right of photo)
            '<div style="display:flex;align-items:flex-end;gap:18px;flex:1;">'
            + ph1 +
            '<div style="padding-bottom:8px;">'
            '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:28px;'
            'font-weight:800;color:#FFFFFF;letter-spacing:0.5px;line-height:1.1;">'
            + p1["name"] + '</div>'
            '<div style="color:#A0B8D0;font-size:13px;margin-top:5px;">'
            + p1.get("role", "—") + ipl1 +
            '</div>'
            '<div style="margin-top:10px;">'
            '<span style="background:' + c1 + ';color:#FFF;font-size:10px;font-weight:700;'
            'padding:3px 10px;border-radius:3px;text-transform:uppercase;letter-spacing:1px;">'
            + format_filter + '</span>'
            '</div>'
            '</div>'
            '</div>'

            # VS centre
            '<div style="text-align:center;flex-shrink:0;padding-bottom:12px;">'
            '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:36px;'
            'font-weight:800;color:rgba(255,255,255,0.12);letter-spacing:4px;">VS</div>'
            '</div>'

            # Player 2 — RIGHT (text on left of photo, photo on right)
            '<div style="display:flex;align-items:flex-end;gap:18px;flex:1;justify-content:flex-end;">'
            '<div style="text-align:right;padding-bottom:8px;">'
            '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:28px;'
            'font-weight:800;color:#FFFFFF;letter-spacing:0.5px;line-height:1.1;">'
            + p2["name"] + '</div>'
            '<div style="color:#A0B8D0;font-size:13px;margin-top:5px;">'
            + p2.get("role", "—") + ipl2 +
            '</div>'
            '<div style="margin-top:10px;text-align:right;">'
            '<span style="background:' + c2 + ';color:#FFF;font-size:10px;font-weight:700;'
            'padding:3px 10px;border-radius:3px;text-transform:uppercase;letter-spacing:1px;">'
            + format_filter + '</span>'
            '</div>'
            '</div>'
            + ph2 +
            '</div>'

            '</div>'  # end flex row
            '</div>'  # end outer card
        )
        return html

    else:
        # 3-4 players: grid of cards
        cards = ""
        for i, p in enumerate(players_data):
            c   = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            ph  = _player_photo_html(p["name"], 80)
            ipl = ""
            if p.get("ipl_team") and format_filter == "IPL":
                ipl = (
                    '<span style="background:rgba(26,58,107,0.1);border:1px solid #C0CDE0;'
                    'color:#1A3A6B;font-size:10px;padding:2px 8px;border-radius:3px;">'
                    + p["ipl_team"] + '</span>'
                )
            cards += (
                '<div style="background:#FFFFFF;border:1px solid #DDE6F0;'
                'border-top:4px solid ' + c + ';border-radius:5px;'
                'padding:16px;display:flex;align-items:center;gap:14px;">'
                + ph +
                '<div>'
                '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:19px;'
                'font-weight:800;color:#0A1628;">' + p["name"] + '</div>'
                '<div style="color:#5A6E8A;font-size:12px;margin-top:3px;">'
                + p.get("role", "—") + " " + ipl +
                '</div>'
                '<span style="background:' + c + ';color:#FFF;font-size:9px;font-weight:700;'
                'padding:2px 8px;border-radius:3px;text-transform:uppercase;'
                'letter-spacing:1px;margin-top:6px;display:inline-block;">'
                + format_filter + '</span>'
                '</div>'
                '</div>'
            )
        col_count = str(n)
        return (
            '<div style="display:grid;grid-template-columns:repeat(' + col_count + ',1fr);'
            'gap:14px;margin-bottom:20px;">'
            + cards +
            '</div>'
        )


def _build_stats_table(players_data: List[Dict]) -> str:
    metrics = [
        ("MATCHES",     "matches",       False),
        ("INNINGS",     "innings",       False),
        ("RUNS",        "runs",          True),
        ("AVERAGE",     "average",       True),
        ("STRIKE RATE", "strike_rate",   True),
        ("FOURS",       "fours",         True),
        ("SIXES",       "sixes",         True),
        ("HALF CENTS",  "fifties",       True),
        ("CENTURIES",   "hundreds",      True),
    ]
    if any(p.get("wickets", 0) > 0 for p in players_data):
        metrics += [
            ("WICKETS",  "wickets",         True),
            ("ECONOMY",  "economy",         False),
            ("BOWL AVG", "bowling_average", False),
        ]

    # Header with mini circular photo + first name
    header_cells = '<th style="width:150px;text-align:left;padding-left:20px;">METRIC</th>'
    for i, p in enumerate(players_data):
        c       = PLAYER_COLORS[i % len(PLAYER_COLORS)]
        img_url = get_player_image_url(p["name"])
        first   = p["name"].split()[0].upper()
        header_cells += (
            '<th style="color:' + c + ';font-size:12px;font-weight:800;letter-spacing:0.8px;">'
            '<div style="display:flex;align-items:center;justify-content:center;gap:8px;">'
            '<img src="' + img_url + '" '
            'onerror="this.src=\'' + PLACEHOLDER_URL + '\'" '
            'style="width:28px;height:28px;border-radius:50%;object-fit:cover;'
            'object-position:top;border:2px solid ' + c + ';">'
            + first +
            '</div></th>'
        )

    rows_html = ""
    for idx, (label, key, has_best) in enumerate(metrics):
        vals    = [p.get(key, None) for p in players_data]
        numeric = [v for v in vals if v is not None and v != 0]
        if has_best and numeric:
            best_val = min(numeric) if key in ("economy", "bowling_average") else max(numeric)
        else:
            best_val = None

        cells = (
            '<td style="color:#5A6E8A;font-size:11px;text-transform:uppercase;'
            'letter-spacing:0.8px;padding-left:20px;text-align:left;">'
            + label + '</td>'
        )
        for i, (p, val) in enumerate(zip(players_data, vals)):
            color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            if val is None or (val == 0 and key not in ("matches", "innings", "runs")):
                display = "&#8212;"
                style   = "color:#B0BEC8;font-weight:500;"
            else:
                display  = ("{:,.2f}".format(val) if isinstance(val, float)
                            else "{:,}".format(val))
                is_best  = best_val is not None and val == best_val
                style    = "color:" + color + ";font-weight:" + ("800" if is_best else "600") + ";"
            cells += '<td style="' + style + 'font-size:16px;">' + display + '</td>'

        bg = "#FAFBFC" if idx % 2 == 0 else "#FFFFFF"
        rows_html += '<tr style="background:' + bg + ';">' + cells + '</tr>'

    legend = ""
    for i, p in enumerate(players_data):
        c = PLAYER_COLORS[i % len(PLAYER_COLORS)]
        legend += (
            '<div style="display:inline-flex;align-items:center;gap:6px;margin-right:18px;">'
            '<div style="width:10px;height:10px;background:' + c + ';border-radius:2px;"></div>'
            '<span style="font-size:12px;font-weight:600;color:#3A4E6A;">' + p["name"] + '</span>'
            '</div>'
        )

    return (
        '<style>'
        '.stats-tbl{width:100%;border-collapse:collapse;font-family:\'Barlow\',sans-serif;margin-top:4px;}'
        '.stats-tbl th{background:#F0F4FA;padding:10px 16px;text-align:center;'
        'border-bottom:2px solid #DDE6F0;font-family:\'Barlow Condensed\',sans-serif;'
        'font-size:13px;letter-spacing:1px;}'
        '.stats-tbl td{padding:12px 16px;text-align:center;border-bottom:1px solid #EEF2F7;}'
        '.stats-tbl tr:last-child td{border-bottom:none;}'
        '</style>'
        '<div style="margin-bottom:8px;padding:4px 0;">' + legend + '</div>'
        '<div style="background:#FFFFFF;border:1px solid #DDE6F0;border-radius:5px;overflow:hidden;">'
        '<table class="stats-tbl">'
        '<thead><tr>' + header_cells + '</tr></thead>'
        '<tbody>' + rows_html + '</tbody>'
        '</table>'
        '</div>'
    )


def _build_h2h_table(players_data: List[Dict]) -> str:
    metrics = [
        ("Matches",         "matches",        True,  False),
        ("Innings",         "innings",        True,  False),
        ("Total Runs",      "runs",           True,  False),
        ("Highest Score",   "highest_score",  True,  False),
        ("Batting Average", "average",        True,  False),
        ("Strike Rate",     "strike_rate",    True,  False),
        ("Fours (4s)",      "fours",          True,  False),
        ("Sixes (6s)",      "sixes",          True,  False),
        ("Half Centuries",  "fifties",        True,  False),
        ("Centuries",       "hundreds",       True,  False),
    ]
    if any(p.get("wickets", 0) > 0 for p in players_data):
        metrics += [
            ("Wickets",      "wickets",         True,  False),
            ("Economy Rate", "economy",         True,  True),
            ("Bowling Avg",  "bowling_average", True,  True),
        ]

    h_cells = '<th style="text-align:left;padding-left:20px;">METRIC</th>'
    for i, p in enumerate(players_data):
        c = PLAYER_COLORS[i % len(PLAYER_COLORS)]
        h_cells += '<th style="color:' + c + ';">' + p["name"].upper() + '</th>'

    rows_html = ""
    for idx, (label, key, has_best, lower_better) in enumerate(metrics):
        vals    = [p.get(key, None) for p in players_data]
        numeric = [v for v in vals if v is not None]
        best_val = None
        if has_best and numeric:
            best_val = min(numeric) if lower_better else max(numeric)
        bg = "#FAFBFC" if idx % 2 == 0 else "#FFFFFF"
        cells = (
            '<td style="color:#6A7F96;font-size:11px;text-transform:uppercase;'
            'letter-spacing:0.8px;font-weight:600;padding-left:20px;">' + label + '</td>'
        )
        for i, val in enumerate(vals):
            color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            if val is None:
                cells += '<td style="color:#B8C4D0;font-size:14px;">&#8212;</td>'
            else:
                fmt    = ("{:,.2f}".format(val) if isinstance(val, float)
                          else "{:,}".format(val))
                weight = "800" if (best_val is not None and val == best_val) else "500"
                cells += (
                    '<td style="color:' + color + ';font-weight:' + weight + ';'
                    'font-size:15px;text-decoration:none;">' + fmt + '</td>'
                )
        rows_html += '<tr style="background:' + bg + ';">' + cells + '</tr>'

    return (
        '<style>'
        '.h2h-v5{width:100%;border-collapse:collapse;font-family:\'Barlow\',sans-serif;}'
        '.h2h-v5 th{background:#EDF1F8;color:#5A6E8A;padding:11px 16px;text-align:center;'
        'border-bottom:2px solid #D8E0ED;font-size:11px;text-transform:uppercase;'
        'letter-spacing:1.2px;font-weight:700;}'
        '.h2h-v5 th:first-child{text-align:left;padding-left:20px;}'
        '.h2h-v5 td{padding:12px 16px;text-align:center;border-bottom:1px solid #EEF2F7;'
        'text-decoration:none!important;}'
        '.h2h-v5 td:first-child{padding-left:20px;}'
        '.h2h-v5 tr:last-child td{border-bottom:none;}'
        '.h2h-v5 tr:hover td{background:#F4F8FF!important;}'
        '</style>'
        '<div style="background:#FFFFFF;border:1px solid #DDE6F0;border-radius:5px;overflow:hidden;">'
        '<table class="h2h-v5">'
        '<thead><tr>' + h_cells + '</tr></thead>'
        '<tbody>' + rows_html + '</tbody>'
        '</table>'
        '</div>'
    )


def render_player_comparison(format_filter: str):
    st.markdown(
        '<p style="color:#5A6E8A;font-size:14px;margin:0 0 16px 0;">'
        'Select 2 to 4 players to compare their career statistics.</p>',
        unsafe_allow_html=True,
    )

    with st.spinner("Loading player roster..."):
        all_players = fetch_player_list()

    col_a, col_b = st.columns([5, 1])
    with col_a:
        selected_players = st.multiselect(
            "Select players (2&#8211;4)",
            options=all_players,
            default=["Virat Kohli", "Rohit Sharma"] if all(
                p in all_players for p in ["Virat Kohli", "Rohit Sharma"]
            ) else all_players[:2],
            max_selections=4,
            placeholder="Type a player name...",
        )
    with col_b:
        st.markdown("<br>", unsafe_allow_html=True)
        st.button("Compare", type="primary", use_container_width=True)

    if len(selected_players) < 2:
        st.info("Please select at least 2 players to compare.")
        return

    with st.spinner("Loading " + format_filter + " data..."):
        players_data = fetch_compare_players(selected_players, format=format_filter)

    if not players_data:
        st.error("No data returned. Check backend connection.")
        return

    # ICC-style player comparison header (no HTML comments inside)
    st.markdown(
        _build_player_header_html(players_data, format_filter),
        unsafe_allow_html=True,
    )

    _section_heading("Key Statistics")
    st.markdown(_build_stats_table(players_data), unsafe_allow_html=True)

    _section_heading("Performance Charts")
    tab1, tab2, tab3, tab4 = st.tabs(["Bar Charts", "Radar", "Season Trend", "Boundaries"])

    with tab1:
        batting_metrics = [
            {"key": "runs",        "label": "Total Runs",     "suffix": ""},
            {"key": "average",     "label": "Batting Avg",    "suffix": ""},
            {"key": "strike_rate", "label": "Strike Rate",    "suffix": ""},
            {"key": "fours",       "label": "Fours",          "suffix": ""},
            {"key": "sixes",       "label": "Sixes",          "suffix": ""},
            {"key": "fifties",     "label": "Half Centuries", "suffix": ""},
        ]
        st.plotly_chart(multi_bar_comparison(players_data, batting_metrics),
                        use_container_width=True)
        if any(p.get("wickets", 0) > 0 for p in players_data):
            st.plotly_chart(multi_bar_comparison(players_data, [
                {"key": "wickets",         "label": "Wickets",     "suffix": ""},
                {"key": "economy",         "label": "Economy",     "suffix": ""},
                {"key": "bowling_average", "label": "Bowling Avg", "suffix": ""},
            ]), use_container_width=True)

    with tab2:
        st.plotly_chart(radar_chart(players_data), use_container_width=True)
        st.caption("All metrics normalized 0-100 for cross-category comparison.")

    with tab3:
        with st.spinner("Loading season trends..."):
            trend_data = fetch_player_season_trend(selected_players, format=format_filter)

        if trend_data and any(
            p.get("season_runs") or p.get("season_wickets") for p in trend_data
        ):
            # Merge trend data into players_data for chart
            trend_map = {p["name"]: p for p in trend_data}
            enriched  = []
            for p in players_data:
                merged = {**p, **trend_map.get(p["name"], {})}
                enriched.append(merged)

            col1, col2 = st.columns(2)
            with col1:
                # Runs trend
                runs_players = [p for p in enriched if p.get("season_runs")]
                if runs_players:
                    st.plotly_chart(
                        season_trend_runs(runs_players),
                        use_container_width=True
                    )
            with col2:
                # Wickets trend
                bowl_players = [p for p in enriched if p.get("season_wickets") and
                            any(v > 0 for v in p["season_wickets"].values())]
                if bowl_players:
                    st.plotly_chart(
                        season_trend_wickets(bowl_players),
                        use_container_width=True
                    )
                elif not runs_players:
                    st.info("No season data available.")
        else:
            st.info("Season trend data not available from backend.")

    with tab4:
        d_cols = st.columns(len(players_data))
        for col, player in zip(d_cols, players_data):
            with col:
                st.plotly_chart(boundary_donut(player), use_container_width=True)

    if len(selected_players) == 2:
        _section_heading("Head-to-Head Summary")
        with st.spinner("Loading head-to-head data..."):
            h2h_data = fetch_player_h2h(
                selected_players[0],
                selected_players[1],
                format=format_filter
            )
        if h2h_data:
            st.markdown(_build_h2h_table(h2h_data), unsafe_allow_html=True)
        else:
            st.info("No common matches found between these two players.")
