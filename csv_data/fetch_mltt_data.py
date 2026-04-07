"""
MLTT Data Fetcher
Fetches all match data from the Major League Table Tennis API and saves to CSV.
"""

import urllib.request
import json
import csv
import time
import os

BASE_URL = "https://web.mltt.com/api"

def fetch_json(url):
    """Fetch JSON from a URL with retry logic."""
    for attempt in range(3):
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'Mozilla/5.0')
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as e:
            print(f"  Attempt {attempt+1} failed for {url}: {e}")
            if attempt < 2:
                time.sleep(2)
    return None

def main():
    output_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Fetch seasons
    print("Fetching seasons...")
    seasons = fetch_json(f"{BASE_URL}/seasons")
    print(f"  Found {len(seasons)} seasons")
    for s in seasons:
        print(f"    - {s['seasonName']} ({s['startDate']} to {s['endDate']})")
    
    # 2. Fetch teams
    print("\nFetching teams...")
    teams = fetch_json(f"{BASE_URL}/teams")
    team_map = {t['id']: t for t in teams}
    print(f"  Found {len(teams)} teams")
    for t in teams:
        if t['name'] != 'Free Agent':
            print(f"    - {t['name']} (Region: {t.get('region', 'N/A')}, Seasons: {', '.join(t.get('seasons', []))})")
    
    # 3. Fetch all schedules (to map scheduleId -> season)
    print("\nFetching schedules...")
    schedules_resp = fetch_json(f"{BASE_URL}/schedules?limit=100")
    schedules = schedules_resp['data']
    schedule_season_map = {}
    for sched in schedules:
        # A schedule can belong to multiple seasons, but typically just one
        season_names = sched.get('seasons', [])
        schedule_season_map[sched['id']] = season_names[0] if season_names else 'Unknown'
    print(f"  Found {len(schedules)} schedules")
    
    # 4. Fetch all matches (paginated)
    print("\nFetching all matches...")
    all_matches = []
    page = 1
    while True:
        url = f"{BASE_URL}/matches?page={page}&limit=100"
        print(f"  Fetching page {page}...")
        resp = fetch_json(url)
        if not resp or 'data' not in resp:
            break
        matches = resp['data']
        all_matches.extend(matches)
        pagination = resp['pagination']
        print(f"    Got {len(matches)} matches (total: {pagination['total']})")
        if not pagination.get('hasNextPage', False):
            break
        page += 1
        time.sleep(0.5)
    
    print(f"\n  Total matches fetched: {len(all_matches)}")
    
    # 5. Separate completed matches (those with points) from upcoming
    completed_matches = [m for m in all_matches 
                         if m.get('team1', {}).get('points') is not None 
                         and m.get('team2', {}).get('points') is not None]
    upcoming_matches = [m for m in all_matches 
                        if m.get('team1', {}).get('points') is None 
                        or m.get('team2', {}).get('points') is None]
    
    print(f"  Completed matches: {len(completed_matches)}")
    print(f"  Upcoming/unscored matches: {len(upcoming_matches)}")
    
    # 6. Fetch detailed results for completed matches
    print("\nFetching detailed results for completed matches...")
    detailed_results = []
    for i, match in enumerate(completed_matches):
        match_id = match['id']
        team1_id = match['team1Id']
        team2_id = match['team2Id']
        
        url = f"{BASE_URL}/results?matchId={match_id}&team1Id={team1_id}&team2Id={team2_id}"
        print(f"  [{i+1}/{len(completed_matches)}] {match.get('team1', {}).get('name', 'Unknown')} vs {match.get('team2', {}).get('name', 'Unknown')} ({match['date']})")
        
        result = fetch_json(url)
        if result:
            detailed_results.append({
                'match': match,
                'result': result
            })
        time.sleep(0.3)  # Be polite to the API
    
    print(f"\n  Detailed results fetched: {len(detailed_results)}")
    
    # 7. Write matches overview CSV
    matches_csv_path = os.path.join(output_dir, "mltt_matches.csv")
    print(f"\nWriting matches overview to {matches_csv_path}...")
    
    with open(matches_csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Season', 'Match ID', 'Match Number', 'Date', 'Time', 'Start DateTime (UTC)',
            'Venue', 'City', 'State',
            'Team 1', 'Team 1 Points', 'Team 2', 'Team 2 Points',
            'Winner', 'Point Differential',
            'Schedule ID', 'Match UUID'
        ])
        
        for match in all_matches:
            season = schedule_season_map.get(match.get('scheduleId', ''), 'Unknown')
            team1 = match.get('team1', {})
            team2 = match.get('team2', {})
            t1_pts = team1.get('points')
            t2_pts = team2.get('points')
            
            if t1_pts is not None and t2_pts is not None:
                if t1_pts > t2_pts:
                    winner = team1.get('name', '')
                elif t2_pts > t1_pts:
                    winner = team2.get('name', '')
                else:
                    winner = 'Tie'
                diff = abs(t1_pts - t2_pts)
            else:
                winner = ''
                diff = ''
            
            writer.writerow([
                season,
                match.get('matchId', ''),
                match.get('matchId', ''),
                match.get('date', ''),
                match.get('time', ''),
                match.get('startDateTime', ''),
                match.get('venue', ''),
                match.get('city', ''),
                match.get('state', ''),
                team1.get('name', ''),
                t1_pts if t1_pts is not None else '',
                team2.get('name', ''),
                t2_pts if t2_pts is not None else '',
                winner,
                diff,
                match.get('scheduleId', ''),
                match.get('id', '')
            ])
    
    print(f"  Written {len(all_matches)} rows")
    
    # 8. Write detailed match results CSV
    results_csv_path = os.path.join(output_dir, "mltt_match_results_detailed.csv")
    print(f"\nWriting detailed match results to {results_csv_path}...")
    
    with open(results_csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Season', 'Date', 'Venue', 'City', 'State',
            'Team A', 'Team A Score',
            'Team B', 'Team B Score',
            'Winner',
            # Singles 1
            'S1 Team A Player', 'S1 Team A Score', 'S1 Team A Gm1', 'S1 Team A Gm2', 'S1 Team A Gm3',
            'S1 Team B Player', 'S1 Team B Score', 'S1 Team B Gm1', 'S1 Team B Gm2', 'S1 Team B Gm3',
            # Singles 2
            'S2 Team A Player', 'S2 Team A Score', 'S2 Team A Gm1', 'S2 Team A Gm2', 'S2 Team A Gm3',
            'S2 Team B Player', 'S2 Team B Score', 'S2 Team B Gm1', 'S2 Team B Gm2', 'S2 Team B Gm3',
            # Singles 3
            'S3 Team A Player', 'S3 Team A Score', 'S3 Team A Gm1', 'S3 Team A Gm2', 'S3 Team A Gm3',
            'S3 Team B Player', 'S3 Team B Score', 'S3 Team B Gm1', 'S3 Team B Gm2', 'S3 Team B Gm3',
            # Singles 4
            'S4 Team A Player', 'S4 Team A Score', 'S4 Team A Gm1', 'S4 Team A Gm2', 'S4 Team A Gm3',
            'S4 Team B Player', 'S4 Team B Score', 'S4 Team B Gm1', 'S4 Team B Gm2', 'S4 Team B Gm3',
            # Doubles
            'D1 Team A PlayerA', 'D1 Team A PlayerB', 'D1 Team A Score', 'D1 Team A Gm1', 'D1 Team A Gm2', 'D1 Team A Gm3',
            'D1 Team B PlayerA', 'D1 Team B PlayerB', 'D1 Team B Score', 'D1 Team B Gm1', 'D1 Team B Gm2', 'D1 Team B Gm3',
            # Golden Game
            'GG Team A Score', 'GG Team A Round Score', 'GG Team A Players',
            'GG Team B Score', 'GG Team B Round Score', 'GG Team B Players',
        ])
        
        for entry in detailed_results:
            match = entry['match']
            result = entry['result']
            season = schedule_season_map.get(match.get('scheduleId', ''), 'Unknown')
            
            teamA = result.get('teamA', {})
            teamB = result.get('teamB', {})
            
            teamA_info = teamA.get('team_info', {})
            teamB_info = teamB.get('team_info', {})
            
            teamA_score = teamA.get('team_score', 0)
            teamB_score = teamB.get('team_score', 0)
            
            if teamA_score > teamB_score:
                winner = teamA_info.get('name', '')
            elif teamB_score > teamA_score:
                winner = teamB_info.get('name', '')
            else:
                winner = 'Tie'
            
            def get_player_name(player_data):
                if player_data and isinstance(player_data, dict):
                    return player_data.get('name', '')
                return ''
            
            def get_singles(team_data, round_key):
                rd = team_data.get(round_key, {})
                return (
                    get_player_name(rd.get('player')),
                    rd.get('round_score', 0),
                    rd.get('gm_1', 0),
                    rd.get('gm_2', 0),
                    rd.get('gm_3', 0)
                )
            
            def get_doubles(team_data):
                rd = team_data.get('doubles_1', {})
                return (
                    get_player_name(rd.get('playerA')),
                    get_player_name(rd.get('playerB')),
                    rd.get('round_score', 0),
                    rd.get('gm_1', 0),
                    rd.get('gm_2', 0),
                    rd.get('gm_3', 0)
                )
            
            def get_golden(team_data):
                gg = team_data.get('golden_game', {})
                players = gg.get('players', [])
                player_names = ', '.join([get_player_name(p) for p in players])
                return (
                    gg.get('score', 0),
                    gg.get('round_score', 0),
                    player_names
                )
            
            row = [
                season,
                match.get('date', ''),
                match.get('venue', ''),
                match.get('city', ''),
                match.get('state', ''),
                teamA_info.get('name', ''),
                teamA_score,
                teamB_info.get('name', ''),
                teamB_score,
                winner,
            ]
            
            # Singles 1-4 for both teams
            for s in ['singles_1', 'singles_2', 'singles_3', 'singles_4']:
                row.extend(get_singles(teamA, s))
                row.extend(get_singles(teamB, s))
            
            # Doubles
            row.extend(get_doubles(teamA))
            row.extend(get_doubles(teamB))
            
            # Golden Game
            row.extend(get_golden(teamA))
            row.extend(get_golden(teamB))
            
            writer.writerow(row)
    
    print(f"  Written {len(detailed_results)} rows")
    
    # 9. Write teams CSV
    teams_csv_path = os.path.join(output_dir, "mltt_teams.csv")
    print(f"\nWriting teams to {teams_csv_path}...")
    
    with open(teams_csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Team ID', 'Name', 'Region', 'Primary Color', 'Seasons'])
        for t in teams:
            if t['name'] != 'Free Agent':
                writer.writerow([
                    t['id'],
                    t['name'],
                    t.get('region', ''),
                    t.get('primaryColor', ''),
                    ', '.join(t.get('seasons', []))
                ])
    
    # 10. Write seasons CSV  
    seasons_csv_path = os.path.join(output_dir, "mltt_seasons.csv")
    print(f"Writing seasons to {seasons_csv_path}...")
    
    with open(seasons_csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Season ID', 'Season Name', 'Start Date', 'End Date'])
        for s in seasons:
            writer.writerow([s['id'], s['seasonName'], s['startDate'], s['endDate']])
    
    # 11. Write standings CSV
    print("\nFetching standings...")
    standings = fetch_json(f"{BASE_URL}/standings")
    if standings:
        standings_csv_path = os.path.join(output_dir, "mltt_standings.csv")
        print(f"Writing standings to {standings_csv_path}...")
        with open(standings_csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Team', 'Region', 'Matches Won', 'Matches Lost', 'Matches Played',
                'Singles Won', 'Singles Lost', 'Doubles Won', 'Doubles Lost',
                'Golden Won', 'Golden Lost', 'Points For', 'Points Against',
                'Win Pct'
            ])
            for st in standings:
                writer.writerow([
                    st.get('name', ''),
                    st.get('region', ''),
                    st.get('matchesWon', 0),
                    st.get('matchesLost', 0),
                    st.get('matchesPlayed', 0),
                    st.get('singlesWon', 0),
                    st.get('singlesLost', 0),
                    st.get('doublesWon', 0),
                    st.get('doublesLost', 0),
                    st.get('goldenWon', 0),
                    st.get('goldenLost', 0),
                    st.get('pointsFor', 0),
                    st.get('pointsAgainst', 0),
                    st.get('formattedPct', '')
                ])
    
    print("\n" + "="*60)
    print("DONE! Files created:")
    print(f"  1. {matches_csv_path}")
    print(f"     - All {len(all_matches)} matches (overview with scores)")
    print(f"  2. {results_csv_path}")
    print(f"     - {len(detailed_results)} completed matches with detailed round-by-round results")
    print(f"  3. {teams_csv_path}")
    print(f"     - All teams info")
    print(f"  4. {seasons_csv_path}")
    print(f"     - All seasons info")
    if standings:
        print(f"  5. {standings_csv_path}")
        print(f"     - Current season standings")
    print("="*60)

if __name__ == "__main__":
    main()
