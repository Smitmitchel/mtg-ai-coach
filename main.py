
from card_database import find_cards

while True:
    # Ask for a search term
    search_term = input("\nSearch for a card (or type 'quit' to exit): ")

    if search_term.lower() == "quit":
        print("Goodbye!")
        break

    # Find matching cards
    cards = find_cards(search_term)

    if cards:
        print(f"\nFound {len(cards)} cards:\n")

        for index, card in enumerate(cards, start=1):
            print(f"{index}. {card['name']}")

        try:
            selection = int(input("\nSelect a card number: "))
        except ValueError:
            print("Please enter a valid number.")
            continue

        if 1 <= selection <= len(cards):
            card = cards[selection - 1]

            print(f"\nName: {card['name']}")
            print(f"Mana cost: {card.get('mana_cost')}")
            print(f"Type: {card['type_line']}")
            print(f"Rules text: {card.get('oracle_text')}")
            print(f"Flavor text: {card.get('flavor_text', 'No flavor text available')}")

        else:
            print("Invalid selection.")

    else:
        print("No matching cards found.")
