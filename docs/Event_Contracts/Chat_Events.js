////////// moderation / limits //////////
////////// Client → Server //////////
// 1
{
  type = "CHAT_SEND",
  request_id = "uuid",
  payload = {
    "game_id": "game_123",
    "message": "gg"
  }
}

////////// Server → Client //////////
// 1
{
  type = "CHAT_SEND_RESULT",
  request_id = "uuid",
  timestamp = "...",
  payload = {
    "status": "success" | "error",
    "error": {
      "code": "RATE_LIMITED",
      "message": "You are sending messages too fast",
      "category": "CHAT",
      "severity": "WARN",
      "details": {},
    }
  }
}
// 2
{
  type = "CHAT_MESSAGE",
  timestamp = "...",
  payload = {
    "game_id": "game_123",
    "user": {
      "id": "user_1",
      "username": "john_doe",
    },
    "message": "gg",
    "message_id": "msg_123",
    "sequence": 12,
  }
}
