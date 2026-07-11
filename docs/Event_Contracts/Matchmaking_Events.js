////////// Race condition: LEAVE vs FOUND //////////
////////// Client → Server //////////
// 1
{
  type = "MATCHMAKING_JOIN",
  request_id = "uuid",
  payload = {
    "rated": true | false,
    "time_control": "5+0",
    "mode": "blitz",
  }
}
// 2
{
  type = "MATCHMAKING_LEAVE",
  request_id = "uuid",
  payload = {
    "queue_id": "q_abc123",
  }
}

////////// Server → Client //////////
// 1
{
  type = "MATCHMAKING_SEARCHING",
  request_id = "uuid",
  timestamp = "...",
  payload = {
    "queue_id": "q_abc123",
  }
}
{
  type = "MATCHMAKING_ERROR",
  request_id = "uuid",
  timestamp = "...",
  payload = {
    "error": {
      "code": "ALREADY_IN_QUEUE",
      "message": "You are already searching",
      "category": "MATCHMAKING",
      "severity": "WARN",
      "details": {},
    }
  }
}
// 2
{
  type = "MATCHMAKING_CANCELLED",
  request_id = "uuid",
  timestamp = "...",
  payload = {
    "queue_id": "q_abc123",
  }
}
// 3
{
  type = "MATCHMAKING_FOUND",
  timestamp = "...",
  payload = {
    "queue_id": "q_abc123",
    "game_id": "game_123",
    "opponent": {
      "id": "user_2",
      "username": "john_doe",
      "rating": 1500
    },
    "color": "white" | "black",
    "rated": true | false,
    "time_control": "5+0",
    "mode": "blitz",
  }
}
