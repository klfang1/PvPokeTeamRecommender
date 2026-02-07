import requests
from collections import Counter

class Move:
    def __init__(self, name, power, energy_delta, cooldown, move_type):
        self.name = name
        self.power = power
        self.energy_delta = energy_delta
        self.cooldown = cooldown
        self.move_type = move_type
    
    def __str__(self):
        return (
            f"{self.name} "
            f"(Type: {self.move_type}, "
            f"Power: {self.power}, "
            f"Energy: {self.energy_delta}, "
            f"Cooldown: {self.cooldown}ms)"
        )



class Pokemon:
    def __init__(self, name, attack, defense, hp, types, fast_move, charge_moves):
        self.name = name
        self.attack = attack
        self.defense = defense
        self.hp = hp
        self.types = types
        self.fast_move = fast_move
        self.charge_moves = charge_moves

        self.energy = 0
        self.current_hp = hp

    def reset(self):
        self.energy = 0
        self.current_hp = self.hp

    def __str__(self):
        return (
            f"{self.name:<12} "
            f"{'/'.join(self.types):<15} | "
            f"ATK {self.attack:<6} DEF {self.defense:<6} HP {self.current_hp}/{self.hp} | "
            f"Fast: {self.fast_move.name} | "
            f"Charged: {[m.name for m in self.charge_moves]}"
        )

# Normalize move names from PoGo API to PvPoke
def normalize_move_name(name):
    return (
        name.upper()
            .replace(" ", "_")
            .replace("-", "_")
            .replace("’", "")
            .replace("'", "")
    )

LEAGUE_MAP = {
        "great": 1500,
        "ultra": 2500,
        "master": 10000
    }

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
# Get pokemon fast move info from PoGo API
PVP_FM_URL = "https://pogoapi.net/api/v1/pvp_fast_moves.json"
pvpFastMoves = requests.get(PVP_FM_URL, headers=HEADERS).json()
fast_moves = {
    normalize_move_name(m["name"]): {
        "type": m["type"],
        "power": m["power"],
        "energy": m["energy_delta"],
        "turn_duration": m["turn_duration"]
    }
    for m in pvpFastMoves
}

# Get pokemon charged move info from PoGo API 
PVP_C_URL = "https://pogoapi.net/api/v1/pvp_charged_moves.json"
pvpChargedMoves = requests.get(PVP_C_URL, headers=HEADERS).json()
charged_moves = {
    normalize_move_name(m["name"]): {
        "type": m["type"],
        "power": m["power"],
        "energy": m["energy_delta"],
        "turn_duration": m["turn_duration"]
    }
    for m in pvpChargedMoves
}

# Create a Pokemon object using the info from PvPoke
def createPokemon(p):
    fastMove = Move(p["moveset"][0], fast_moves[p["moveset"][0]]["power"], fast_moves[p["moveset"][0]]["energy"], fast_moves[p["moveset"][0]]["turn_duration"], fast_moves[p["moveset"][0]]["type"])
    chargedMoves = []
    if p["moveset"][1] in charged_moves:
        chargedMoves.append(Move(p["moveset"][1], charged_moves[p["moveset"][1]]["power"], charged_moves[p["moveset"][1]]["energy"], charged_moves[p["moveset"][1]]["turn_duration"], charged_moves[p["moveset"][1]]["type"]))
    if p["moveset"][2] in charged_moves:
        chargedMoves.append(Move(p["moveset"][2], charged_moves[p["moveset"][2]]["power"], charged_moves[p["moveset"][2]]["energy"], charged_moves[p["moveset"][2]]["turn_duration"], charged_moves[p["moveset"][2]]["type"]))
    return Pokemon(p["speciesId"], p["stats"]["atk"], p["stats"]["def"], p["stats"]["hp"], species_types[p["speciesId"]], fastMove, chargedMoves)

# Get top 50 pokemon from PvPoke league ranking json
def getTop50MetaPokemonList(league):
    url = f"https://pvpoke.com/data/rankings/all/overall/rankings-{LEAGUE_MAP[league]}.json"
    rankings = requests.get(url).json()   
    top50List = []
    for p in rankings[:50]:
        top50List.append(createPokemon(p))
    return top50List

# Get the type effectiveness for all types from PoGo API
def getTypeEffectivenessMatchups():
    url = "https://pogoapi.net/api/v1/type_effectiveness.json"
    rawTypeData = requests.get(url).json()
    return rawTypeData
