"""
Team Rankings v6
- Uses win_pct, wins, losses, matches from our API (no rating/points columns)
- Better CSS — gradient header, polished table, animated bars
- Correct field mapping throughout
"""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.api_client import fetch_team_rankings
from components.charts import ranking_bar_winpct

# ── Design tokens ─────────────────────────────────────────────────────────────
NAVY   = "#0B1F3A"
BLUE   = "#1A3A6B"
BLUE2  = "#2F5FA0"
RED    = "#C0392B"
TEAL   = "#0D7A6E"
GOLD   = "#B45309"
CARD   = "#FFFFFF"
BORDER = "#DDE6F0"
TEXT   = "#0A1628"
MUTED  = "#5A6E8A"
HINT   = "#8A9BB0"
BG     = "#F4F7FB"

IPL_LOGO_MAP = {
    "Chennai Super Kings":         "csk",
    "Delhi Capitals":              "dc",
    "Gujarat Titans":              "gt",
    "Kolkata Knight Riders":       "kkr",
    "Lucknow Super Giants":        "lsg",
    "Mumbai Indians":              "mi",
    "Punjab Kings":                "pk",
    "Rajasthan Royals":            "rr",
    "Royal Challengers Bengaluru": "rcb",
    "Royal Challengers Bangalore": "rcb",
    "Sunrisers Hyderabad":         "srh",
    "Rising Pune Supergiant":      "rps",
    "Gujarat Lions":               "gl",
    "Deccan Chargers":             "dc_old",
    "Kochi Tuskers Kerala":        "ktk",
    "Pune Warriors":               "pw",
}

T20I_LOGO_MAP = {
    "India":        "india",
    "England":      "england",
    "Australia":    "australia",
    "South Africa": "south_africa",
    "Pakistan":     "pakistan",
    "West Indies":  "west_indies",
    "New Zealand":  "new_zealand",
    "Afghanistan":  "afghanistan",
    "Sri Lanka":    "sri_lanka",
    "Bangladesh":   "bangladesh",
    "Zimbabwe":     "zimbabwe",
    "Ireland":      "ireland",
    "Netherlands":  "netherlands",
    "Scotland":     "scotland",
}


def _get_logo_src(team: str, format_filter: str) -> str:
    try:
        from assets.team_logos import get_logo
        logo_map = IPL_LOGO_MAP if format_filter == "IPL" else T20I_LOGO_MAP
        key = logo_map.get(team, "")
        return get_logo(key) if key else ""
    except Exception:
        return ""


def _section_heading(text: str):
    st.markdown(
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:13px;'
        'font-weight:800;color:' + BLUE + ';text-transform:uppercase;letter-spacing:2.5px;'
        'padding-bottom:8px;border-bottom:2px solid ' + BLUE + ';margin:28px 0 18px 0;">'
        + text + '</div>',
        unsafe_allow_html=True,
    )


def _ordinal(n: int) -> str:
    if n == 1: return "1st"
    if n == 2: return "2nd"
    if n == 3: return "3rd"
    return str(n) + "th"


def _win_pct_bar(win_pct: float, max_pct: float) -> str:
    pct   = (win_pct / max_pct) * 100 if max_pct > 0 else 0
    color = BLUE if pct > 82 else BLUE2 if pct > 65 else "#5A89C4"
    return (
        '<div style="display:flex;align-items:center;gap:12px;">'
        '<span style="font-family:\'Barlow Condensed\',sans-serif;font-size:20px;'
        'font-weight:800;color:' + BLUE + ';min-width:52px;line-height:1;">'
        + "{:.1f}%".format(win_pct) + '</span>'
        '<div style="flex:1;background:#E4ECF5;border-radius:2px;height:5px;">'
        '<div style="background:' + color + ';width:' + "{:.1f}".format(pct) + '%;'
        'height:5px;border-radius:2px;"></div>'
        '</div>'
        '</div>'
    )


