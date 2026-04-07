"""
Create a professionally formatted Excel workbook from MLTT match results.
"""

import csv
import os

# Try to install openpyxl if not available
try:
    import openpyxl
except ImportError:
    import subprocess
    subprocess.check_call(["pip", "install", "openpyxl"])
    import openpyxl

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from copy import copy

# ── Color palette ──────────────────────────────────────────────────
NAVY       = "1B2A4A"
DARK_BLUE  = "2C3E6B"
MED_BLUE   = "4A6FA5"
LIGHT_BLUE = "D6E4F0"
PALE_BLUE  = "EBF1F8"
WHITE      = "FFFFFF"
GOLD       = "E8B931"
LIGHT_GOLD = "FFF8E1"
GREEN_BG   = "E8F5E9"
GREEN_TXT  = "2E7D32"
RED_BG     = "FFEBEE"
RED_TXT    = "C62828"
GRAY       = "F5F5F5"
MED_GRAY   = "BDBDBD"
DARK_GRAY  = "616161"

# ── Reusable styles ───────────────────────────────────────────────
thin_border = Border(
    left=Side(style='thin', color=MED_GRAY),
    right=Side(style='thin', color=MED_GRAY),
    top=Side(style='thin', color=MED_GRAY),
    bottom=Side(style='thin', color=MED_GRAY),
)

header_font      = Font(name='Calibri', bold=True, size=11, color=WHITE)
header_fill      = PatternFill(start_color=NAVY, end_color=NAVY, fill_type='solid')
sub_header_font  = Font(name='Calibri', bold=True, size=10, color=WHITE)
sub_header_fill  = PatternFill(start_color=MED_BLUE, end_color=MED_BLUE, fill_type='solid')
section_font     = Font(name='Calibri', bold=True, size=10, color=NAVY)
section_fill     = PatternFill(start_color=LIGHT_BLUE, end_color=LIGHT_BLUE, fill_type='solid')
data_font        = Font(name='Calibri', size=10)
title_font       = Font(name='Calibri', bold=True, size=16, color=NAVY)
subtitle_font    = Font(name='Calibri', bold=True, size=12, color=DARK_GRAY)
winner_font      = Font(name='Calibri', bold=True, size=10, color=GREEN_TXT)
winner_fill      = PatternFill(start_color=GREEN_BG, end_color=GREEN_BG, fill_type='solid')
loser_font       = Font(name='Calibri', size=10, color=RED_TXT)
loser_fill       = PatternFill(start_color=RED_BG, end_color=RED_BG, fill_type='solid')
gold_fill        = PatternFill(start_color=LIGHT_GOLD, end_color=LIGHT_GOLD, fill_type='solid')
alt_fill         = PatternFill(start_color=PALE_BLUE, end_color=PALE_BLUE, fill_type='solid')
center_align     = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_align       = Alignment(horizontal='left', vertical='center', wrap_text=True)
right_align      = Alignment(horizontal='right', vertical='center')


def style_cell(cell, font=data_font, fill=None, alignment=center_align, border=thin_border):
    cell.font = font
    if fill:
        cell.fill = fill
    cell.alignment = alignment
    cell.border = border


def auto_width(ws, min_w=8, max_w=28):
    for col_cells in ws.columns:
        length = min_w
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            if cell.value:
                length = max(length, min(len(str(cell.value)) + 3, max_w))
        ws.column_dimensions[col_letter].width = length


def add_header_row(ws, row, headers, font_=header_font, fill_=header_fill):
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=c, value=h)
        style_cell(cell, font=font_, fill=fill_, alignment=center_align)


# ── Load CSV data ─────────────────────────────────────────────────
csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "mltt_match_results_detailed.csv")

rows = []
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

print(f"Loaded {len(rows)} match results")

wb = Workbook()

# =====================================================================
# SHEET 1  –  All Matches (clean overview)
# =====================================================================
ws1 = wb.active
ws1.title = "All Matches"
ws1.sheet_properties.tabColor = NAVY

