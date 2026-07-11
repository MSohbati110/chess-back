# Service Layer
Responsibilities
- Coordinate modules
- Implement use-cases

Does NOT
- Contain core domain logic
- Replace modules
- Store data directly

Service = conductor, not musician

Example
make_move():
  → Game.validate_move()
  → Game.apply_move()
  → publish event