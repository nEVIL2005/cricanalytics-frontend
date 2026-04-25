"""
API Client — handles communication with Docker backend services.
Falls back to mock data when USE_MOCK_DATA = True or backend is unavailable.
Includes win-prediction endpoint for the new Match Prediction page.
"""

import requests
import streamlit as st
from typing import Optional, List, Dict, Any

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import API_BASE_URL, ENDPOINTS, API_TIMEOUT, USE_MOCK_DATA
from mock_data.mock_responses import (
    MOCK_PLAYERS, MOCK_TEAM_RANKINGS, MOCK_IPL_RANKINGS,
    get_player_stats
)


class APIError(Exception):
    pass


def _get(endpoint: str, params: Dict = None) -> Any:
    url = f"{API_BASE_URL}{endpoint}"
    try:
        resp = requests.get(url, params=params, timeout=API_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise APIError(f"Cannot connect to backend at {API_BASE_URL}. Is Docker running?")
    except requests.exceptions.Timeout:
        raise APIError("Backend request timed out.")
    except requests.exceptions.HTTPError as e:
        raise APIError(f"Backend returned error: {e}")


def _post(endpoint: str, payload: Dict) -> Any:
    url = f"{API_BASE_URL}{endpoint}"
    try:
        resp = requests.post(url, json=payload, timeout=API_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise APIError(f"Cannot connect to backend at {API_BASE_URL}. Is Docker running?")
    except requests.exceptions.Timeout:
        raise APIError("Backend request timed out.")
    except requests.exceptions.HTTPError as e:
        raise APIError(f"Backend returned error: {e}")


# ─── Public API functions ──────────────────────────────────────────────────────

@st.cache_data(ttl=300, show_spinner=False)
def fetch_player_list() -> List[str]:
    if USE_MOCK_DATA:
        return sorted(MOCK_PLAYERS)
    try:
        data = _get(ENDPOINTS["player_list"])
        return sorted(data.get("players", []))
    except APIError:
        return sorted(MOCK_PLAYERS)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_player_stats(player_name: str, format: str = "T20I") -> Optional[Dict]:
    if USE_MOCK_DATA:
        return get_player_stats(player_name)
    try:
        data = _get(ENDPOINTS["player_stats"],
                    params={"player_name": player_name, "format": format})
        return data
    except APIError as e:
        st.warning(f"Using mock data — {e}")
        return get_player_stats(player_name)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_team_rankings(format: str = "T20I") -> List[Dict]:
    if USE_MOCK_DATA:
        return MOCK_TEAM_RANKINGS if format == "T20I" else MOCK_IPL_RANKINGS
    try:
        data = _get(ENDPOINTS["team_rankings"], params={"format": format})
        return data.get("rankings", [])
    except APIError as e:
        st.warning(f"Using mock data — {e}")
        return MOCK_TEAM_RANKINGS if format == "T20I" else MOCK_IPL_RANKINGS


def fetch_compare_players(player_names: List[str], format: str = "T20I") -> List[Dict]:
    results = []
    for name in player_names:
        stats = fetch_player_stats(name, format)
        if stats:
            results.append(stats)
    return results


def fetch_win_prediction(team_a: str, team_b: str, venue: str = "",
                          toss_winner: str = "", toss_decision: str = "",
                          format: str = "IPL", season: int = 2026) -> dict:
    """
    Fetch ML win prediction from backend.
    Supports both pre-toss (no toss_winner) and post-toss modes.
    """
    if USE_MOCK_DATA:
        return {
            "team_a": team_a,
            "team_b": team_b,
            "team_a_win_prob": 0.55,
            "team_b_win_prob": 0.45,
            "mode": "pre_toss" if not toss_winner else "post_toss",
            "model": "Mock (statistical)",
            "factors": {
                "head_to_head":  {"team_a": 50.0, "team_b": 50.0},
                "overall_form":  {"team_a": 55.0, "team_b": 45.0},
                "venue_record":  {"team_a": 52.0, "team_b": 48.0},
                "recent_form":   {"team_a": 60.0, "team_b": 40.0},
            },
            "features": {
                "h2h_win_pct":        0.5,
                "team_a_overall_pct": 0.55,
                "team_b_overall_pct": 0.45,
                "venue_win_pct_a":    0.52,
                "recent_win_pct_a":   0.6,
                "recent_win_pct_b":   0.4,
                "toss_advantage":     0.5,
            }
        }
    try:
        payload = {
            "team_a":        team_a,
            "team_b":        team_b,
            "venue":         venue,
            "toss_winner":   toss_winner,
            "toss_decision": toss_decision,
            "format":        format,
            "season":        season,
        }
        response = requests.post(
            f"{API_BASE_URL}/api/win-prediction",
            json=payload,
            timeout=30,
        )
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Prediction API error: {response.status_code}")
            return {}
    except Exception as e:
        print(f"fetch_win_prediction error: {e}")
        return {}


def fetch_player_h2h(player_a: str, player_b: str, format: str = "IPL"):
    """
    Fetch head-to-head stats for two players
    in matches where both appeared.
    """
    try:
        params = {
            "player_a": player_a,
            "player_b": player_b,
            "format":   format,
        }
        response = requests.get(
            f"{API_BASE_URL}/api/player-head-to-head",
            params=params,
            timeout=30
        )
        if response.status_code == 200:
            data = response.json()

            if data.get("common_matches", 0) == 0:
                return None

            # Format response to match what _build_h2h_table expects
            # It expects a list of player dicts with stats
            stats_a = data.get("player_a_stats", {})
            stats_b = data.get("player_b_stats", {})

            return [
                {
                    "name":           player_a,
                    "matches":        data.get("common_matches", 0),
                    "innings":        stats_a.get("innings", 0),
                    "runs":           stats_a.get("runs", 0),
                    "highest_score":  stats_a.get("highest_score", 0),
                    "average":        stats_a.get("average", 0),
                    "strike_rate":    stats_a.get("strike_rate", 0),
                    "fours":          stats_a.get("fours", 0),
                    "sixes":          stats_a.get("sixes", 0),
                    "fifties":        stats_a.get("fifties", 0),
                    "hundreds":       stats_a.get("hundreds", 0),
                    "wickets":        stats_a.get("wickets", 0),
                    "economy":        stats_a.get("economy", 0),
                    "bowling_average": stats_a.get("bowling_average", 0),
                },
                {
                    "name":           player_b,
                    "matches":        data.get("common_matches", 0),
                    "innings":        stats_b.get("innings", 0),
                    "runs":           stats_b.get("runs", 0),
                    "highest_score":  stats_b.get("highest_score", 0),
                    "average":        stats_b.get("average", 0),
                    "strike_rate":    stats_b.get("strike_rate", 0),
                    "fours":          stats_b.get("fours", 0),
                    "sixes":          stats_b.get("sixes", 0),
                    "fifties":        stats_b.get("fifties", 0),
                    "hundreds":       stats_b.get("hundreds", 0),
                    "wickets":        stats_b.get("wickets", 0),
                    "economy":        stats_b.get("economy", 0),
                    "bowling_average": stats_b.get("bowling_average", 0),
                },
            ]
    except Exception as e:
        print(f"H2H fetch error: {e}")
        return None
    
def fetch_player_season_trend(players: list, format: str = "IPL") -> list:
    """Fetch per-season stats for a list of players."""
    if USE_MOCK_DATA:
        # Return mock season data
        mock = []
        for name in players:
            mock.append({
                "name": name,
                "season_runs": {
                    "2018": 400, "2019": 450, "2020": 380,
                    "2021": 420, "2022": 500, "2023": 620,
                    "2024": 741, "2025": 600,
                },
                "season_wickets": {},
                "season_details": {},
            })
        return mock

    try:
        params = {
            "players": ",".join(players),
            "format":  format,
        }
        response = requests.get(
            f"{API_BASE_URL}/api/player-season-trend",
            params=params,
            timeout=30,
        )
        if response.status_code == 200:
            return response.json().get("players", [])
    except Exception as e:
        print(f"fetch_player_season_trend error: {e}")
    return []