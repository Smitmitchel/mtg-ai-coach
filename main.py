import urllib.request
import json

# Get Foundations set information
url = "https://api.scryfall.com/sets/fdn"

request = urllib.request.Request(
    url,
    headers={
        "User-Agent": "MTG-AI-Coach/0.1",
        "Accept": "application/json"
    }
)

response = urllib.request.urlopen(request)
set_data = json.loads(response.read())

# Get the card search URL
next_page = set_data["search_uri"]

all_cards = []

# Download every page
while next_page:

    request = urllib.request.Request(
        next_page,
        headers={
            "User-Agent": "MTG-AI-Coach/0.1",
            "Accept": "application/json"
        }
    )

    response = urllib.request.urlopen(request)
    card_data = json.loads(response.read())

    all_cards.extend(card_data["data"])

    if card_data["has_more"]:
        next_page = card_data["next_page"]
    else:
        next_page = None

# Save cards to JSON
with open("data/foundations_cards.json", "w") as file:
    json.dump(all_cards, file, indent=2)

print(f"Downloaded {len(all_cards)} cards!")
with open("data/foundations_cards.json", "r") as file:
    cards = json.load(file)

print(f"Cards in database: {len(cards)}")
print(f"First card: {cards[0]['name']}")
print(f"Last card: {cards[-1]['name']}")
