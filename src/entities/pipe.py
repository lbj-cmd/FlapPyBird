import random
from typing import List

from ..utils import GameConfig
from .entity import Entity


class Pipe(Entity):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.vel_x = -5
        self.vel_y = 0
        self.is_moving = False
        self.min_y = 0
        self.max_y = self.config.window.viewport_height - self.h
        self.direction = 1  # 1 for moving down, -1 for moving up

    def set_moving(self, is_moving: bool) -> None:
        self.is_moving = is_moving
        if is_moving:
            self.vel_y = 1  # Vertical movement speed
        else:
            self.vel_y = 0

    def update(self) -> None:
        self.x += self.vel_x
        if self.is_moving:
            self.y += self.vel_y * self.direction
            # Reverse direction when hitting boundaries
            if self.y <= self.min_y or self.y >= self.max_y:
                self.direction *= -1

    def draw(self) -> None:
        self.update()
        super().draw()


class Pipes(Entity):
    upper: List[Pipe]
    lower: List[Pipe]

    def __init__(self, config: GameConfig) -> None:
        super().__init__(config)
        self.pipe_gap = 120
        self.top = 0
        self.bottom = self.config.window.viewport_height
        self.upper = []
        self.lower = []
        self.score = 0
        self.base_vel_x = -5
        self.spawn_initial_pipes()

    def set_score(self, score: int) -> None:
        self.score = score
        # Update pipe speed based on score (linear increase)
        speed_increase = self.score * 0.1  # Increase speed by 0.1 per point
        new_vel_x = self.base_vel_x - speed_increase
        # Cap the speed at -10 to prevent it from becoming too fast
        new_vel_x = max(new_vel_x, -10)
        for pipe in self.upper + self.lower:
            pipe.vel_x = new_vel_x

    def tick(self) -> None:
        if self.can_spawn_pipes():
            self.spawn_new_pipes()
        self.remove_old_pipes()

        for up_pipe, low_pipe in zip(self.upper, self.lower):
            up_pipe.tick()
            low_pipe.tick()

    def stop(self) -> None:
        for pipe in self.upper + self.lower:
            pipe.vel_x = 0

    def can_spawn_pipes(self) -> bool:
        if not self.upper:
            return True
        last = self.upper[-1]
        return self.config.window.width - (last.x + last.w) > last.w * 2.5

    def spawn_new_pipes(self):
        # add new pipe when first pipe is about to touch left of screen
        upper, lower = self.make_random_pipes()
        # Set pipes to move vertically if score is above 50
        if self.score > 50:
            upper.set_moving(True)
            lower.set_moving(True)
        self.upper.append(upper)
        self.lower.append(lower)

    def remove_old_pipes(self):
        # remove first pipe if its out of the screen
        self.upper = [pipe for pipe in self.upper if pipe.x >= -pipe.w]
        self.lower = [pipe for pipe in self.lower if pipe.x >= -pipe.w]

    def spawn_initial_pipes(self):
        upper_1, lower_1 = self.make_random_pipes()
        upper_1.x = self.config.window.width + upper_1.w * 3
        lower_1.x = self.config.window.width + upper_1.w * 3
        self.upper.append(upper_1)
        self.lower.append(lower_1)

        upper_2, lower_2 = self.make_random_pipes()
        upper_2.x = upper_1.x + upper_1.w * 3.5
        lower_2.x = upper_1.x + upper_1.w * 3.5
        self.upper.append(upper_2)
        self.lower.append(lower_2)

    def make_random_pipes(self):
        """returns a randomly generated pipe"""
        # y of gap between upper and lower pipe
        base_y = self.config.window.viewport_height

        gap_y = random.randrange(0, int(base_y * 0.6 - self.pipe_gap))
        gap_y += int(base_y * 0.2)
        pipe_height = self.config.images.pipe[0].get_height()
        pipe_x = self.config.window.width + 10

        upper_pipe = Pipe(
            self.config,
            self.config.images.pipe[0],
            pipe_x,
            gap_y - pipe_height,
        )

        lower_pipe = Pipe(
            self.config,
            self.config.images.pipe[1],
            pipe_x,
            gap_y + self.pipe_gap,
        )

        # Set initial speed based on current score
        speed_increase = self.score * 0.1
        new_vel_x = self.base_vel_x - speed_increase
        new_vel_x = max(new_vel_x, -10)
        upper_pipe.vel_x = new_vel_x
        lower_pipe.vel_x = new_vel_x

        return upper_pipe, lower_pipe