# Title row
ws1.merge_cells('A1:I1')
title_cell = ws1['A1']
title_cell.value = "Major League Table Tennis - Match Results"
title_cell.font = title_font
title_cell.alignment = Alignment(horizontal='center', vertical='center')
ws1.row_dimensions[1].height = 36

# Subtitle
ws1.merge_cells('A2:I2')
sub = ws1['A2']
sub.value = f"All {len(rows)} completed matches  |  Seasons 2 & 3"
sub.font = subtitle_font
sub.alignment = Alignment(horizontal='center', vertical='center')
ws1.row_dimensions[2].height = 22

headers = [
    '#', 'Season', 'Date', 'Venue', 'City, State',
    'Team A', 'Score', 'Team B', 'Score', 'Winner', 'Margin'
]
add_header_row(ws1, 4, headers)
ws1.row_dimensions[4].height = 24

for i, r in enumerate(rows):
    row_num = 5 + i
    ws1.row_dimensions[row_num].height = 20

    score_a = int(r.get('Team A Score', 0) or 0)
    score_b = int(r.get('Team B Score', 0) or 0)
    winner = r.get('Winner', '')
    margin = abs(score_a - score_b)
    location = f"{r.get('City','')}, {r.get('State','')}"

    vals = [i+1, r['Season'], r['Date'], r['Venue'], location,
            r['Team A'], score_a, r['Team B'], score_b, winner, margin]

    is_alt = i % 2 == 1
    bg = alt_fill if is_alt else None

    for c, v in enumerate(vals, 1):
        cell = ws1.cell(row=row_num, column=c, value=v)
        style_cell(cell, fill=bg)

    # Highlight winner / loser scores
    if score_a > score_b:
        style_cell(ws1.cell(row=row_num, column=6), font=winner_font, fill=winner_fill)
        style_cell(ws1.cell(row=row_num, column=7), font=winner_font, fill=winner_fill)
        style_cell(ws1.cell(row=row_num, column=8), font=loser_font, fill=loser_fill)
        style_cell(ws1.cell(row=row_num, column=9), font=loser_font, fill=loser_fill)
    elif score_b > score_a:
        style_cell(ws1.cell(row=row_num, column=6), font=loser_font, fill=loser_fill)
        style_cell(ws1.cell(row=row_num, column=7), font=loser_font, fill=loser_fill)
        style_cell(ws1.cell(row=row_num, column=8), font=winner_font, fill=winner_fill)
        style_cell(ws1.cell(row=row_num, column=9), font=winner_font, fill=winner_fill)

    # Winner column
    style_cell(ws1.cell(row=row_num, column=10),
               font=Font(name='Calibri', bold=True, size=10, color=GREEN_TXT))

# Freeze & filter
ws1.freeze_panes = 'A5'
ws1.auto_filter.ref = f"A4:K{4+len(rows)}"
auto_width(ws1)

print("  [OK] All Matches sheet")

# =====================================================================
# SHEET 2  –  Detailed Results (singles + doubles + golden game)
# =====================================================================
ws2 = wb.create_sheet("Detailed Results")
ws2.sheet_properties.tabColor = DARK_BLUE

ws2.merge_cells('A1:V1')
ws2['A1'].value = "Detailed Match Results - Round-by-Round Breakdown"
ws2['A1'].font = title_font
ws2['A1'].alignment = Alignment(horizontal='center', vertical='center')
ws2.row_dimensions[1].height = 36

current_row = 3

