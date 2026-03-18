"""Snake game with Tkinter UI and testable game engine.

Original behavior preserved:
- Arrow-key controls
- Score +10 per food
- Speed increases (delay decreases) as score grows
- Wall and self collisions end the game
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple

try:
    import tkinter as tk
except ModuleNotFoundError:  # pragma: no cover - allows headless test environments
    tk = None  # type: ignore[assignment]

Direction = str
Point = Tuple[int, int]


@dataclass
class StepResult:
    game_over: bool
    ate_food: bool


class SnakeEngine:
    """Pure game logic, independent from UI for easy testing."""

    OPPOSITES = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

    def __init__(
        self,
        grid_cols: int,
        grid_rows: int,
        rng: Optional[random.Random] = None,
    ) -> None:
        if grid_cols <= 2 or grid_rows <= 2:
            raise ValueError("Grid too small for snake gameplay")
        self.grid_cols = grid_cols
        self.grid_rows = grid_rows
        self.rng = rng or random.Random()
        self.reset()

    def reset(self) -> None:
        mid_x = self.grid_cols // 2
        mid_y = self.grid_rows // 2
        self.snake: List[Point] = [(mid_x - 2, mid_y), (mid_x - 1, mid_y), (mid_x, mid_y)]
        self.direction: Direction = "RIGHT"
        self.next_direction: Direction = "RIGHT"
        self.score = 0
        self.speed_ms = 150
        self.game_over = False
        self.food = self.spawn_food()

    def spawn_food(self) -> Point:
        """Pick a random free tile. Raises if board is full."""
        occupied = set(self.snake)
        free_cells = [
            (x, y)
            for x in range(self.grid_cols)
            for y in range(self.grid_rows)
            if (x, y) not in occupied
        ]
        if not free_cells:
            raise RuntimeError("No space available for food")
        return self.rng.choice(free_cells)

    def set_direction(self, new_dir: Direction) -> None:
        if new_dir not in self.OPPOSITES:
            return
        if new_dir == self.OPPOSITES[self.direction]:
            return
        self.next_direction = new_dir

    def _next_head(self, direction: Direction) -> Point:
        head_x, head_y = self.snake[-1]
        if direction == "UP":
            return (head_x, head_y - 1)
        if direction == "DOWN":
            return (head_x, head_y + 1)
        if direction == "LEFT":
            return (head_x - 1, head_y)
        return (head_x + 1, head_y)

    def _is_wall_collision(self, point: Point) -> bool:
        x, y = point
        return x < 0 or x >= self.grid_cols or y < 0 or y >= self.grid_rows

    def step(self) -> StepResult:
        """Advance one frame."""
        if self.game_over:
            return StepResult(game_over=True, ate_food=False)

        # Apply buffered direction before movement (fixes one-frame lag bug).
        if self.next_direction != self.OPPOSITES[self.direction]:
            self.direction = self.next_direction

        new_head = self._next_head(self.direction)
        ate_food = new_head == self.food

        # If not eating, tail will move away, so exclude it from self-collision check.
        body_to_check: Sequence[Point] = self.snake if ate_food else self.snake[1:]

        if self._is_wall_collision(new_head) or new_head in body_to_check:
            self.game_over = True
            return StepResult(game_over=True, ate_food=False)

        self.snake.append(new_head)
        if not ate_food:
            self.snake.pop(0)
        else:
            self.score += 10
            if self.speed_ms > 50:
                self.speed_ms -= 2
            self.food = self.spawn_food()

        return StepResult(game_over=False, ate_food=ate_food)


class SnakeGame:
    def __init__(self, root: Any) -> None:
        if tk is None:
            raise RuntimeError("Tkinter is not available in this Python environment")
        self.root = root
        self.root.title("Snake Game - Master Dashboard Edition")

        self.width = 600
        self.height = 400
        self.tile_size = 20
        self.grid_rows = self.height // self.tile_size
        self.grid_cols = self.width // self.tile_size

        self.root.configure(bg="black")
        self.canvas = tk.Canvas(self.root, bg="black", width=self.width, height=self.height)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.score_label = tk.Label(
            self.root,
            text="Score: 0",
            bg="black",
            fg="green",
            font=("Arial", 14),
        )
        self.score_label.pack()

        self.overlay_frame: Optional[tk.Frame] = None
        self.loop_id: Optional[str] = None

        self.engine = SnakeEngine(self.grid_cols, self.grid_rows)

        self.root.bind("<Up>", lambda _e: self.engine.set_direction("UP"))
        self.root.bind("<Down>", lambda _e: self.engine.set_direction("DOWN"))
        self.root.bind("<Left>", lambda _e: self.engine.set_direction("LEFT"))
        self.root.bind("<Right>", lambda _e: self.engine.set_direction("RIGHT"))

        self.reset_game()

    def reset_game(self) -> None:
        if self.loop_id is not None:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None

        if self.overlay_frame is not None:
            self.overlay_frame.destroy()
            self.overlay_frame = None

        self.engine.reset()
        self.score_label.config(text="Score: 0")
        self.draw()
        self.schedule_next_frame()

    def schedule_next_frame(self) -> None:
        self.loop_id = self.root.after(self.engine.speed_ms, self.game_loop)

    def game_loop(self) -> None:
        result = self.engine.step()
        self.draw()
        self.score_label.config(text=f"Score: {self.engine.score}")

        if result.game_over:
            self.game_over_screen()
            return

        self.schedule_next_frame()

    def draw(self) -> None:
        self.canvas.delete("snake")
        self.canvas.delete("food")

        for x_cell, y_cell in self.engine.snake:
            x = x_cell * self.tile_size
            y = y_cell * self.tile_size
            self.canvas.create_rectangle(
                x,
                y,
                x + self.tile_size,
                y + self.tile_size,
                fill="lime",
                tags="snake",
            )

        fx, fy = self.engine.food
        food_x = fx * self.tile_size
        food_y = fy * self.tile_size
        self.canvas.create_oval(
            food_x + 2,
            food_y + 2,
            food_x + self.tile_size - 2,
            food_y + self.tile_size - 2,
            fill="red",
            tags="food",
        )

    def game_over_screen(self) -> None:
        self.canvas.delete("snake")
        self.canvas.delete("food")
        self.canvas.create_rectangle(0, 0, self.width, self.height, fill="black", tags="bg")

        self.overlay_frame = tk.Frame(self.root, bg="black")
        self.overlay_frame.place(relx=0.5, rely=0.5, anchor="center")

        title = tk.Label(
            self.overlay_frame,
            text="GAME OVER",
            font=("Arial", 30, "bold"),
            fg="red",
            bg="black",
        )
        score_label = tk.Label(
            self.overlay_frame,
            text=f"Final Score: {self.engine.score}",
            font=("Arial", 18),
            fg="lime",
            bg="black",
        )
        restart_btn = tk.Button(
            self.overlay_frame,
            text="Play Again (Click to Restart)",
            command=self.reset_game,
            bg="green",
            fg="white",
            font=("Arial", 12),
        )

        title.pack(pady=10)
        score_label.pack(pady=5)
        restart_btn.pack(pady=10)

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    if tk is None:
        raise RuntimeError("Tkinter is required to run the GUI game")
    root = tk.Tk()
    SnakeGame(root).run()
