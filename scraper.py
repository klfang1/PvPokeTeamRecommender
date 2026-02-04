import requests
from collections import Counter

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}
# Get pokemon species types from PvPoke master json
GM_URL = "https://pvpoke.com/data/gamemaster.json"
gamemaster = requests.get(GM_URL, headers=HEADERS).json()
species_types = {
    p["speciesId"]: p["types"]
    for p in gamemaster["pokemon"]
}

# Get top 50 pokemon from PvPoke league ranking json and the typing frequency
BASE = "https://pvpoke.com/data/rankings/all/overall"
CP_MAP = {
    "great": 1500,
    "ultra": 2500,
    "master": 10000
}

league = "ultra"
url = f"{BASE}/rankings-{CP_MAP[league]}.json"
rankings = requests.get(url).json()
type_counts = Counter()

for p in rankings[:50]:
    sid = p["speciesId"]
    p["types"] = species_types.get(sid, [])
    # print(p["speciesName"], p["types"])
    type_counts.update(p["types"])

del type_counts["none"]
print(type_counts)

# USE PokeAPI to get type matchup info and get counts of favorable matchup types subtracted by unfavorable matchup types
POKEAPI_TYPE_URL = "https://pokeapi.co/api/v2/type/"
matchup_counts = Counter()

for type in type_counts:
    type_info = requests.get(POKEAPI_TYPE_URL + type).json()["damage_relations"]
    for t in type_info["double_damage_from"]:
        matchup_counts.update([t['name']])
        matchup_counts[t['name']] += type_counts[type] - 1
    for t in type_info["half_damage_from"]:
        matchup_counts.update([t['name']])
        matchup_counts[t['name']] -= type_counts[type] + 1
    for t in type_info["no_damage_from"]:
        matchup_counts.update([t['name']])
        matchup_counts[t['name']] -= type_counts[type] + 1

print(matchup_counts)