for idx, r in enumerate(rows):
    score_a = int(r.get('Team A Score', 0) or 0)
    score_b = int(r.get('Team B Score', 0) or 0)
    team_a = r.get('Team A', '')
    team_b = r.get('Team B', '')
    winner = r.get('Winner', '')

    # Match header bar
    match_label = f"Match #{idx+1} - {r['Date']}  |  {r.get('Venue','')}  ({r.get('City','')}, {r.get('State','')})"
    ws2.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=22)
    hdr = ws2.cell(row=current_row, column=1, value=match_label)
    style_cell(hdr, font=Font(name='Calibri', bold=True, size=11, color=WHITE),
               fill=PatternFill(start_color=NAVY, end_color=NAVY, fill_type='solid'),
               alignment=Alignment(horizontal='left', vertical='center'))
    ws2.row_dimensions[current_row].height = 26
    current_row += 1

    # Score summary row
    if score_a > score_b:
        summary = f"[W]  {team_a}  {score_a}  -  {score_b}  {team_b}"
    else:
        summary = f"{team_a}  {score_a}  -  {score_b}  {team_b}  [W]"
    ws2.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=22)
    sc = ws2.cell(row=current_row, column=1, value=summary)
    style_cell(sc, font=Font(name='Calibri', bold=True, size=12, color=NAVY),
               fill=PatternFill(start_color=LIGHT_GOLD, end_color=LIGHT_GOLD, fill_type='solid'),
               alignment=Alignment(horizontal='center', vertical='center'))
    ws2.row_dimensions[current_row].height = 28
    current_row += 1

    # Round headers
    round_headers = ['Round', f'{team_a} Player', 'Rd Score', 'Gm 1', 'Gm 2', 'Gm 3',
                     '', f'{team_b} Player', 'Rd Score', 'Gm 1', 'Gm 2', 'Gm 3']
    for c, h in enumerate(round_headers, 1):
        cell = ws2.cell(row=current_row, column=c, value=h)
        style_cell(cell, font=sub_header_font, fill=sub_header_fill)
    ws2.row_dimensions[current_row].height = 22
    current_row += 1

    # Singles 1–4 and Doubles
    round_data = [
        ('Singles 1', 'S1'),
        ('Singles 2', 'S2'),
        ('Singles 3', 'S3'),
        ('Singles 4', 'S4'),
    ]

    for label, prefix in round_data:
        a_player = r.get(f'{prefix} Team A Player', '')
        a_score  = r.get(f'{prefix} Team A Score', '')
        a_g1     = r.get(f'{prefix} Team A Gm1', '')
        a_g2     = r.get(f'{prefix} Team A Gm2', '')
        a_g3     = r.get(f'{prefix} Team A Gm3', '')
        b_player = r.get(f'{prefix} Team B Player', '')
        b_score  = r.get(f'{prefix} Team B Score', '')
        b_g1     = r.get(f'{prefix} Team B Gm1', '')
        b_g2     = r.get(f'{prefix} Team B Gm2', '')
        b_g3     = r.get(f'{prefix} Team B Gm3', '')

        vals = [label, a_player, a_score, a_g1, a_g2, a_g3, 'vs', b_player, b_score, b_g1, b_g2, b_g3]

        # Determine who won this round
        try:
            a_sc = int(a_score)
            b_sc = int(b_score)
        except:
            a_sc = b_sc = 0

        for c, v in enumerate(vals, 1):
            cell = ws2.cell(row=current_row, column=c, value=v)
            if c == 1:
                style_cell(cell, font=section_font, fill=section_fill, alignment=left_align)
            elif c == 7:
                style_cell(cell, font=Font(name='Calibri', bold=True, size=10, color=DARK_GRAY),
                           alignment=center_align)
            elif c in (2, 3, 4, 5, 6):
                if a_sc > b_sc:
                    style_cell(cell, font=winner_font, fill=winner_fill)
                elif a_sc < b_sc:
                    style_cell(cell, font=loser_font, fill=loser_fill)
                else:
                    style_cell(cell)
            elif c in (8, 9, 10, 11, 12):
                if b_sc > a_sc:
                    style_cell(cell, font=winner_font, fill=winner_fill)
                elif b_sc < a_sc:
                    style_cell(cell, font=loser_font, fill=loser_fill)
                else:
                    style_cell(cell)
            else:
                style_cell(cell)

        ws2.row_dimensions[current_row].height = 20
        current_row += 1

    # Doubles row
    d_a_pA = r.get('D1 Team A PlayerA', '')
    d_a_pB = r.get('D1 Team A PlayerB', '')
    d_a_sc = r.get('D1 Team A Score', '')
    d_a_g1 = r.get('D1 Team A Gm1', '')
    d_a_g2 = r.get('D1 Team A Gm2', '')
    d_a_g3 = r.get('D1 Team A Gm3', '')
    d_b_pA = r.get('D1 Team B PlayerA', '')
    d_b_pB = r.get('D1 Team B PlayerB', '')
    d_b_sc = r.get('D1 Team B Score', '')
    d_b_g1 = r.get('D1 Team B Gm1', '')
    d_b_g2 = r.get('D1 Team B Gm2', '')
    d_b_g3 = r.get('D1 Team B Gm3', '')

    d_a_pair = f"{d_a_pA} / {d_a_pB}" if d_a_pA and d_a_pB else d_a_pA
    d_b_pair = f"{d_b_pA} / {d_b_pB}" if d_b_pA and d_b_pB else d_b_pA

    try:
        da_s = int(d_a_sc)
        db_s = int(d_b_sc)
    except:
        da_s = db_s = 0

    d_vals = ['Doubles', d_a_pair, d_a_sc, d_a_g1, d_a_g2, d_a_g3, 'vs', d_b_pair, d_b_sc, d_b_g1, d_b_g2, d_b_g3]
    for c, v in enumerate(d_vals, 1):
        cell = ws2.cell(row=current_row, column=c, value=v)
        if c == 1:
            style_cell(cell, font=section_font, fill=section_fill, alignment=left_align)
        elif c == 7:
            style_cell(cell, font=Font(name='Calibri', bold=True, size=10, color=DARK_GRAY),
                       alignment=center_align)
        elif c in (2, 3, 4, 5, 6):
            if da_s > db_s:
                style_cell(cell, font=winner_font, fill=winner_fill)
            elif da_s < db_s:
                style_cell(cell, font=loser_font, fill=loser_fill)
            else:
                style_cell(cell)
        elif c in (8, 9, 10, 11, 12):
            if db_s > da_s:
                style_cell(cell, font=winner_font, fill=winner_fill)
            elif db_s < da_s:
                style_cell(cell, font=loser_font, fill=loser_fill)
            else:
                style_cell(cell)
        else:
            style_cell(cell)
    ws2.row_dimensions[current_row].height = 20
    current_row += 1

    # Golden Game row
    gg_a_score = r.get('GG Team A Score', '')
    gg_a_rd    = r.get('GG Team A Round Score', '')
    gg_a_plr   = r.get('GG Team A Players', '')
    gg_b_score = r.get('GG Team B Score', '')
    gg_b_rd    = r.get('GG Team B Round Score', '')
    gg_b_plr   = r.get('GG Team B Players', '')

    try:
        ga_s = int(gg_a_rd)
        gb_s = int(gg_b_rd)
    except:
        ga_s = gb_s = 0

    gg_vals = ['Golden Game', gg_a_plr, f"Score: {gg_a_score}", f"Rd: {gg_a_rd}", '', '',
               'vs', gg_b_plr, f"Score: {gg_b_score}", f"Rd: {gg_b_rd}", '', '']
    for c, v in enumerate(gg_vals, 1):
        cell = ws2.cell(row=current_row, column=c, value=v)
        if c == 1:
            style_cell(cell, font=Font(name='Calibri', bold=True, size=10, color="B8860B"),
                       fill=gold_fill, alignment=left_align)
        elif c in (2, 3, 4):
            if ga_s > gb_s:
                style_cell(cell, font=winner_font, fill=PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type='solid'))
            elif ga_s < gb_s:
                style_cell(cell, font=loser_font, fill=PatternFill(start_color="FFEBEE", end_color="FFEBEE", fill_type='solid'))
            else:
                style_cell(cell, fill=gold_fill)
        elif c == 7:
            style_cell(cell, font=Font(name='Calibri', bold=True, size=10, color=DARK_GRAY),
                       alignment=center_align)
        elif c in (8, 9, 10):
            if gb_s > ga_s:
                style_cell(cell, font=winner_font, fill=PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type='solid'))
            elif gb_s < ga_s:
                style_cell(cell, font=loser_font, fill=PatternFill(start_color="FFEBEE", end_color="FFEBEE", fill_type='solid'))
            else:
                style_cell(cell, fill=gold_fill)
        else:
            style_cell(cell, fill=gold_fill)
    ws2.row_dimensions[current_row].height = 20
    current_row += 1

    # Spacer row
    current_row += 1

