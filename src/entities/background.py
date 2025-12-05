import pygame
from ..utils import GameConfig
from .entity import Entity


class Background(Entity):
    def __init__(self, config: GameConfig, score=None) -> None:
        super().__init__(
            config,
            config.images.background,
            0,
            0,
            config.window.width,
            config.window.height,
        )
        self.score = score
        self.current_bg_index = 0  # 0 表示白天背景，1 表示夜晚背景
        self.next_bg_index = 1
        self.transition_progress = 0  # 0 表示完全显示当前背景，1 表示完全显示下一个背景
        self.transition_speed = 0.02
        self.is_transitioning = False

        # 加载所有背景图片
        from ..utils.constants import BACKGROUNDS
        self.backgrounds = []
        for bg_path in BACKGROUNDS:
            self.backgrounds.append(pygame.image.load(bg_path).convert())

    def update_background(self) -> None:
        # 每过20分，切换背景
        if self.score and self.score.score % 20 == 0 and self.score.score > 0:
            if not self.is_transitioning:
                self.next_bg_index = (self.current_bg_index + 1) % len(self.backgrounds)
                self.is_transitioning = True

        # 处理背景过渡
        if self.is_transitioning:
            self.transition_progress += self.transition_speed
            if self.transition_progress >= 1:
                self.transition_progress = 0
                self.current_bg_index = self.next_bg_index
                self.is_transitioning = False
                # 更新当前背景图片
                self.image = self.backgrounds[self.current_bg_index]

    def draw(self) -> None:
        self.update_background()
        if self.is_transitioning:
            # 绘制过渡效果
            current_bg = self.backgrounds[self.current_bg_index]
            next_bg = self.backgrounds[self.next_bg_index]
            self.config.screen.blit(current_bg, (0, 0))
            # 设置透明度
            next_bg.set_alpha(int(self.transition_progress * 255))
            self.config.screen.blit(next_bg, (0, 0))
            # 恢复透明度
            next_bg.set_alpha(255)
        else:
            super().draw()
