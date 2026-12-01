
import json


def load_match_log():
    with open("data/sample_match.log", "r") as file:
        return file.read()


def extract_json_objects(log):
    decoder = json.JSONDecoder()
    objects = []
    position = 0

    while position < len(log):
        start = log.find("{", position)

        if start == -1:
            break

        try:
            data, end = decoder.raw_decode(log[start:])
            objects.append(data)
            position = start + end

        except json.JSONDecodeError:
            position = start + 1

    return objects


def extract_unique_card_ids(objects):
    card_ids = set()

    for obj in objects:
        gre_event = obj.get("greToClientEvent", {})

        for message in gre_event.get("greToClientMessages", []):
            if message.get("type") != "GREMessageType_GameStateMessage":
                continue

            state = message.get("gameStateMessage", {})

            for card in state.get("gameObjects", []):
                arena_id = card.get("grpId")

                if arena_id is not None:
                    card_ids.add(arena_id)

    return card_ids


match_log = load_match_log()
json_objects = extract_json_objects(match_log)
card_ids = extract_unique_card_ids(json_objects)

print(f"Unique card IDs: {len(card_ids)}")

for card_id in sorted(card_ids):
    print(card_id)
