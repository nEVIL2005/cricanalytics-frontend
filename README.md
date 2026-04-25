# 🏏 CricAnalytics — Big Data Cricket Intelligence Platform

A professional Streamlit-based cricket analytics dashboard designed to integrate with your **HDFS + PySpark (Docker)** backend.

---

## 🗂️ Project Structure

```
cricket-dashboard/
├── app.py                        # Main Streamlit entry point
├── config.py                     # 🔧 Configuration (API URL, mock toggle, etc.)
├── requirements.txt
│
├── components/
│   ├── player_comparison.py      # 🆚 Player comparison page
│   ├── team_rankings.py          # 🏆 Team rankings page
│   └── charts.py                 # 📊 All Plotly chart builders
│
├── utils/
│   └── api_client.py             # 🔌 Docker API client (with mock fallback)
│
└── mock_data/
    └── mock_responses.py         # 🎭 Mock data for development
```

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
cd cricket-dashboard
pip install -r requirements.txt
```

### 2. Run the app (Mock Data Mode)

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** using mock data by default.

---

## 🐳 Connecting to Docker Backend

### Step 1 — Expose your backend API from Docker

In your `docker-compose.yml`, make sure the backend service exposes a port:

```yaml
services:
  cricket-api:
    build: ./backend
    ports:
      - "8000:8000"   # Maps Docker port 8000 → localhost:8000
    networks:
      - cricket-net

  hdfs:
    image: bde2020/hadoop-namenode
    # ... your HDFS config
    networks:
      - cricket-net

networks:
  cricket-net:
```

### Step 2 — Update `config.py`

```python
USE_MOCK_DATA = False          # ← Switch to live backend
API_BASE_URL = "http://localhost:8000"   # ← Your Docker port
```

### Step 3 — Restart Streamlit

```bash
streamlit run app.py
```

---

## 🔌 Expected API Contract

Your PySpark backend should expose these REST endpoints:

| Method | Endpoint | Params | Response |
|--------|----------|--------|----------|
| GET | `/api/players` | — | `{"players": ["Virat Kohli", ...]}` |
| GET | `/api/player-stats` | `player_name`, `format` | Player stats object |
| POST | `/api/compare-players` | `{"players": [...], "format": "T20I"}` | List of stats |
| GET | `/api/team-rankings` | `format` | `{"rankings": [...]}` |

### Player Stats Response Schema

```json
{
  "name": "Virat Kohli",
  "country": "India",
  "format": "T20I",
  "role": "Batsman",
  "matches": 117,
  "innings": 111,
  "runs": 4188,
  "average": 52.73,
  "strike_rate": 137.96,
  "highest_score": 122,
  "fours": 367,
  "sixes": 143,
  "fifties": 38,
  "hundreds": 1,
  "not_outs": 32,
  "balls_faced": 3034,
  "wickets": 0,
  "economy": null,
  "bowling_average": null,
  "overs_bowled": 0,
  "ipl_team": "Royal Challengers Bangalore",
  "season_runs": {
    "2016": 973,
    "2017": 299
  }
}
```

### Team Rankings Response Schema

```json
{
  "rankings": [
    {
      "rank": 1,
      "team": "India",
      "rating": 271,
      "points": 6504,
      "matches": 24,
      "flag": "🇮🇳"
    }
  ]
}
```

---

## ✨ Features

### 🆚 Player Comparison
- Compare **2–4 players** simultaneously
- **Bar charts** for 6+ batting/bowling metrics
- **Radar (Spider) chart** — normalized performance scores
- **Season trend** — year-by-year performance line chart
- **Boundary donut** — run distribution (4s / 6s / other)
- **Head-to-Head table** with best performer highlighted

### 🏆 Team Rankings
- ICC-style ranking table with medal badges (🥇🥈🥉)
- Live rating progress bars (color-coded by tier)
- Sort by Rank / Rating / Points / Team
- Filter by minimum rating
- Visual bar chart tab

---

## 🔧 Configuration Reference (`config.py`)

| Setting | Default | Description |
|---------|---------|-------------|
| `USE_MOCK_DATA` | `True` | Use mock data instead of Docker backend |
| `API_BASE_URL` | `http://localhost:8000` | Docker backend URL |
| `API_TIMEOUT` | `10` | Request timeout in seconds |
| `FORMATS` | `["T20I", "IPL"]` | Available cricket formats |
| `CACHE_TTL` | `300` | API response cache duration (seconds) |

---

## 🛠️ Extending the Dashboard

### Add a new page

1. Create `components/your_page.py` with a `render_your_page(format)` function
2. Add the page to the `st.radio()` in `app.py`'s `render_sidebar()`
3. Add routing in `main()`

### Add a new chart

Add a function to `components/charts.py` following the existing pattern (returns a `go.Figure`).

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit |
| **Charts** | Plotly |
| **Data Processing** | Apache PySpark (Docker) |
| **Storage** | HDFS (Docker) |
| **API Communication** | `requests` + `st.cache_data` |
| **Dataset** | ~4GB ball-by-ball cricket data (Parquet) |
