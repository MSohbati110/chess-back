# User Online
Client:
- open WebSocket (auth token)

Server:
- authenticate
- generate connection_id

- store:
  presence:user:{user_id} - set(connection_id)
  connection:{connection_id} - user_id (TTL)

- IF this is first connection:
  status changes: OFFLINE - ONLINE

- emit PRESENCE_UPDATED (user becomes online)

# User Offline
Client:
- WS disconnect OR timeout

Server:
- remove connection_id from:
  presence:user:{user_id}

- IF no more connections:
  status changes: ONLINE - OFFLINE

- emit PRESENCE_UPDATED (offline)
