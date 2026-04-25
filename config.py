"""
Configuration for Cricket Analytics Dashboard.
Modify these settings to point to your Docker backend.
"""

# ── Backend API ───────────────────────────────────────────────────────────────
USE_MOCK_DATA  = False
API_BASE_URL   = "http://localhost:8000"
API_TIMEOUT    = 10

ENDPOINTS = {
    "player_stats":    "/api/player-stats",
    "compare_players": "/api/compare-players",
    "team_rankings":   "/api/team-rankings",
    "player_list":     "/api/players",
    "match_history":   "/api/match-history",
    "win_prediction":  "/api/win-prediction",
}

# ── App ───────────────────────────────────────────────────────────────────────
APP_TITLE    = "CricAnalytics"
APP_SUBTITLE = "Big Data Cricket Intelligence Platform"
APP_ICON     = "🏏"
FORMATS      = ["T20I", "IPL"]
SEASON_RANGE = list(range(2008, 2025))
CACHE_TTL    = 300   # seconds

# ── IPL Teams & Venues (for Match Prediction page) ────────────────────────────
IPL_TEAMS = [
    "Chennai Super Kings",
    "Delhi Capitals",
    "Gujarat Titans",
    "Kolkata Knight Riders",
    "Lucknow Super Giants",
    "Mumbai Indians",
    "Punjab Kings",
    "Rajasthan Royals",
    "Royal Challengers Bangalore",
    "Sunrisers Hyderabad",
]

IPL_VENUES = [
    "Wankhede Stadium, Mumbai",
    "M. A. Chidambaram Stadium, Chennai",
    "Eden Gardens, Kolkata",
    "Narendra Modi Stadium, Ahmedabad",
    "Arun Jaitley Stadium, Delhi",
    "M. Chinnaswamy Stadium, Bangalore",
    "Rajiv Gandhi International Stadium, Hyderabad",
    "Sawai Mansingh Stadium, Jaipur",
    "PCA Stadium, Chandigarh",
    "Ekana Cricket Stadium, Lucknow",
    "Brabourne Stadium, Mumbai",
    "DY Patil Stadium, Mumbai",
]
