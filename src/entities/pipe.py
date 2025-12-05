import random
from typing import List

from ..utils import GameConfig
from .entity import Entity


class Pipe(Entity):
    def __init__(self, *args, is_moving=False, move_range=50, move_speed=1, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.vel_x = -5
        self.is_moving = is_moving  # 是否是动态移动的水管
        self.move_range = move_range  # 上下移动的范围
        self.move_speed = move_speed  # 上下移动的速度
        self.base_y = self.y  # 初始y坐标，作为移动的基准
        self.move_direction = 1  # 移动方向，1为向下，-1为向上

    def update(self, score: int) -> None:
        # 根据分数调整水平移动速度
        base_speed = -5
        speed_increase = score // 10  # 每10分增加一次速度
        self.vel_x = base_speed - speed_increase * 0.5  # 线性增加难度
        
        # 动态水管的上下移动逻辑
        if self.is_moving and score > 50:
            self.y += self.move_direction * self.move_speed
            
            # 检查是否到达移动边界
            if self.y >= self.base_y + self.move_range:
                self.y = self.base_y + self.move_range
                self.move_direction = -1
            elif self.y <= self.base_y - self.move_range:
                self.y = self.base_y - self.move_range
                self.move_direction = 1

    def draw(self) -> None:
        self.x += self.vel_x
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
        self.spawn_initial_pipes()

    def tick(self, score: int) -> None:
        if self.can_spawn_pipes():
            self.spawn_new_pipes(score)
        self.remove_old_pipes()

        for up_pipe, low_pipe in zip(self.upper, self.lower):
            up_pipe.update(score)
            up_pipe.tick()
            low_pipe.update(score)
            low_pipe.tick()

    def stop(self) -> None:
        for pipe in self.upper + self.lower:
            pipe.vel_x = 0

    def can_spawn_pipes(self) -> bool:
        if not self.upper:
            return True
        last = self.upper[-1]
        return self.config.window.width - (last.x + last.w) > last.w * 2.5

    def spawn_new_pipes(self, score: int):
        # add new pipe when first pipe is about to touch left of screen
        # 分数超过50后，有50%的概率生成动态水管
        is_moving = score > 50 and random.random() > 0.5
        upper, lower = self.make_random_pipes(is_moving)
        self.upper.append(upper)
        self.lower.append(lower)

    def remove_old_pipes(self):
        # remove first pipe if its out of the screen
        for pipe in self.upper:
            if pipe.x < -pipe.w:
                self.upper.remove(pipe)

        for pipe in self.lower:
            if pipe.x < -pipe.w:
                self.lower.remove(pipe)

    def spawn_initial_pipes(self):
        # 初始水管不设置为动态，因为分数为0
        upper_1, lower_1 = self.make_random_pipes(is_moving=False)
        upper_1.x = self.config.window.width + upper_1.w * 3
        lower_1.x = self.config.window.width + upper_1.w * 3
        self.upper.append(upper_1)
        self.lower.append(lower_1)

        upper_2, lower_2 = self.make_random_pipes(is_moving=False)
        upper_2.x = upper_1.x + upper_1.w * 3.5
        lower_2.x = upper_1.x + upper_1.w * 3.5
        self.upper.append(upper_2)
        self.lower.append(lower_2)

    def make_random_pipes(self, is_moving=False):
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
            is_moving=is_moving,
        )

        lower_pipe = Pipe(
            self.config,
            self.config.images.pipe[1],
            pipe_x,
            gap_y + self.pipe_gap,
            is_moving=is_moving,
        )

        return upper_pipe, lower_pipe
