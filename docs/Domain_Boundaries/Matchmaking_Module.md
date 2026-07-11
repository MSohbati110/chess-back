# Matchmaking Module
Responsibilities
- Queue management (Redis)
- Matching players
- Matching strategy (rating proximity, wait-time expansion)
- Creating matches (trigger game creation)

Does NOT
- Know chess rules
- Modify game state
- Calculate ratings
- Handle WebSocket messaging directly
- Persist finished games

Matchmaking = pairing engine