ws2.freeze_panes = 'A3'
# Set some reasonable widths
col_widths = {1: 14, 2: 30, 3: 10, 4: 8, 5: 8, 6: 8, 7: 5, 8: 30, 9: 10, 10: 8, 11: 8, 12: 8}
for c, w in col_widths.items():
    ws2.column_dimensions[get_column_letter(c)].width = w

print("  [OK] Detailed Results sheet")

# =====================================================================
# SHEET 3  –  Team Records by Season
# =====================================================================
ws3 = wb.create_sheet("Team Records")
ws3.sheet_properties.tabColor = "E8B931"

ws3.merge_cells('A1:L1')
ws3['A1'].value = "Team Records by Season"
ws3['A1'].font = title_font
ws3['A1'].alignment = Alignment(horizontal='center', vertical='center')
ws3.row_dimensions[1].height = 36

# Build team records
team_records = {}
for r in rows:
    season = r['Season']
    team_a = r['Team A']
    team_b = r['Team B']
    score_a = int(r.get('Team A Score', 0) or 0)
    score_b = int(r.get('Team B Score', 0) or 0)

    for team in [team_a, team_b]:
        key = (season, team)
        if key not in team_records:
            team_records[key] = {'wins': 0, 'losses': 0, 'pf': 0, 'pa': 0,
                                 'results': []}

    team_records[(season, team_a)]['pf'] += score_a
    team_records[(season, team_a)]['pa'] += score_b
    team_records[(season, team_b)]['pf'] += score_b
    team_records[(season, team_b)]['pa'] += score_a

    if score_a > score_b:
        team_records[(season, team_a)]['wins'] += 1
        team_records[(season, team_a)]['results'].append('W')
        team_records[(season, team_b)]['losses'] += 1
        team_records[(season, team_b)]['results'].append('L')
    elif score_b > score_a:
        team_records[(season, team_b)]['wins'] += 1
        team_records[(season, team_b)]['results'].append('W')
        team_records[(season, team_a)]['losses'] += 1
        team_records[(season, team_a)]['results'].append('L')

