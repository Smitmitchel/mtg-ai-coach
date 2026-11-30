import json

def load_cards():
    with open("data/foundations_cards.json", "r") as file:
        cards = json.load(file)

    return cards


def find_card(card_name):
    cards = load_cards()

    for card in cards:
        if card["name"].lower() == card_name.lower():
            return card

    return None
