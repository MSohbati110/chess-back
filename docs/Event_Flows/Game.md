# Game Created
Match Found
- Game Service:
  - create game_id
  - initialize GameState (version = 1)
  - initialize clocks
  - store in Redis
  - emit GAME_STATE to both players

# Game State Sync (join - reconnect - spectator)
Client:
- ws: GAME_JOIN

Server:
- authenticate user
- load GameState from Redis
- ws: GAME_STATE (ONLY to requester)

# Move Played
Client (Player A):
- validate locally (optional UX)
- ws: GAME_MOVE (with request_id)

Server:
- validate:
  - game exists
  - player belongs to game
  - correct turn
  - game not finished
  - move is legal
  - version matches

IF FAIL:
  - ws: GAME_MOVE_RESULT (error)

IF SUCCESS:
  - apply move
  - increment version
  - server calculates time_spent
  - update:
    - FEN
    - clocks
    - move history
    - rules
  - persist in Redis
  - broadcast GAME_MOVE_APPLIED (to ALL: players + spectators)

# Game Ended
Game Engine detects end condition:
- update GameState:
  - status = finished
  - result
  - reason
  - broadcast GAME_FINISHED
  - send final GAME_STATE
  - triggers workers:
    - update ratings
    - generate PGN
    - persist to DB

# Game Leave
Client:
- ws: GAME_LEAVE

Server:
- unsubscribe client from game channel
- stop sending updates

IF player leaves (not spectator):
- start disconnect timer
- auto-resign after timeout

# Client Reconnect
Client reconnects:
- re-authenticate
- ws: GAME_JOIN

Server:
- fetch latest GameState
- send GAME_STATE

# Desync Recovery
Client detects:
- version mismatch OR invalid state

Client:
- ws: GAME_JOIN (or RESYNC event)

Server:
- sends GAME_STATE

# Join Spectator
Client:
- connect WS
- send GAME_JOIN (game_id)

Server:
- authenticate (optional for public games)
- load GameState

- determine role:
  IF user is player - role = player
  ELSE - role = spectator

- register connection:
  - add to game channel
  - add to spectator set (if spectator)

- send GAME_STATE (ONLY to this client)

- broadcast GAME_SPECTATOR_COUNT_UPDATED (to all clients)

- client subscribes to:
  - GAME_MOVE_APPLIED
  - GAME_FINISHED
  - (optional) CHAT

# Leave Spectator
Client:
- ws disconnect OR GAME_LEAVE

Server:
- remove connection from:
  - game channel
  - spectator set
- broadcast GAME_SPECTATOR_COUNT_UPDATED

