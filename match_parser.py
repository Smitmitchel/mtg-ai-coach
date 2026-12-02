
import json
import sys
from card_database import find_card_by_arena_id


ZONE_NAMES = {
    27: "Stack",
    28: "Battlefield",
    29: "Exile",
    30: "Limbo",
    31: "Player 1 Hand",
    32: "Player 1 Library",
    33: "Player 1 Graveyard",
    35: "Player 2 Hand",
    36: "Player 2 Library",
    37: "Player 2 Graveyard"
}


def load_match_log(filename):
    with open(filename, "r") as file:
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


def extract_zone_transfers(objects):
    transfers = []

    for obj in objects:
        event = obj.get("greToClientEvent", {})

        for message in event.get("greToClientMessages", []):
            if message.get("type") != "GREMessageType_GameStateMessage":
                continue

            state = message.get("gameStateMessage", {})

            for annotation in state.get("annotations", []):
                if "AnnotationType_ZoneTransfer" not in annotation.get("type", []):
                    continue

                details = {}

                for detail in annotation.get("details", []):
                    key = detail.get("key")

                    if "valueInt32" in detail:
                        details[key] = detail["valueInt32"][0]
                    elif "valueString" in detail:
                        details[key] = detail["valueString"][0]

                transfers.append({
                    "game_state_id": state.get("gameStateId"),
                    "instance_id": annotation.get("affectedIds", [None])[0],
                    "from_zone": details.get("zone_src"),
                    "to_zone": details.get("zone_dest"),
                    "category": details.get("category")
                })

    return transfers


def build_card_lookup(objects):
    cards = {}

    for obj in objects:
        event = obj.get("greToClientEvent", {})

        for message in event.get("greToClientMessages", []):
            state = message.get("gameStateMessage", {})

            for card in state.get("gameObjects", []):
                instance_id = card.get("instanceId")
                arena_id = card.get("grpId")

                if instance_id is not None and arena_id is not None:
                    cards[instance_id] = arena_id

    return cards


def analyse_match(filename):
    objects = extract_json_objects(load_match_log(filename))
    transfers = extract_zone_transfers(objects)
    card_lookup = build_card_lookup(objects)

    print(f"\nAnalysing: {filename}")
    print(f"Found {len(transfers)} card movements:\n")

    name_cache = {}

    for transfer in transfers:
        instance_id = transfer["instance_id"]
        arena_id = card_lookup.get(instance_id)

        if arena_id is not None:
            if arena_id not in name_cache:
                card = find_card_by_arena_id(arena_id)
                name_cache[arena_id] = card["name"] if card else "Unknown card"

            card_name = name_cache[arena_id]
        else:
            card_name = "Unknown card"

        source = ZONE_NAMES.get(transfer["from_zone"], "Unknown")
        destination = ZONE_NAMES.get(transfer["to_zone"], "Unknown")

        print(
            f"State {transfer['game_state_id']} | "
            f"{card_name} | "
            f"{source} -> {destination} | "
            f"{transfer['category']}"
        )


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else "data/sample_match.log"
    analyse_match(filename)
