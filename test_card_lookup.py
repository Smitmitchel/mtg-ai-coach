from card_database import find_card_by_arena_id

card = find_card_by_arena_id(103454)

if card:
    print(card["name"])
    print(card["arena_id"])