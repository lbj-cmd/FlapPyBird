import pygame
from ..utils import GameConfig
from .entity import Entity


class Background(Entity):
    def __init__(self, config: GameConfig) -> None:
        super().__init__(
            config,
            config.images.background,
            0,
            0,
            config.window.width,
            config.window.height,
        )
        self.current_background = 0  # 0为白天，1为黑夜
        self.transition_progress = 0.0  # 过渡进度，0.0到1.0
        self.is_transitioning = False  # 是否正在过渡
        self.transition_speed = 0.02  # 过渡速度
        
        # 加载所有背景图片
        from ..utils.constants import BACKGROUNDS
        self.backgrounds = [
            pygame.image.load(BACKGROUNDS[0]).convert(),
            pygame.image.load(BACKGROUNDS[1]).convert()
        ]
        
        # 调整背景图片大小
        self.backgrounds = [
            pygame.transform.scale(bg, (config.window.width, config.window.height))
            for bg in self.backgrounds
        ]

    def update(self, score: int) -> None:
        # 每20分触发一次昼夜交替
        if score > 0 and score % 20 == 0 and not self.is_transitioning:
            self.is_transitioning = True
            self.transition_progress = 0.0
            self.current_background = (self.current_background + 1) % 2
        
        # 处理过渡效果
        if self.is_transitioning:
            self.transition_progress += self.transition_speed
            
            if self.transition_progress >= 1.0:
                self.transition_progress = 0.0
                self.is_transitioning = False
                # 更新当前背景图片
                self.image = self.backgrounds[self.current_background]

    def draw(self) -> None:
        # 清除屏幕，避免重影
        self.config.screen.fill((0, 0, 0))
        
        if self.is_transitioning:
            # 绘制过渡效果
            prev_background = (self.current_background - 1) % 2
            self.config.screen.blit(self.backgrounds[prev_background], (0, 0))
            
            # 创建半透明表面
            overlay = self.backgrounds[self.current_background].copy()
            overlay.set_alpha(int(self.transition_progress * 255))
            self.config.screen.blit(overlay, (0, 0))
        else:
            # 正常绘制背景
            super().draw()