current_row = 3
for season in sorted(set(r['Season'] for r in rows), reverse=True):
    # Season header
    ws3.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=10)
    sh = ws3.cell(row=current_row, column=1, value=season)
    style_cell(sh, font=Font(name='Calibri', bold=True, size=13, color=WHITE),
               fill=PatternFill(start_color=NAVY, end_color=NAVY, fill_type='solid'),
               alignment=Alignment(horizontal='center', vertical='center'))
    ws3.row_dimensions[current_row].height = 30
    current_row += 1

    headers = ['Rank', 'Team', 'W', 'L', 'Win %', 'PF', 'PA', 'Diff', 'Matches', 'Form']
    for c, h in enumerate(headers, 1):
        cell = ws3.cell(row=current_row, column=c, value=h)
        style_cell(cell, font=sub_header_font, fill=sub_header_fill)
    ws3.row_dimensions[current_row].height = 22
    current_row += 1

    # Get teams for this season, sorted by wins then point diff
    season_teams = [(team, data) for (s, team), data in team_records.items() if s == season]
    season_teams.sort(key=lambda x: (x[1]['wins'], x[1]['pf'] - x[1]['pa']), reverse=True)

    for rank, (team, data) in enumerate(season_teams, 1):
        total = data['wins'] + data['losses']
        pct = data['wins'] / total if total else 0
        diff = data['pf'] - data['pa']
        form = '  '.join(data['results'][-5:])  # Last 5

        vals = [rank, team, data['wins'], data['losses'], f"{pct:.3f}",
                data['pf'], data['pa'], diff, total, form]

        is_alt = rank % 2 == 0
        bg = alt_fill if is_alt else None

        for c, v in enumerate(vals, 1):
            cell = ws3.cell(row=current_row, column=c, value=v)
            if c == 2:
                style_cell(cell, fill=bg, alignment=left_align,
                           font=Font(name='Calibri', bold=True, size=10))
            elif c == 8:
                color = GREEN_TXT if diff > 0 else RED_TXT if diff < 0 else DARK_GRAY
                prefix = "+" if diff > 0 else ""
                cell.value = f"{prefix}{diff}"
                style_cell(cell, font=Font(name='Calibri', bold=True, size=10, color=color), fill=bg)
            else:
                style_cell(cell, fill=bg)

        # Top 3 get gold/silver/bronze rank styling
        if rank <= 3:
            rank_colors = {1: "FFD700", 2: "C0C0C0", 3: "CD7F32"}
            rc = ws3.cell(row=current_row, column=1)
            rc.fill = PatternFill(start_color=rank_colors[rank], end_color=rank_colors[rank], fill_type='solid')
            rc.font = Font(name='Calibri', bold=True, size=10)

        ws3.row_dimensions[current_row].height = 22
        current_row += 1

    current_row += 1  # spacer

