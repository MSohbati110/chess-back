////////// Client → Server //////////
// 1
{
  type = "GAME_MOVE",
  request_id = "uuid",
  payload = {
    "game_id": "game_123",
    "from": "e2",
    "to": "e4",
    "promotion": null | "q" | "r" | "n" | "b",
    "player": "white" | "black",
  }
}
// 2
{
  type = "GAME_JOIN",
  payload = {
    "game_id": "game_123",
  }
}
{
  type = "GAME_LEAVE",
  payload = {
    "game_id": "game_123",
  }
}

////////// Server → Client //////////
// 1
{
  type = "GAME_MOVE_RESULT",
  request_id = "uuid",
  timestamp = "...",
  payload = {
    "status": "success" | "error",
    "error": {
      "code": "INVALID_MOVE", // NOT_YOUR_TURN - GAME_NOT_FOUND - GAME_ALREADY_FINISHED - MOVE_OUT_OF_SYNC - UNAUTHORIZED - RATE_LIMITED - TIMEOUT
      "message": "Move is not legal",
      "category": "GAME", // AUTH - MATCHMAKING - SYSTEM - NETWORK - VALIDATION
      "severity": "WARN", // INFO - ERROR - CRITICAL
      "details": {},
    }
  }
}
{
  type = "GAME_MOVE_APPLIED",
  timestamp = "...",
  payload = {
    "version": 15,
    "game_id": "game_123",

    "board": {
      "from": "e2",
      "to": "e4",
      "promotion": null | "q" | "r" | "n" | "b",
      "fen": "updated_fen",
      "move_number": 12, // ply-based
      "turn": "white" | "black",
    },

    "clock": {
      "white": 300000,
      "black": 300000,
    },
  }
}
// 2
{
  type = "GAME_STATE",
  timestamp = "...",
  payload = {
    "version": 15,
    "game_id": "game_123",
    "status": "active" | "finished",

    "board": {
      "fen": "...",
      "pgn": "...", // derived
      "turn": "white" | "black",
      "move_number": 12, // ply-based
    },

    "players": {
      "white": {
        "id": "user_1",
        "username": "john_doe",
        "rating": 1500
      },
      "black": {
        "id": "user_2",
        "username": "john_doe",
        "rating": 1500
      },
    },

    "clocks": {
      "white": 300000,
      "black": 300000,
    },

    "moves": [
      {
        "from": "e2",
        "to": "e4",
        "promotion": null | "q" | "r" | "n" | "b",
        "player": "white",
        "time_spent": 3000
      }
    ],

    "rules": {
      "castling_rights": "KQkq",
      "en_passant": null | "e3",
      "halfmove_clock": 0, // 50-move rule draw
      "repetition_count": 2
    },

    "chat": {
      "messages": [],
      "last_sequence": 15
    },

    "result": null | "1-0" | "0-1" | "1/2-1/2",
    "reason": "checkmate" | "stalemate" | "3rep" | "clock",

    "meta": {
      "rated": true | false,
      "time_control": "5+0",
      "mode": "blitz",
    },
  }
}
// 3
{
  type = "GAME_FINISHED",
  timestamp = "...",
  payload = {
    "game_id": "game_123",
    "result": "1-0" | "0-1" | "1/2-1/2",
    "reason": "checkmate" | "stalemate" | "3rep" | "clock",
  }
}
{
  type = "GAME_SPECTATOR_COUNT_UPDATED",
  timestamp = "...",
  payload = {
    "game_id": "game_123",
    "count": 12,
  }
}
