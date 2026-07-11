# Rating Module
Responsibilities
- Rating calculation (ELO / later Glicko)
- Updating ratings after game ends
- Maintaining rating history
- Handling edge cases (draw, new player)

Does NOT
- Know game rules
- Know matchmaking queue
- Trigger game creation
- Handle WebSocket events
- Decide game outcomes

Rating = mathematical processor
