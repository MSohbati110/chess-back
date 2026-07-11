# Send Message
Client:
- ws: CHAT_SEND (request_id, message)

Server:
- validate:
  - user in game
  - message length
  - rate limit
  - moderation (optional sync/async)

IF FAIL:
  - CHAT_SEND_RESULT (error)

IF SUCCESS:
  - generate:
    message_id
    sequence (atomic increment)
  - persist (Redis / DB / stream)
  - emit CHAT_SEND_RESULT (success)
  - broadcast CHAT_MESSAGE (to all clients)

# Chat History Sync
Client:
- after GAME_JOIN
- request chat history (bundled in GAME_STATE)
