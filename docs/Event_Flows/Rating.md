# Rating Updated
Worker:
- consume GAME_FINISHED

- check idempotency:
  IF rating already processed for game_id: skip

- fetch:
  - players
  - current ratings
  - game result
  - game metadata (rated, mode, time_control)

- validate:
  - game is rated
  - game is valid (not aborted, not too short, etc.)

IF NOT VALID:
  - mark as skipped
  - exit

- calculate rating delta using ELO (or Glicko later)

- produce:
  - new_rating_white
  - new_rating_black
  - delta_white
  - delta_black

# Rating History Updated
After rating update:
- append to rating_history table:
  - user_id,
  - game_id,
  - rating_before,
  - rating_after,
  - delta,
  - timestamp,
  - mode,
  - time_control
