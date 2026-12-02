
import json
import requests


def load_cards():
    with open("data/foundations_cards.json", "r") as file:
        cards = json.load(file)

    return cards


def find_cards(search_term):
    cards = load_cards()
    matching_cards = []

    for card in cards:
        if search_term.lower() in card["name"].lower():
            if card["name"] not in [c["name"] for c in matching_cards]:
                matching_cards.append(card)

    return matching_cards


def find_card_by_arena_id(arena_id):
    url = f"https://api.scryfall.com/cards/arena/{arena_id}"

    headers = {
        "User-Agent": "MTG-AI-Coach/0.1",
        "Accept": "application/json"
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Card lookup failed: {arena_id}")
        return None

    return response.json()
