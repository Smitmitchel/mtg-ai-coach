
from card_database import find_card

# Ask the user for a card name
card_name = input("Enter a card name: ")

# Search the database
card = find_card(card_name)

# Display the result
if card:
    print(f"\nName: {card['name']}")
    print(f"Mana cost: {card.get('mana_cost')}")
    print(f"Type: {card['type_line']}")
    print(f"Rules text: {card.get('oracle_text')}")
    print(f"Flavor text: {card.get('flavor_text', 'No flavor text available')}")
else:
    print("Card not found.")
