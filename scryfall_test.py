
import requests


def find_card_by_arena_id(arena_id):
    url = f"https://api.scryfall.com/cards/arena/{arena_id}"

    headers = {
        "User-Agent": "MTG-AI-Coach/0.1",
        "Accept": "application/json"
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Card lookup failed:", response.status_code)
        return

    card = response.json()

    print(f"Name: {card['name']}")
    print(f"Mana cost: {card.get('mana_cost')}")
    print(f"Type: {card['type_line']}")
    print(f"Rules text: {card.get('oracle_text')}")
    print(f"Arena ID: {card.get('arena_id')}")


find_card_by_arena_id(103454)
