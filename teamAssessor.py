import scraper as s

LEAGUE_MAP = {
    "great": 1500,
    "ultra": 2500,
    "master": 10000
}

pokemon_1 = "furret"
pokemon_2 = "clefable"
pokemon_3 = "bastiodon"

league = "great"

top50list = s.getTop50MetaPokemonList(league)
for p in top50list:
    print(p)

