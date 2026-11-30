print("Welcome to MTG AI Coach!")

game_state = {
    "turn": 3,
    "phase": "combat",
    "players": {
        "you": {
            "life": 20
        },
        "opponent": {
            "life": 14
        }
    }
}

print(game_state["players"]["you"]["life"])