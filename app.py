"""
CricAnalytics — ICC-style light theme v6.
Fixes:
- Raw </div> in top banner (was caused by unclosed f-string with extra_tag="")
- Brand logo in sidebar + watermark in banner
- 3 navigation pages
"""

import streamlit as st

st.set_page_config(
    page_title="CricAnalytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

from config import USE_MOCK_DATA, FORMATS
from components.player_comparison import render_player_comparison
from components.team_rankings import render_team_rankings
from components.match_prediction import render_match_prediction

try:
    from assets.brand_logo import BRAND_LOGO
except Exception:
    BRAND_LOGO = ""


def inject_global_css():
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Barlow:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=Barlow+Condensed:wght@500;600;700;800&display=swap" rel="stylesheet">
    <style>
        html, body,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        section.main > div {
            background: #EFF1F6 !important;
            color: #0A1628 !important;
            font-family: 'Barlow', sans-serif !important;
        }
        [data-testid="stHeader"] { background: transparent !important; }
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
            border: none !important; box-shadow: none !important; background: transparent !important;
        }
        [data-testid="stSidebar"] { background: #07111F !important; border-right: 1px solid #111E30 !important; }
        [data-testid="stSidebar"] * { color: #8BAAC4 !important; }
        [data-testid="stSidebar"] hr { border-color: #162032 !important; }

        .stButton > button {
            background: #1A3A6B !important; color: #FFFFFF !important;
            border: none !important; font-family: 'Barlow', sans-serif !important;
            font-weight: 600 !important; font-size: 14px !important;
            border-radius: 5px !important; padding: 10px 22px !important;
            letter-spacing: 0.4px !important; transition: background 0.15s ease !important;
        }
        .stButton > button:hover { background: #0D2550 !important; }

        .stMultiSelect [data-baseweb="tag"] {
            background: #E4EBF5 !important; border: 1px solid #A4B8D4 !important;
            color: #1A3A6B !important; border-radius: 4px !important;
        }
        .stMultiSelect [data-baseweb="tag"] span,
        .stMultiSelect [data-baseweb="tag"] div { color: #1A3A6B !important; }
        .stMultiSelect [data-baseweb="tag"] [role="button"] { color: #5A6E8A !important; }
        .stMultiSelect [data-baseweb="select"] > div {
            background: #FFFFFF !important; border-color: #C0CDD9 !important; border-radius: 5px !important;
        }
        .stMultiSelect input { color: #0A1628 !important; }
        [data-baseweb="menu"] li { color: #0A1628 !important; background: #FFFFFF !important; }
        [data-baseweb="menu"] li:hover { background: #EBF0F8 !important; color: #1A3A6B !important; }

        .stSelectbox [data-baseweb="select"] > div {
            background: #FFFFFF !important; border-color: #C0CDD9 !important;
            color: #0A1628 !important; border-radius: 5px !important;
        }
        .stSelectbox [data-baseweb="select"] span { color: #0A1628 !important; }
        .stSelectbox label { color: #3A4E6A !important; font-size: 13px !important; font-weight: 600 !important; }

        [data-testid="stMain"] .stRadio label,
        [data-testid="stMain"] .stRadio > div > label { color: #2E4060 !important; font-weight: 500 !important; }
        [data-testid="stMain"] .stRadio input:checked + div { background: #1A3A6B !important; border-color: #1A3A6B !important; }
        [data-testid="stMain"] .stRadio input + div { border-color: #9BAAB8 !important; }

        [data-testid="stMain"] .stSlider label { color: #2E4060 !important; font-weight: 600 !important; font-size: 13px !important; }
        [data-testid="stMain"] .stSlider [data-baseweb="slider"] div[role="slider"] { background: #1A3A6B !important; }

        .stTabs [data-baseweb="tab-list"] {
            background: #FFFFFF; border-bottom: 2px solid #D8E2EE; padding: 0; gap: 0; border-radius: 0;
        }
        .stTabs [data-baseweb="tab"] {
            background: transparent; color: #6A7E96; border-radius: 0;
            font-family: 'Barlow', sans-serif; font-size: 12px; font-weight: 700;
            text-transform: uppercase; letter-spacing: 1.1px;
            padding: 11px 22px; border-bottom: 3px solid transparent;
        }
        .stTabs [aria-selected="true"] {
            background: transparent !important; color: #1A3A6B !important;
            border-bottom: 3px solid #C0392B !important;
        }
        .stTabs [data-baseweb="tab"]:hover { color: #1A3A6B !important; }
        .stTabs [data-baseweb="tab-panel"] { padding-top: 20px; background: transparent; }

        hr { border-color: #D8E2EE; margin: 18px 0; }
        .stAlert { background: #FFFFFF !important; border-radius: 5px; border: 1px solid #D8E2EE; }
        .stSpinner > div { border-color: #1A3A6B !important; }
        .stCaption, [data-testid="stCaptionContainer"] { color: #7A8FA6 !important; font-size: 12px !important; }
        .js-plotly-plot, .plotly { border-radius: 6px; }
        ::-webkit-scrollbar { width: 5px; height: 5px; }
        ::-webkit-scrollbar-track { background: #EFF1F6; }
        ::-webkit-scrollbar-thumb { background: #BDC8D8; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #9BAAB8; }
    </style>
    """, unsafe_allow_html=True)


PAGE_TITLES = {
    "Player Comparison": "PLAYER COMPARISON",
    "Team Rankings":     "TEAM RANKINGS",
    "Match Prediction":  "MATCH PREDICTION",
}
PAGE_SUBS = {
    "Player Comparison": lambda fmt: f"Compare player statistics across {fmt} matches",
    "Team Rankings":     lambda fmt: f"Official {fmt} team standings and ratings",
    "Match Prediction":  lambda fmt: "AI win probability powered by PySpark + historical IPL data",
}


def render_sidebar():
    with st.sidebar:
        # Logo in sidebar
        logo_html = ""
        if BRAND_LOGO:
            logo_html = (
                f'<img src="{BRAND_LOGO}" alt="CricAnalytics" '
                f'style="width:110px;height:auto;display:block;margin-bottom:10px;">'
            )
        st.markdown(f"""
        <div style="padding:18px 0 20px;">
            {logo_html}
            <div style="font-family:'Barlow Condensed',sans-serif;font-size:20px;
                        font-weight:800;color:#FFFFFF;letter-spacing:1.2px;line-height:1;">
                CRIC ANALYTICS
            </div>
            <div style="color:#2E4A65;font-size:10px;text-transform:uppercase;
                        letter-spacing:2.5px;margin-top:4px;">Big Data Platform</div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown("<div style='color:#2E4A65;font-size:10px;text-transform:uppercase;"
                    "letter-spacing:2px;margin-bottom:10px;'>Navigation</div>",
                    unsafe_allow_html=True)
        page = st.radio("nav",
                        ["Player Comparison", "Team Rankings", "Match Prediction"],
                        label_visibility="collapsed")

        st.divider()
        st.markdown("<div style='color:#2E4A65;font-size:10px;text-transform:uppercase;"
                    "letter-spacing:2px;margin-bottom:10px;'>Format</div>",
                    unsafe_allow_html=True)
        format_filter = st.radio("fmt", FORMATS, horizontal=True,
                                 label_visibility="collapsed")
        st.divider()

        dot  = "#F59E0B" if USE_MOCK_DATA else "#34D399"
        txt  = "Demo Mode"   if USE_MOCK_DATA else "Live Backend"
        note = "Set USE_MOCK_DATA=False in config.py" if USE_MOCK_DATA else "Docker: Connected"
        st.markdown(f"""
        <div style="background:#0C1A2B;border:1px solid #162032;border-radius:5px;padding:13px;">
            <div style="font-size:9px;color:#2E4A65;text-transform:uppercase;
                        letter-spacing:1.5px;margin-bottom:6px;">Data Source</div>
            <div style="color:{dot};font-size:13px;font-weight:600;">{txt}</div>
            <div style="color:#2E4A65;font-size:11px;margin-top:5px;line-height:1.5;">{note}</div>
        </div>
        <div style="color:#1C3050;font-size:10px;text-align:center;margin-top:26px;line-height:1.9;">
            Apache Spark + HDFS<br>4GB dataset — IPL &amp; T20I subset
        </div>
        """, unsafe_allow_html=True)

    return page, format_filter


def render_top_banner(page: str, format_filter: str):
    title = PAGE_TITLES.get(page, "ANALYTICS")
    sub   = PAGE_SUBS.get(page, lambda f: "")(format_filter)

    # Watermark logo — only show if we have the brand image
    watermark = ""
    if BRAND_LOGO:
        watermark = (
            f'<img src="{BRAND_LOGO}" alt="" '
            f'style="position:absolute;right:-30px;top:-20px;'
            f'width:260px;height:auto;opacity:0.07;pointer-events:none;'
            f'transform:rotate(-8deg);">'
        )

    # Extra badge for match prediction
    prediction_badge = ""
    if page == "Match Prediction":
        prediction_badge = (
            '<span style="background:rgba(250,204,21,0.18);'
            'border:1px solid rgba(250,204,21,0.5);color:#FDE68A;'
            'font-size:11px;padding:3px 12px;border-radius:3px;'
            'text-transform:uppercase;letter-spacing:0.8px;">'
            'IPL 2024 Season Data'
            '</span>'
        )

    # Build the full banner as one clean string — no f-string interpolation issues
    banner = (
        '<div style="background:linear-gradient(108deg,#081320 0%,#1A3A6B 100%);'
        'border-radius:6px;padding:28px 36px;margin-bottom:22px;'
        'box-shadow:0 2px 8px rgba(10,22,40,0.18);position:relative;overflow:hidden;">'
        + watermark +
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:11px;color:#5A8BB0;'
        'text-transform:uppercase;letter-spacing:3px;margin-bottom:5px;">'
        'Big Data Cricket Analytics'
        '</div>'
        '<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:36px;'
        'font-weight:800;color:#FFFFFF;letter-spacing:1px;line-height:1.1;">'
        + title +
        '</div>'
        '<div style="color:#6A9EC6;font-size:14px;margin-top:7px;">'
        + sub +
        '</div>'
        '<div style="margin-top:16px;display:flex;gap:8px;flex-wrap:wrap;">'
        '<span style="background:rgba(255,255,255,0.07);border:1px solid rgba(255,255,255,0.11);'
        'color:#9AB5CB;font-size:11px;padding:3px 12px;border-radius:3px;'
        'text-transform:uppercase;letter-spacing:0.8px;">PySpark</span>'
        '<span style="background:rgba(255,255,255,0.07);border:1px solid rgba(255,255,255,0.11);'
        'color:#9AB5CB;font-size:11px;padding:3px 12px;border-radius:3px;'
        'text-transform:uppercase;letter-spacing:0.8px;">HDFS</span>'
        '<span style="background:rgba(192,57,43,0.22);border:1px solid rgba(192,57,43,0.45);'
        'color:#F0A098;font-size:11px;padding:3px 12px;border-radius:3px;'
        'text-transform:uppercase;letter-spacing:0.8px;">'
        '4GB Dataset &#8212; IPL &amp; T20I Subset Active'
        '</span>'
        + prediction_badge +
        '</div>'
        '</div>'
    )
    st.markdown(banner, unsafe_allow_html=True)


def main():
    inject_global_css()
    page, format_filter = render_sidebar()
    render_top_banner(page, format_filter)

    if page == "Player Comparison":
        render_player_comparison(format_filter)
    elif page == "Team Rankings":
        render_team_rankings(format_filter)
    elif page == "Match Prediction":
        render_match_prediction()


if __name__ == "__main__":
    main()
