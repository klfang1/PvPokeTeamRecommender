import requests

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
            f"Cooldown: {self.cooldown * 0.5}ms)"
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

    def __str__(self):
        return (
            f"{self.name:<12} "
            f"{'/'.join(self.types):<15} | "
            f"ATK {self.attack:<6} DEF {self.defense:<6} HP {self.hp} | "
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

def is_hidden_power(move_id):
    return move_id.startswith("HIDDEN_POWER_") or move_id == "HIDDEN_POWER"

# Resolve PvPoke move naming issues
def resolve_pvpoke_move(move_id: str, canonical_moves: set[str]) -> str:
    if is_hidden_power(move_id):
        return move_id
    tokens = move_id.upper().split("_")

    # Try longest suffix first
    for i in range(len(tokens)):
        candidate = "_".join(tokens[i:])
        if candidate in canonical_moves:
            return candidate

    raise KeyError(f"Could not resolve PvPoke move: {move_id}")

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
FAST_MOVES = {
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
CHARGED_MOVES = {
    normalize_move_name(m["name"]): {
        "type": m["type"],
        "power": m["power"],
        "energy": m["energy_delta"],
        "turn_duration": m["turn_duration"]
    }
    for m in pvpChargedMoves
}

def createMove(moveName, isFastMove):
    if isFastMove:
        fastMoveName = resolve_pvpoke_move(moveName, FAST_MOVES)
        if is_hidden_power(fastMoveName):
            x = Move(fastMoveName, FAST_MOVES["HIDDEN_POWER"]["power"], FAST_MOVES["HIDDEN_POWER"]["energy"], FAST_MOVES["HIDDEN_POWER"]["turn_duration"], moveName.lower().split("_")[-1].capitalize())
            print(x)
            return x
        else:
            return Move(fastMoveName, FAST_MOVES[fastMoveName]["power"], FAST_MOVES[fastMoveName]["energy"], FAST_MOVES[fastMoveName]["turn_duration"], FAST_MOVES[fastMoveName]["type"])
    chargedMoveName = resolve_pvpoke_move(moveName, CHARGED_MOVES)
    return Move(chargedMoveName, CHARGED_MOVES[chargedMoveName]["power"], CHARGED_MOVES[chargedMoveName]["energy"], CHARGED_MOVES[chargedMoveName]["turn_duration"], CHARGED_MOVES[chargedMoveName]["type"])

# Create a Pokemon object using the info from PvPoke
def createPokemon(p):
    isFastMove = True
    chargedMoves = []
    for move in p["moveset"]:
        if isFastMove:
            fastMove = createMove(move, isFastMove)
            isFastMove = False
        else:
            if move in CHARGED_MOVES:
                chargedMoves.append(createMove(move, isFastMove)) 
    return Pokemon(p["speciesId"], p["stats"]["atk"], p["stats"]["def"], p["stats"]["hp"], species_types[p["speciesId"]], fastMove, chargedMoves)

# Get user's pokemon team info and the info for the top 50 pokemon from PvPoke league ranking json
def getMetaAndTeamList(league, team):
    url = f"https://pvpoke.com/data/rankings/all/overall/rankings-{LEAGUE_MAP[league]}.json"
    rankings = requests.get(url).json()   
    top50List = []
    teamList = []
    for num, pokemon in enumerate(rankings):
        if num < 50:
            top50List.append(createPokemon(pokemon))
        if pokemon["speciesId"] in team:
            teamList.append(createPokemon(pokemon))
        if len(team) == len(teamList) and num >= 50:
            break
    return top50List, teamList

# Get the type effectiveness for all types from PoGo API
def getTypeEffectivenessMatchups():
    url = "https://pogoapi.net/api/v1/type_effectiveness.json"
    rawTypeData = requests.get(url).json()
    return rawTypeData
