import scraper as s
import battleSimulator as bs

LEAGUE_MAP = {
    "great": 1500,
    "ultra": 2500,
    "master": 10000
}

pokemon_1 = "jellicent"
pokemon_2 = "furret"
pokemon_3 = "altaria"

league = "great"
team_names = [pokemon_1, pokemon_2, pokemon_3]

top50List, teamList = s.getMetaAndTeamList(league, team_names)
print("TOP 50:")
for p in top50List:
    print(p)
print("YOUR TEAM:")
for p in teamList:
    print(p)

team_scores = {pokemon_1:0, pokemon_2:0, pokemon_3:0}
overall_score = 0
for metaPokemon in top50List:
    bestCounter = -100
    for teamPokemon in teamList:
        battleRating = bs.battle_rating(teamPokemon, metaPokemon)
        team_scores[teamPokemon.name] += battleRating
        if battleRating > bestCounter:
            bestCounter = battleRating
    overall_score += bestCounter

for pokemon in team_scores:
    team_scores[pokemon] /= 50
    print(f"{pokemon}'s rating: {team_scores[pokemon]}")

overall_score /= 50
print(f"Overall team's rating: {overall_score}")

