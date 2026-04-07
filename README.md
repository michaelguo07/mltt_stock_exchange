# MLTT Stock Exchange

A fantasy stock trading game built around **Major League Table Tennis (MLTT)**. Users sign up, receive $1,000 in virtual cash, and buy/sell shares of MLTT players whose stock prices fluctuate based on match results.

## Features

- **Player Market** — Browse all 80 drafted players, sorted by stock price, team, or draft rank
- **Player Profiles** — View stock history charts (Chart.js), match results, and trade shares
- **Portfolio** — Track holdings, average cost basis, P/L, and transaction history
- **Leaderboard** — Compete with other users by net worth
- **Auth** — Simple signup/login (localStorage-based)

## Tech Stack

- Vanilla HTML / CSS / JavaScript (no framework)
- [Chart.js](https://www.chartjs.org/) for stock price graphs
- All user data stored in `localStorage`
- Player/team data served from static JSON in `data/`

## Project Structure

```
mltt/
├── index.html              # Player market (main page)
├── player.html             # Individual player profile + trading
├── portfolio.html          # User portfolio view
├── leaderboard.html        # Net worth leaderboard
├── login.html              # Login page
├── signup.html             # Signup page
│
├── css/
│   └── styles.css          # Global stylesheet
│
├── js/
│   ├── main.js             # Player market logic (search, sort, render)
│   ├── player.js           # Player profile + buy/sell logic
│   ├── portfolio.js        # Portfolio rendering
│   ├── login.js            # Login handler
│   ├── signup.js           # Signup handler
│   └── leaderboard.js      # Leaderboard logic
│
├── data/
│   ├── players.json        # All player data (name, team, IPO price, images)
│   ├── teams.json          # Team metadata (colors, logos)
│   └── match_ids.json      # Match ID index
│
├── players/                # Player headshot images (.png)
├── teams/                  # Team logo images (.png)
├── history/                # Per-player stock history JSON files
│
├── scripts/
│   └── build_match_index.js  # Fetches match data from MLTT API
│
├── csv_data/               # Raw data & data-fetching tools
│   ├── fetch_mltt_data.py  # Python script to pull all MLTT API data
│   ├── create_excel.py     # Generates Excel workbook from CSV data
│   ├── mltt_draft.csv      # Draft picks (round, pick, player, team, price)
│   ├── mltt_matches.csv    # All match results
│   ├── mltt_match_results_detailed.csv  # Round-by-round match details
│   ├── mltt_teams.csv      # Team info
│   ├── mltt_seasons.csv    # Season info
│   ├── mltt_standings.csv  # Current standings
│   └── MLTT_Match_Results.xlsx  # Excel workbook
│
├── assets/
│   └── screenshots/        # Development reference screenshots
│
└── users/                  # Placeholder user/portfolio JSON files
```

## Running Locally

```bash
npm install
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000) in your browser.

## Data Pipeline

The `csv_data/fetch_mltt_data.py` script pulls live data from the [MLTT API](https://web.mltt.com/api/swagger) and writes CSV files. The `scripts/build_match_index.js` script builds a match index JSON from the API for the frontend.