ws3.freeze_panes = 'A3'
auto_width(ws3, min_w=8, max_w=36)

print("  [OK] Team Records sheet")

# =====================================================================
# SHEET 4  –  Head-to-Head Matrix
# =====================================================================
ws4 = wb.create_sheet("Head-to-Head")
ws4.sheet_properties.tabColor = "4A6FA5"

ws4.merge_cells('A1:L1')
ws4['A1'].value = "Head-to-Head Results - All Seasons"
ws4['A1'].font = title_font
ws4['A1'].alignment = Alignment(horizontal='center', vertical='center')
ws4.row_dimensions[1].height = 36

# Build H2H
all_teams = sorted(set(r['Team A'] for r in rows) | set(r['Team B'] for r in rows))
h2h = {}
for ta in all_teams:
    h2h[ta] = {}
    for tb in all_teams:
        h2h[ta][tb] = {'w': 0, 'l': 0}

for r in rows:
    ta = r['Team A']
    tb = r['Team B']
    sa = int(r.get('Team A Score', 0) or 0)
    sb = int(r.get('Team B Score', 0) or 0)
    if sa > sb:
        h2h[ta][tb]['w'] += 1
        h2h[tb][ta]['l'] += 1
    elif sb > sa:
        h2h[tb][ta]['w'] += 1
        h2h[ta][tb]['l'] += 1

row_start = 3
# Header row
ws4.cell(row=row_start, column=1, value="Team \\ Opponent")
style_cell(ws4.cell(row=row_start, column=1), font=header_font, fill=header_fill, alignment=left_align)
for c, team in enumerate(all_teams, 2):
    # Use short name
    short = team.split()[-1] if len(team.split()) > 1 else team
    cell = ws4.cell(row=row_start, column=c, value=short)
    style_cell(cell, font=header_font, fill=header_fill)
ws4.row_dimensions[row_start].height = 24

for i, team in enumerate(all_teams):
    r_num = row_start + 1 + i
    is_alt = i % 2 == 1
    bg = alt_fill if is_alt else None

    cell = ws4.cell(row=r_num, column=1, value=team)
    style_cell(cell, font=Font(name='Calibri', bold=True, size=10), fill=bg, alignment=left_align)

    for j, opp in enumerate(all_teams, 2):
        cell = ws4.cell(row=r_num, column=j)
        if team == opp:
            cell.value = "-"
            style_cell(cell, fill=PatternFill(start_color=MED_GRAY, end_color=MED_GRAY, fill_type='solid'),
                       font=Font(name='Calibri', size=10, color=DARK_GRAY))
        else:
            w = h2h[team][opp]['w']
            l = h2h[team][opp]['l']
            cell.value = f"{w}-{l}"
            if w > l:
                style_cell(cell, font=winner_font, fill=winner_fill)
            elif l > w:
                style_cell(cell, font=loser_font, fill=loser_fill)
            else:
                style_cell(cell, fill=bg)

    ws4.row_dimensions[r_num].height = 22

