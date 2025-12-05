from ..utils import GameConfig
from .entity import Entity


class Floor(Entity):
    def __init__(self, config: GameConfig) -> None:
        super().__init__(config, config.images.base, 0, config.window.vh)
        self.base_vel_x = 4  # 基础速度
        self.vel_x = self.base_vel_x
        self.x_extra = self.w - config.window.w

    def update(self, score: int) -> None:
        # 根据分数调整移动速度
        speed_increase = score // 10  # 每10分增加一次速度
        self.vel_x = self.base_vel_x + speed_increase * 0.5  # 线性增加难度

    def stop(self) -> None:
        self.vel_x = 0

    def draw(self) -> None:
        self.x = -((-self.x + self.vel_x) % self.x_extra)
        super().draw()
