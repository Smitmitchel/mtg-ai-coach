# MTG AI Coach — System Architecture

## 1. Project Vision

Build an AI-powered Magic: The Gathering coach that analyses completed MTG Arena matches, reconstructs game states, evaluates player decisions, and explains better plays.

The initial version focuses on offline, post-game analysis.

## 2. High-Level Architecture

The system follows this pipeline:

**MTG Arena → Log Parser → Game State Engine → Decision Engine → AI Coach → User Interface**

### Component 1: Arena Log
- Input: MTG Arena Player.log
- Contains JSON-formatted messages.
- Records gameplay events, game-state updates, card identifiers, player actions and technical client information.

### Component 2: Log Parser
- Reads and interprets Arena log messages.
- Extracts relevant gameplay events.
- Identifies cards, players, actions and zone changes.
- Converts raw log data into structured information.

### Component 3: Card Database
- Maps Arena card identifiers (GrpId) to card information.
- Stores card names, mana costs, types, abilities and other properties.
- Potential data sources: Arena's local SQLite database and Scryfall.

### Component 4: Game State Engine
- Reconstructs the match as it develops.
- Tracks players, life totals, hands, battlefield, graveyards, libraries, turns and phases.
- Maintains a representation of the game at each decision point.

### Component 5: Decision Engine
- Evaluates possible player actions.
- Calculates damage, combat outcomes and other game consequences.
- Eventually evaluates more complex strategic decisions.
- Uses deterministic logic for rules and calculations.

### Component 6: AI Coach
- Explains decisions in natural language.
- Identifies mistakes and alternative plays.
- Uses an LLM to communicate insights from the Decision Engine.

### Component 7: User Interface
- Displays match replays and game states.
- Shows recommendations and explanations.
- Eventually supports match history and player improvement tracking.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| Data format | JSON |
| Card database | SQLite / Scryfall |
| Backend API | FastAPI |
| Decision engine | Python |
| AI layer | LLM API |
| Frontend | React |
| Version control | Git / GitHub |
| Deployment | Docker / Cloud |

## 4. Development Roadmap

### Phase 1 — Data Extraction
- Understand Arena's log format.
- Parse JSON messages.
- Identify important gameplay events.
- Map card identifiers to card information.

### Phase 2 — Game State Reconstruction
- Reconstruct complete matches.
- Track game state across turns.
- Validate reconstructed states against Arena logs.

### Phase 3 — Decision Engine
- Implement basic game rules.
- Evaluate attack and block decisions.
- Calculate combat outcomes.
- Expand into strategic decision-making.

### Phase 4 — AI Coach
- Integrate an LLM.
- Generate explanations and recommendations.
- Analyse mistakes and missed opportunities.

### Phase 5 — Application
- Build a web interface.
- Display match replays and analysis.
- Save and compare matches.

### Phase 6 — Advanced Features
- Draft analysis.
- Format-specific strategy.
- Meta analysis.
- Live game assistance, subject to technical feasibility.

## 5. Core Design Principles

1. Keep log parsing independent from card data sources.
2. Keep game rules and calculations separate from the LLM.
3. Build modular components that can be tested independently.
4. Start simple and expand incrementally.
5. Validate game-state reconstruction before trusting strategic recommendations.

## 6. Current Project Status

**In progress:** Log investigation, card database exploration, event classification and parser development.

The immediate objective is to understand and reliably extract gameplay information from Arena logs before building the game-state engine.