ws4.freeze_panes = 'B4'
ws4.column_dimensions['A'].width = 24
for c in range(2, len(all_teams) + 2):
    ws4.column_dimensions[get_column_letter(c)].width = 12

print("  [OK] Head-to-Head sheet")

# =====================================================================
# SHEET 5  –  Match Log by Team
# =====================================================================
ws5 = wb.create_sheet("By Team")
ws5.sheet_properties.tabColor = "2E7D32"

ws5.merge_cells('A1:H1')
ws5['A1'].value = "Match Log by Team"
ws5['A1'].font = title_font
ws5['A1'].alignment = Alignment(horizontal='center', vertical='center')
ws5.row_dimensions[1].height = 36

# Group all matches by team
team_matches = {}
for r in rows:
    for side in ['A', 'B']:
        team = r[f'Team {side}']
        opp_side = 'B' if side == 'A' else 'A'
        opp = r[f'Team {opp_side}']
        my_score = int(r.get(f'Team {side} Score', 0) or 0)
        opp_score = int(r.get(f'Team {opp_side} Score', 0) or 0)
        result = 'W' if my_score > opp_score else 'L' if opp_score > my_score else 'T'

        if team not in team_matches:
            team_matches[team] = []
        team_matches[team].append({
            'season': r['Season'], 'date': r['Date'],
            'venue': r.get('Venue', ''), 'opponent': opp,
            'score': f"{my_score}-{opp_score}", 'result': result,
            'my_score': my_score, 'opp_score': opp_score
        })

current_row = 3
for team in sorted(team_matches.keys()):
    matches = team_matches[team]
    wins = sum(1 for m in matches if m['result'] == 'W')
    losses = sum(1 for m in matches if m['result'] == 'L')

    # Team header
    ws5.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=8)
    th = ws5.cell(row=current_row, column=1,
                  value=f"{team}  ({wins}W - {losses}L)")
    style_cell(th, font=Font(name='Calibri', bold=True, size=12, color=WHITE),
               fill=PatternFill(start_color=NAVY, end_color=NAVY, fill_type='solid'),
               alignment=Alignment(horizontal='left', vertical='center'))
    ws5.row_dimensions[current_row].height = 28
    current_row += 1

    headers = ['#', 'Season', 'Date', 'Opponent', 'Score', 'Result', 'Venue']
    for c, h in enumerate(headers, 1):
        cell = ws5.cell(row=current_row, column=c, value=h)
        style_cell(cell, font=sub_header_font, fill=sub_header_fill)
    ws5.row_dimensions[current_row].height = 22
    current_row += 1

    for i, m in enumerate(matches):
        is_alt = i % 2 == 1
        bg = alt_fill if is_alt else None
        vals = [i+1, m['season'], m['date'], m['opponent'], m['score'],
                m['result'], m['venue']]

        for c, v in enumerate(vals, 1):
            cell = ws5.cell(row=current_row, column=c, value=v)
            if c == 6:
                if v == 'W':
                    style_cell(cell, font=winner_font, fill=winner_fill)
                else:
                    style_cell(cell, font=loser_font, fill=loser_fill)
            else:
                style_cell(cell, fill=bg)

        ws5.row_dimensions[current_row].height = 20
        current_row += 1

    current_row += 1  # spacer

ws5.freeze_panes = 'A3'
auto_width(ws5, max_w=36)

print("  [OK] By Team sheet")

# =====================================================================
# Save
# =====================================================================
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "MLTT_Match_Results.xlsx")
wb.save(output_path)
print(f"\n{'='*60}")
print(f"DONE - Excel workbook saved to:\n    {output_path}")
print(f"{'='*60}")
print(f"\nSheets:")
print(f"  1. All Matches       - Clean overview of all {len(rows)} matches")
print(f"  2. Detailed Results  - Round-by-round breakdown with game scores")
print(f"  3. Team Records      - Win/loss standings by season")
print(f"  4. Head-to-Head      - H2H matrix across all seasons")
print(f"  5. By Team           - Every team's match log")
