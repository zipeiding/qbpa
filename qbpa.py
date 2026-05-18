import numpy as np
from scipy.optimize import minimize
import math
from datetime import datetime, date

# --- YOUR DATA ---
# Each entry is a dict with players, pp20tuhs, rounds, and date
# Players and pp20tuhs are lists of the same length

teammate_data = [
    {
        "players": ["QIN", "GAD", "RDY", "FDY"],
        "pp20tuhs": [15, 32.5, 13.75, 10],
        "rounds": 4,
        "date": "2025-08",
    },
    {
        "players": ["QIN", "GAD", "TSA", "FDY"],
        "pp20tuhs": [30, 20, -10, 0],
        "rounds": 1,
        "date": "2025-08",
    },
    {
        "players": ["QIN", "GAD", "RDY", "TSA"],
        "pp20tuhs": [20, 10, 30, 35],
        "rounds": 2,
        "date": "2025-08",
    },
    {
        "players": ["QIN", "GAD", "TSA"],
        "pp20tuhs": [15, 20, 32.5],
        "rounds": 2,
        "date": "2025-08",
    },
    {
        "players": ["QIN", "DAI", "SEA", "VIT"],
        "pp20tuhs": [38.57, 23.32, 21.97, 7.62],
        "rounds": 11,
        "date": "2025-11",
    },
    {
        "players": ["GUI", "GAD", "TSA", "WAD"],
        "pp20tuhs": [67.27, 25.91, 20.45, 12.27],
        "rounds": 11,
        "date": "2025-11",
    },
    {
        "players": ["QIN", "BUT", "SEA", "VIT", "WAD"],
        "pp20tuhs": [52.5, 16.25, 7.5, 11.25, 6.25],
        "rounds": 4,
        "date": "2025-11",
    },
    {
        "players": ["QIN", "BUT", "SEA", "VIT", "TSA", "WAD"],
        "pp20tuhs": [37.5, 32.5, 40, 25, 30, -5],
        "rounds": 2,
        "date": "2025-11",
    },
    {
        "players": ["QIN", "SEA", "VIT", "TSA", "WAD"],
        "pp20tuhs": [33.33, 13.33, 0, -1.67, 0],
        "rounds": 3,
        "date": "2025-11",
    },
    {
        "players": ["QIN", "GUI", "WAD", "TSA"],
        "pp20tuhs": [23.33, 18.33, 20, 18.33],
        "rounds": 3,
        "date": "2025-12",
    },
    {
        "players": ["QIN", "GUI", "WAD"],
        "pp20tuhs": [29.17, 28.33, 28.83],
        "rounds": 6,
        "date": "2025-12",
    },
    {
        "players": ["QIN", "SEA", "VIT", "WAD"],
        "pp20tuhs": [32.14, 28.57, 20.71, 20.71],
        "rounds": 7,
        "date": "2026-01",
    },
    {
        "players": ["QIN", "SEA", "VIT"],
        "pp20tuhs": [50, 10, 22.5],
        "rounds": 2,
        "date": "2026-01",
    },
    {
        "players": ["QIN", "TSA"],
        "pp20tuhs": [67.22, 61.11],
        "rounds": 9,
        "date": "2026-02",
    },
    {
        "players": ["SEA", "VIT"],
        "pp20tuhs": [61.11, 35.00],
        "rounds": 9,
        "date": "2026-02",
    },
    {
        "players": ["QIN", "WAD"],
        "pp20tuhs": [47.5, 22.5],
        "rounds": 6,
        "date": "2026-02",
    },
    {
        "players": ["QIN", "SEA", "WAD"],
        "pp20tuhs": [32.5, 35, 0],
        "rounds": 2,
        "date": "2026-02",
    },
    {
        "players": ["QIN", "SEA"],
        "pp20tuhs": [42.5, 57.5],
        "rounds": 2,
        "date": "2026-03",
    },
    {
        "players": ["QIN", "SEA", "TSA"],
        "pp20tuhs": [43.33, 30, 41.67],
        "rounds": 3,
        "date": "2026-03",
    },
    {
        "players": ["TSA", "GUI", "SEA"],
        "pp20tuhs": [33.33, 15, 16.67],
        "rounds": 3,
        "date": "2026-05",
    },
    {
        "players": ["QIN", "TSA", "GUI", "SEA"],
        "pp20tuhs": [23.33, 26.67, 16.67, 23.33],
        "rounds": 3,
        "date": "2026-05",
    },
    {
        "players": ["QIN", "TSA", "GUI", "SEA", "WAD"],
        "pp20tuhs": [-6.67, 16.67, 0, 30, 6.67],
        "rounds": 2,
        "date": "2026-05",
    },
    # ... add all your tournaments here
]

# --- CONFIG ---
REFERENCE_DATE = datetime.today()  # or pin to a specific date, e.g. datetime(2025, 5, 1)
HALF_LIFE_MONTHS = 5              # tournaments ~12 months ago count half as much
UP_TO_DATE = None                  # set to e.g. "2025-06" to filter future entries, or None

def parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m")

def months_ago(date_str):
    d = parse_date(date_str)
    delta = REFERENCE_DATE - d
    return delta.days / 30.44  # average days per month

def time_weight(date_str, rounds):
    months = months_ago(date_str)
    decay = math.exp(-math.log(2) * months / HALF_LIFE_MONTHS)
    return math.log1p(rounds) * decay

# --- FILTER ---
filtered_data = [
    entry for entry in teammate_data
    if UP_TO_DATE is None or entry["date"] <= UP_TO_DATE
]

# --- SETUP ---
all_players = sorted(set(p for entry in filtered_data for p in entry["players"]))
player_index = {p: i for i, p in enumerate(all_players)}
n = len(all_players)

print(f"Players: {all_players}")

# --- ERROR FUNCTION ---
def total_error(ratings_raw):
    ratings = np.exp(ratings_raw)
    error = 0.0

    for entry in filtered_data:
        players = entry["players"]
        pp20tuhs = entry["pp20tuhs"]
        rounds = entry["rounds"]

        total_pp = sum(pp20tuhs)
        if total_pp == 0:
            continue

        total_rating = sum(ratings[player_index[p]] for p in players)
        w = time_weight(entry["date"], rounds)

        for player, pp in zip(players, pp20tuhs):
            i = player_index[player]
            expected = ratings[i] / total_rating
            actual = pp / total_pp
            error += w * (expected - actual) ** 2

    return error

# --- SOLVE ---
x0 = np.full(n, math.log(1000))
result = minimize(total_error, x0, method='L-BFGS-B')

# Reconstruct and normalise to mean of 1000
final_ratings = np.exp(result.x)
final_ratings = final_ratings * (1000 / np.mean(final_ratings))

# --- OUTPUT ---
print("\n--- Player Ratings ---")
ranked = sorted(zip(all_players, final_ratings), key=lambda x: -x[1])
for player, rating in ranked:
    print(f"  {player:<20} {rating:.1f}")

print(f"\nOptimization success: {result.success}")
print(f"Total error: {result.fun:.6f}")