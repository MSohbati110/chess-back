# Game Module
Responsibilities
- Chess rules & validation
- Game state management (FEN, moves, turns)
- Move application
- Game lifecycle (start, in-progress, finished)
- Detect checkmate/stalemate/draw conditions
- Maintain move history (in-memory / Redis phase)

Does NOT
- Know anything about users (only player IDs)
- Handle matchmaking
- Handle ratings
- Persist to DB (only works with repository interface)
- Handle WebSocket communication
- Handle authentication

Game = pure chess + state machine
