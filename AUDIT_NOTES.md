# Audit Notes - snake_game.py

## Key issues found in original script

1. **Direction update bug (one-frame lag):**
   - New head position was computed using old direction before applying buffered direction.
   - This made controls feel delayed and could cause incorrect movement.

2. **Snake never removed tail on normal movement:**
   - `update_snake_body()` always appended a new head but never popped tail unless implied elsewhere.
   - Result: snake grew every frame, breaking core gameplay.

3. **Self-collision logic unreliable:**
   - Collision checked against `self.snake[:-2]` with comments that did not match actual movement semantics.

4. **UI element leaks on restart/game over:**
   - New score label and game-over widgets were created each reset/game-over call without cleanup.

5. **Food drawing accumulated:**
   - Canvas deleted `snake` each frame but did not clear old `food` tag before redrawing.

6. **Double-reset startup behavior:**
   - `__init__()` called `reset_game()`, and `run()` called `reset_game()` again.

## Fixes applied

- Introduced `SnakeEngine` class for deterministic, testable game logic.
- Applied direction buffer **before** calculating next head.
- Correct growth behavior: pop tail unless food is eaten.
- Correct collision checks:
  - wall bounds
  - self collision with tail-aware handling
- Unified and cleaned UI lifecycle:
  - one persistent score label
  - cancellable loop timer
  - removable overlay frame on reset
- Cleared both `snake` and `food` tags each draw.
- Simplified run flow: reset once, then enter main loop.

## Behavior intentionally preserved

- Arrow key controls
- +10 score per food
- Speed increase over time (delay decreases down to 50ms floor)
- Wall/self collision causes game over
