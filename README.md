# Snake Game (Audited)

Audited and improved version of `snake_game.py`.

## Run

```bash
python3 snake_game.py
```

## Test

```bash
pytest -q
```

## What changed

- Split logic into a testable `SnakeEngine` and Tkinter UI wrapper.
- Fixed movement/collision/growth bugs.
- Added automated pytest coverage for core game rules.

## Controls

- Arrow keys to move
- Click **Play Again** after game over to restart