def _build_table_html(filtered: pd.DataFrame, max_win_pct: float,
                      format_filter: str, table_id: str) -> str:
    rows = ""
    for idx, (_, row) in enumerate(filtered.iterrows()):
        rank     = int(row["rank"])
        bg       = CARD if idx % 2 == 0 else "#F8FAFB"
        team     = str(row["team"])
        win_pct  = float(row.get("win_pct", 0))
        wins     = int(row.get("wins", 0))
        losses   = int(row.get("losses", 0))
        matches  = int(row.get("matches", 0))
        ties     = int(row.get("ties", 0))
        ord_     = _ordinal(rank)

        # Rank pill
        if rank == 1:
            pill = ('<span style="background:' + BLUE + ';color:#FFF;'
                    'font-family:\'Barlow Condensed\',sans-serif;'
                    'font-size:13px;font-weight:800;padding:5px 11px;border-radius:4px;">'
                    '1st</span>')
        elif rank <= 4:
            pill = ('<span style="background:#E8EEF8;color:' + BLUE + ';'
                    'font-family:\'Barlow Condensed\',sans-serif;'
                    'font-size:13px;font-weight:800;padding:5px 11px;border-radius:4px;">'
                    + ord_ + '</span>')
        else:
            pill = ('<span style="background:#F3F5F8;color:' + HINT + ';'
                    'font-family:\'Barlow Condensed\',sans-serif;'
                    'font-size:12px;font-weight:700;padding:5px 9px;border-radius:4px;">'
                    + ord_ + '</span>')

        # Logo
        logo_src = _get_logo_src(team, format_filter)
        if logo_src:
            logo_cell = (
                '<img src="' + logo_src + '" '
                'style="width:36px;height:36px;object-fit:contain;'
                'display:block;margin:0 auto;" alt="' + team + '">'
            )
        else:
            initials = "".join(w[0] for w in team.split()[:2]).upper()
            logo_cell = (
                '<div style="width:36px;height:36px;background:' + BLUE + ';'
                'border-radius:50%;display:flex;align-items:center;'
                'justify-content:center;margin:0 auto;">'
                '<span style="color:#FFF;font-size:11px;font-weight:800;">'
                + initials + '</span></div>'
            )

        win_bar = _win_pct_bar(win_pct, max_win_pct)

        # W/L/T record
        record = (
            '<span style="color:' + TEAL + ';font-weight:700;">' + str(wins) + 'W</span>'
            '<span style="color:' + HINT + ';margin:0 4px;">/</span>'
            '<span style="color:' + RED + ';font-weight:700;">' + str(losses) + 'L</span>'
        )
        if ties > 0:
            record += (
                '<span style="color:' + HINT + ';margin:0 4px;">/</span>'
                '<span style="color:' + GOLD + ';font-weight:700;">' + str(ties) + 'T</span>'
            )

        rows += (
            '<tr style="background:' + bg + ';"'
            ' onmouseover="this.style.background=\'#EEF4FF\'"'
            ' onmouseout="this.style.background=\'' + bg + '\'">'
            '<td style="padding:12px 16px;width:72px;text-align:center;">' + pill + '</td>'
            '<td style="padding:12px 10px;width:52px;text-align:center;">' + logo_cell + '</td>'
            '<td style="padding:12px 16px;">'
            '<span style="font-weight:700;color:' + TEXT + ';font-size:15px;'
            'font-family:\'Barlow\',sans-serif;">' + team + '</span>'
            '</td>'
            '<td style="padding:12px 20px;min-width:200px;">' + win_bar + '</td>'
            '<td style="padding:12px 16px;font-size:13px;font-family:\'Barlow\',sans-serif;">'
            + record + '</td>'
            '<td style="padding:12px 16px;color:' + MUTED + ';font-size:14px;'
            'font-family:\'Barlow\',sans-serif;">' + str(matches) + '</td>'
            '</tr>'
        )

    cls = "rt_" + table_id
    return (
        '<style>'
        '.' + cls + '{width:100%;border-collapse:collapse;font-family:\'Barlow\',sans-serif;}'
        '.' + cls + ' thead tr{background:#EDF2FA;border-bottom:2px solid #CBD8EC;}'
        '.' + cls + ' th{color:' + MUTED + ';padding:10px 16px;font-size:10px;'
        'text-transform:uppercase;letter-spacing:1.6px;font-weight:700;text-align:left;}'
        '.' + cls + ' th:first-child{text-align:center;}'
        '.' + cls + ' th:nth-child(2){text-align:center;}'
        '.' + cls + ' tbody tr{border-bottom:1px solid #EEF2F8;cursor:default;}'
        '.' + cls + ' tbody tr:last-child{border-bottom:none;}'
        '</style>'
        '<div style="background:' + CARD + ';border:1px solid #CBD8EC;border-radius:6px;'
        'overflow:hidden;box-shadow:0 1px 4px rgba(10,22,40,0.06);">'
        '<table class="' + cls + '">'
        '<thead><tr>'
        '<th style="text-align:center;width:72px;">Rank</th>'
        '<th style="text-align:center;width:52px;"></th>'
        '<th>Team</th>'
        '<th>Win %</th>'
        '<th>Record</th>'
        '<th>Matches</th>'
        '</tr></thead>'
        '<tbody>' + rows + '</tbody>'
        '</table>'
        '</div>'
    )


