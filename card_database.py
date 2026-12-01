
import requests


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
