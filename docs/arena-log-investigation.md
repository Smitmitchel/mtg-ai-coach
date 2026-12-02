# MTG Arena Log Investigation
**Project:** MTG AI Coach  
**Status:** Ongoing  
**Purpose:** Document how MTG Arena records matches, events, card movements and game-state changes.

---

## 1. Objective

Understand the structure of MTG Arena log files so we can build a generic interpreter that:

1. Accepts a newly uploaded Arena log.
2. Extracts all relevant game events.
3. Reconstructs the match chronologically.
4. Presents a readable summary of what happened.

The objective is to build a reusable system, not individual scripts for every card or event.

## 2. Log Structure — Findings

### Main event structure

We have identified several important elements:

| Element | Purpose |
|---|---|
| `greToClientEvent` | Contains events sent from the game server to the client |
| `greToClientMessages` | Contains individual game messages |
| `gameStateMessage` | Contains game-state updates |
| `gameStateId` | Identifies a particular game-state update |
| `gameObjects` | Contains information about cards and other game objects |
| `annotations` | Describes actions and changes occurring in the game |

### Game-state types

Two types have been identified:

- `GameStateType_Full`: A complete game-state snapshot.
- `GameStateType_Diff`: A partial update to the previous state.

**Implication:** We need to reconstruct the match by taking a full snapshot and applying subsequent updates in sequence.

## 3. Card Identification

Two important identifiers have been found:

| Field | Meaning |
|---|---|
| `instanceId` | Identifies a specific card instance during a match |
| `grpId` | Identifies the card through its Arena card identifier |

We confirmed that `grpId` can be used to look up cards through the Scryfall Arena ID endpoint.

Example:

- Card: Nighthowl Pursuer
- Arena ID: `103454`

### Object ID changes

Arena can change a card's `instanceId` during game actions.

We observed an `ObjectIdChanged` annotation containing:

- `orig_id`
- `new_id`

This means we cannot assume that one card always retains the same instance ID throughout a match.

**Implementation requirement:** Maintain an identity mapping when reconstructing card histories.

## 4. Zones

We identified the following zone IDs:

| Zone ID | Zone |
|---:|---|
| 27 | Stack |
| 28 | Battlefield |
| 29 | Exile |
| 30 | Limbo |
| 31 | Player 1 Hand |
| 32 | Player 1 Library |
| 33 | Player 1 Graveyard |
| 35 | Player 2 Hand |
| 36 | Player 2 Library |
| 37 | Player 2 Graveyard |

These mappings were observed in our sample logs. We should validate them against additional matches before treating them as universally complete.

## 5. Card Movement Events

We have identified the following `ZoneTransfer` categories:

| Category | Observed meaning |
|---|---|
| `PlayLand` | Land moves from hand to battlefield |
| `CastSpell` | Card moves from hand to stack |
| `Resolve` | Card moves from stack after successful resolution |
| `Countered` | Spell moves from stack to graveyard after being countered |
| `Draw` | Card moves from library to hand |
| `Discard` | Card moves from hand to graveyard |
| `Sacrifice` | Permanent moves from battlefield to graveyard |

Important distinction:

A spell being countered is not the same as a spell resolving. We observed both behaviours in our sample data.

## 6. Spell Resolution

We identified two additional annotations:

- `ResolutionStart`
- `ResolutionComplete`

These indicate the beginning and completion of an ability or spell resolution process.

We observed a successful permanent spell moving from Stack to Battlefield with the `Resolve` category.

We also observed a countered spell moving from Stack to Graveyard with the `Countered` category.

**Important:** We should distinguish the resolution process from the card's eventual destination.

## 7. Activated Abilities and Cycling

We investigated an opponent cycling Waxen Shapethief.

The relevant sequence was:

**Game State 89**
1. An `AbilityInstanceCreated` annotation linked ability instance `294` to card instance `225`.
2. The ability was associated with a card in the opponent's hand.
3. A `UserActionTaken` annotation referenced ability instance `294`.
4. The card's object ID changed from `225` to `297`.
5. The card moved from Hand to Graveyard with category `Discard`.

**Game State 91**
1. The ability began and completed resolution.
2. A card moved from Library to Hand with category `Draw`.

This allowed us to identify cycling from the sequence of events rather than relying on a literal cycling label.

**Important finding:** Some game actions must be interpreted by connecting multiple annotations across game states.

## 8. Tools and Data Sources

### Scryfall API

We successfully queried:

`https://api.scryfall.com/cards/arena/{arena_id}`

This allows us to enrich Arena logs with card information.

We have also tested the Scryfall search endpoint.

### Local card database

We downloaded a Foundations card dataset containing 771 card records.

Current files include:

- `data/foundations_cards.json`
- `card_database.py`

The database should eventually support multiple sets and be independent of the log parser.

## 9. Current Python Components

| File | Responsibility |
|---|---|
| `match_parser.py` | Reads logs and extracts JSON objects, card movements and card IDs |
| `card_database.py` | Loads local card data and looks up cards through Scryfall |
| `event_classifier.py` | Initial experiment identifying cycling events |
| `main.py` | Interactive local card search |

These are early components and will be reorganised as the interpreter develops.

## 10. Confirmed vs. Open Questions

### Confirmed findings

- Arena logs contain structured JSON data.
- Game states can be full snapshots or partial updates.
- Cards have instance IDs and Arena card IDs.
- Instance IDs can change.
- Annotations describe card movements and game actions.
- Card movements can be used to identify many important game events.
- Cycling can be inferred by connecting ability activation, discard, resolution and draw events.

### Still to investigate

- How to reconstruct the complete battlefield at every point.
- How to track player life totals and changes.
- How to identify attackers and blockers.
- How to identify combat damage.
- How to track mana production and payment.
- How to interpret tokens and generated objects.
- How to identify mulligans and opening hands.
- How to reliably identify player actions and turn boundaries.
- How to reconstruct the final board state.
- How to handle missing or incomplete information.

## 11. Architecture Target

The intended processing pipeline is:

Arena log → JSON extraction → Event extraction → Game-state reconstruction → Match interpretation → Human-readable report.

The event extractor should be generic. We should avoid writing a separate parser for every card or game interaction.

## 12. Development Principle

We investigate individual examples to understand how Arena represents events.

We then implement reusable logic that works across many matches.

The ultimate test is whether we can upload a completely new Arena log and accurately explain what happened without manually inspecting that match.

---

**Document maintenance:** Add new findings as we discover them. Mark observations as confirmed only after testing them against sufficient log evidence. Keep unresolved questions visible rather than making assumptions.