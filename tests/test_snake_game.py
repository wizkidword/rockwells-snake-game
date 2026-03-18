import random

import pytest

from snake_game import SnakeEngine


def test_initial_state_is_valid():
    engine = SnakeEngine(30, 20, rng=random.Random(0))
    assert len(engine.snake) == 3
    assert engine.direction == "RIGHT"
    assert engine.score == 0
    assert engine.speed_ms == 150
    assert engine.food not in engine.snake


def test_step_moves_snake_without_growth_when_no_food():
    engine = SnakeEngine(30, 20, rng=random.Random(0))
    # Put food away from immediate path.
    engine.food = (0, 0)
    before = list(engine.snake)

    result = engine.step()

    assert not result.game_over
    assert not result.ate_food
    assert len(engine.snake) == len(before)
    assert engine.snake[-1] == (before[-1][0] + 1, before[-1][1])


def test_eating_food_increases_score_and_length_and_updates_food_and_speed():
    engine = SnakeEngine(30, 20, rng=random.Random(0))
    old_speed = engine.speed_ms
    next_head = (engine.snake[-1][0] + 1, engine.snake[-1][1])
    engine.food = next_head

    result = engine.step()

    assert result.ate_food
    assert not result.game_over
    assert len(engine.snake) == 4
    assert engine.score == 10
    assert engine.speed_ms == old_speed - 2
    assert engine.food not in engine.snake


def test_direction_reverse_is_ignored():
    engine = SnakeEngine(30, 20, rng=random.Random(0))
    engine.set_direction("LEFT")  # Opposite of RIGHT, should be ignored.
    engine.food = (0, 0)
    engine.step()

    assert engine.direction == "RIGHT"


def test_wall_collision_sets_game_over():
    engine = SnakeEngine(10, 8, rng=random.Random(0))
    # Move head to right wall and then one step past it.
    engine.snake = [(7, 4), (8, 4), (9, 4)]
    engine.direction = "RIGHT"
    engine.next_direction = "RIGHT"
    engine.food = (0, 0)

    result = engine.step()

    assert result.game_over
    assert engine.game_over


def test_self_collision_sets_game_over():
    engine = SnakeEngine(10, 10, rng=random.Random(0))
    # A shape where moving UP causes head collision with body.
    engine.snake = [(4, 5), (4, 4), (5, 4), (5, 5), (5, 6)]
    engine.direction = "RIGHT"
    engine.next_direction = "UP"
    engine.food = (0, 0)

    result = engine.step()

    assert result.game_over
    assert engine.game_over


def test_spawn_food_raises_if_board_full():
    engine = SnakeEngine(4, 4, rng=random.Random(0))
    engine.snake = [(x, y) for x in range(4) for y in range(4)]

    with pytest.raises(RuntimeError):
        engine.spawn_food()


def test_speed_floor_not_below_50():
    engine = SnakeEngine(30, 20, rng=random.Random(0))
    engine.speed_ms = 50
    next_head = (engine.snake[-1][0] + 1, engine.snake[-1][1])
    engine.food = next_head

    engine.step()

    assert engine.speed_ms == 50
