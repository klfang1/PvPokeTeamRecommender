import math
import scraper as s

TYPE_CHART = s.getTypeEffectivenessMatchups()   # types matchups in this format: {'Steel': {'Bug': 1.0, 'Dark': 1.0, ...}}

def type_multiplier(move_type, defender_types):
    mult = 1.0
    for t in defender_types:
        if t:
            mult *= TYPE_CHART.get(move_type, {}).get(t, 1.0)
    return mult

def calculate_damage(attacker, defender, move):
    stab = 1.2 if move.move_type in attacker.types else 1.0
    effectiveness = type_multiplier(move.move_type, defender.types)
    damage = math.floor(
        0.5 * move.power * attacker.attack / defender.defense
        * stab * effectiveness
    ) + 1
    return max(1, damage)

def sort_charged_moves(pokemon_a, pokemon_b, charged_moves):
    return sorted(charged_moves, key= lambda x: calculate_damage(pokemon_a, pokemon_b, x) / abs(x.energy_delta), reverse=True)
    
# Simulate a simple PvP battle between two pokemon, returning a rating of [-100, 100] from A's perspective
def battle_rating(pokemon_a: s.Pokemon, pokemon_b: s.Pokemon):
    time_step = 1
    hp_a = pokemon_a.hp
    hp_b = pokemon_b.hp
    energy_a = 0
    energy_b = 0
    cd_fast_a, cd_fast_b = 0, 0

    # Sort charged moves by power
    charged_moves_a = sort_charged_moves(pokemon_a, pokemon_b, pokemon_a.charge_moves)
    charged_moves_b = sort_charged_moves(pokemon_b, pokemon_a, pokemon_b.charge_moves)

    # Simple loop until one faints
    while hp_a > 0 and hp_b > 0:
        # Fast move A
        if cd_fast_a <= 0:
            dmg = calculate_damage(pokemon_a, pokemon_b, pokemon_a.fast_move)
            hp_b -= dmg
            energy_a += pokemon_a.fast_move.energy_delta
            cd_fast_a = pokemon_a.fast_move.cooldown

        # Fast move B
        if cd_fast_b <= 0:
            dmg = calculate_damage(pokemon_b, pokemon_a, pokemon_b.fast_move)
            hp_a -= dmg
            energy_b += pokemon_b.fast_move.energy_delta
            cd_fast_b = pokemon_b.fast_move.cooldown

        # Charged move A
        for cm in charged_moves_a:
            if energy_a >= cm.energy_delta and type_multiplier(cm.move_type, pokemon_b.types) > 1:
                dmg = calculate_damage(pokemon_a, pokemon_b, cm)
                hp_b -= dmg
                energy_a -= cm.energy_delta
                break  # use one charged move per step

        # Charged move B
        for cm in charged_moves_b:
            if energy_b >= cm.energy_delta and type_multiplier(cm.move_type, pokemon_a.types) > 1:
                dmg = calculate_damage(pokemon_b, pokemon_a, cm)
                hp_a -= dmg
                energy_b -= cm.energy_delta
                break

        # Advance cooldowns
        cd_fast_a -= time_step
        cd_fast_b -= time_step

    # Rating based on remaining HP
    remaining_a = max(0, hp_a)
    remaining_b = max(0, hp_b)
    rating = 100 * (remaining_a - remaining_b) / max(pokemon_a.hp, pokemon_b.hp)
    return round(rating, 1)