def render_team_rankings(format_filter: str):
    st.markdown(
        '<p style="color:' + MUTED + ';font-size:14px;margin:0 0 20px 0;">'
        'Official ' + format_filter + ' team standings based on match results and win percentage.</p>',
        unsafe_allow_html=True,
    )

    with st.spinner("Loading " + format_filter + " rankings..."):
        rankings = fetch_team_rankings(format_filter)

    if not rankings:
        st.error("No rankings data available.")
        return

    df      = pd.DataFrame(rankings)
    leader  = df.nlargest(1, "win_pct").iloc[0]
    avg_pct = df["win_pct"].mean()

    # Add rank column
    df = df.sort_values("win_pct", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1

    max_win_pct = float(df["win_pct"].max())

    # ── Summary stat cards ─────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    cards = [
        (c1, BLUE,  "Top Ranked",
         str(leader["team"]),
         "Win rate: {:.1f}%".format(float(leader["win_pct"]))),
        (c2, BLUE,  "Average Win %",
         "{:.1f}%".format(avg_pct),
         "Across all teams"),
        (c3, RED,   "Total Teams",
         str(len(df)),
         format_filter + " entries"),
        (c4, TEAL,  "Win % Spread",
         "{:.1f}%".format(float(df["win_pct"].max()) - float(df["win_pct"].min())),
         "Top vs bottom"),
    ]
    for col, color, lbl, val, sub in cards:
        with col:
            st.markdown(
                '<div style="background:' + CARD + ';border:1px solid ' + BORDER + ';'
                'border-top:3px solid ' + color + ';border-radius:6px;'
                'padding:16px 18px;margin-bottom:16px;">'
                '<div style="color:' + HINT + ';font-size:10px;text-transform:uppercase;'
                'letter-spacing:1.2px;margin-bottom:6px;">' + lbl + '</div>'
                '<div style="color:' + TEXT + ';font-size:20px;font-weight:800;'
                'font-family:\'Barlow Condensed\',sans-serif;line-height:1.2;">' + val + '</div>'
                '<div style="color:' + HINT + ';font-size:11px;margin-top:5px;">' + sub + '</div>'
                '</div>',
                unsafe_allow_html=True,
            )

    # ── Filter & Sort ──────────────────────────────────────────────────────────
    _section_heading("Filter and Sort")
    fc1, fc2, fc3 = st.columns([2, 2, 3])
    with fc1:
        sort_by  = st.selectbox("Sort by", ["Win %", "Wins", "Matches", "Team"], index=0)
    with fc2:
        sort_dir = st.selectbox("Order", ["Descending", "Ascending"], index=0)
    with fc3:
        min_matches = st.slider(
            "Minimum Matches Played",
            int(df["matches"].min()),
            int(df["matches"].max()),
            int(df["matches"].min()),
            step=1,
        )

    sort_col_map = {"Win %": "win_pct", "Wins": "wins", "Matches": "matches", "Team": "team"}
    sort_col  = sort_col_map.get(sort_by, "win_pct")
    ascending = sort_dir == "Ascending"

    filtered = df[df["matches"] >= min_matches].copy()
    filtered = filtered.sort_values(sort_col, ascending=ascending).reset_index(drop=True)
    filtered["rank"] = filtered.index + 1

    st.markdown(
        '<div style="color:' + HINT + ';font-size:12px;margin:8px 0 14px 0;">'
        'Showing ' + str(len(filtered)) + ' of ' + str(len(df)) + ' teams</div>',
        unsafe_allow_html=True,
    )

    _section_heading("Rankings")
    tab1, tab2 = st.tabs(["Rankings Table", "Win % Chart"])
    fmt_slug = format_filter.lower().replace(" ", "_")

    with tab1:
        html = _build_table_html(filtered, max_win_pct, format_filter, fmt_slug)
        st.markdown(html, unsafe_allow_html=True)

    with tab2:
        from components.charts import ranking_bar_winpct
        st.plotly_chart(
            ranking_bar_winpct(filtered.to_dict("records")),
            use_container_width=True,
        )
