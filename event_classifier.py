from match_parser import load_match_log, extract_json_objects
from card_database import find_card_by_arena_id


HAND_ZONES = {31, 35}
GRAVEYARD_ZONES = {33, 37}


def get_details(annotation):
    details = {}

    for detail in annotation.get("details", []):
        key = detail.get("key")

        if "valueInt32" in detail:
            details[key] = detail["valueInt32"][0]
        elif "valueString" in detail:
            details[key] = detail["valueString"][0]

    return details


def get_annotation_type(annotation):
    return annotation.get("type", [])


def analyse_cycling(filename):
    objects = extract_json_objects(load_match_log(filename))

    abilities = {}
    actions = {}
    resolved_abilities = {}
    transfers = []
    aliases = {}
    card_ids = {}

    for obj in objects:
        event = obj.get("greToClientEvent", {})

        for message in event.get("greToClientMessages", []):
            state = message.get("gameStateMessage", {})
            state_id = state.get("gameStateId", 0)

            # Remember card IDs and their Arena IDs
            for card in state.get("gameObjects", []):
                instance_id = card.get("instanceId")
                arena_id = card.get("grpId")

                if instance_id is not None and arena_id is not None:
                    card_ids[instance_id] = arena_id

            for annotation in state.get("annotations", []):
                types = get_annotation_type(annotation)
                details = get_details(annotation)

                if "AnnotationType_AbilityInstanceCreated" in types:
                    ability_id = annotation.get("affectedIds", [None])[0]
                    card_id = annotation.get("affectorId")
                    source_zone = details.get("source_zone")

                    if ability_id is not None:
                        abilities[ability_id] = {
                            "card_id": card_id,
                            "source_zone": source_zone
                        }

                elif "AnnotationType_UserActionTaken" in types:
                    ability_id = annotation.get("affectedIds", [None])[0]

                    if ability_id is not None:
                        actions[ability_id] = {
                            "state_id": state_id,
                            "ability_group": details.get("abilityGrpId")
                        }

                elif "AnnotationType_ResolutionComplete" in types:
                    ability_id = annotation.get("affectorId")

                    if ability_id is not None:
                        resolved_abilities[ability_id] = state_id

                elif "AnnotationType_ObjectIdChanged" in types:
                    old_id = details.get("orig_id")
                    new_id = details.get("new_id")

                    if old_id is not None and new_id is not None:
                        aliases[old_id] = new_id

                elif "AnnotationType_ZoneTransfer" in types:
                    transfers.append({
                        "state_id": state_id,
                        "instance_id": annotation.get("affectedIds", [None])[0],
                        "from_zone": details.get("zone_src"),
                        "to_zone": details.get("zone_dest"),
                        "category": details.get("category")
                    })

    def same_card(first_id, second_id):
        current_id = first_id

        while current_id in aliases:
            current_id = aliases[current_id]

        return current_id == second_id

    cycles = []

    for discard in transfers:
        if discard["category"] != "Discard":
            continue

        if discard["from_zone"] not in HAND_ZONES:
            continue

        if discard["to_zone"] not in GRAVEYARD_ZONES:
            continue

        for ability_id, ability in abilities.items():
            card_id = ability["card_id"]

            if ability["source_zone"] not in HAND_ZONES:
                continue

            if not same_card(card_id, discard["instance_id"]):
                continue

            if ability_id not in actions:
                continue

            if ability_id not in resolved_abilities:
                continue

            resolution_state = resolved_abilities[ability_id]

            drew_card = any(
                transfer["category"] == "Draw"
                and transfer["to_zone"] in HAND_ZONES
                and transfer["state_id"] >= resolution_state
                for transfer in transfers
            )

            if drew_card:
                arena_id = card_ids.get(card_id)
                card = (
                    find_card_by_arena_id(arena_id)
                    if arena_id is not None
                    else None
                )

                cycles.append({
                    "card": card["name"] if card else "Unknown card",
                    "state": discard["state_id"],
                    "ability_id": ability_id
                })

    print(f"\nCycling events found: {len(cycles)}\n")

    for cycle in cycles:
        print(
            f"State {cycle['state']} | "
            f"{cycle['card']} | "
            f"Cycling detected"
        )


if __name__ == "__main__":
    analyse_cycling("data/sample_match_2.log")