from ..utils import GameConfig
from .entity import Entity


class Floor(Entity):
    def __init__(self, config: GameConfig) -> None:
        super().__init__(config, config.images.base, 0, config.window.vh)
        self.base_vel_x = 4
        self.vel_x = self.base_vel_x
        self.x_extra = self.w - config.window.w
        self.score = 0

    def set_score(self, score: int) -> None:
        self.score = score
        # Update floor speed based on score (linear increase)
        speed_increase = self.score * 0.1  # Increase speed by 0.1 per point
        new_vel_x = self.base_vel_x + speed_increase
        # Cap the speed at 10 to prevent it from becoming too fast
        new_vel_x = min(new_vel_x, 10)
        self.vel_x = new_vel_x

    def stop(self) -> None:
        self.vel_x = 0

    def draw(self) -> None:
        self.x = -((-self.x + self.vel_x) % self.x_extra)
        super().draw()
