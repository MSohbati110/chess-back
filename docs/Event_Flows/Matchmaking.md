# Join Queue
Client:
- ws: MATCHMAKING_JOIN (request_id)

Server:
- validate:
  - user not already in queue
  - user not in active game
  - valid params

IF FAIL:
  - ws: MATCHMAKING_ERROR

IF SUCCESS:
  - generate queue_id
  - store in Redis:
    queue:{pool} - add user
    user:{id} - queue_id
  - emit MATCHMAKING_SEARCHING (request_id, queue_id)

# Match Found
Matchmaking Service:
- selects 2 users from queue

FOR EACH user:
  - check user.queue_id is still active

IF either user is gone:
  - abort match
  - retry matching

IF both valid:
  - create game_id
  - remove both from queue
  - mark queue_id as resolved (FOUND)
  - emit to both users MATCHMAKING_FOUND

# Leave Queue
Client:
- ws: MATCHMAKING_LEAVE (queue_id, request_id)

Server:
IF queue_id != active_queue_id:
  - ignore OR return error

- mark queue_id as cancelled
- remove from Redis queue
- emit MATCHMAKING_CANCELLED (request_id, queue_id)

# Queue Expiration
Server:
- if user waits too long:
  - auto cancel queue
  - emit MATCHMAKING_CANCELLED (reason: TIMEOUT)

# Client Disconnect
Client disconnects (WS drop)

Server:
- detect disconnect

- IF user in queue:
  - mark queue_id as cancelled
  - remove from Redis queue
