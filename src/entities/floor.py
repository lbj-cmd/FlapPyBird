from ..utils import GameConfig
from .entity import Entity


class Floor(Entity):
    def __init__(self, config: GameConfig, score=None) -> None:
        super().__init__(config, config.images.base, 0, config.window.vh)
        self.base_vel_x = 4
        self.vel_x = self.base_vel_x
        self.x_extra = self.w - config.window.w
        self.score = score

    def update_velocity(self) -> None:
        # 随着分数增加，线性提高vel_x
        if self.score:
            self.vel_x = self.base_vel_x + self.score.score * 0.1

    def stop(self) -> None:
        self.vel_x = 0

    def draw(self) -> None:
        self.update_velocity()
        self.x = -((-self.x + self.vel_x) % self.x_extra)
        super().draw()
