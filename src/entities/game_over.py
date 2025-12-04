from ..utils import GameConfig
import pygame
from .entity import Entity


class GameOver(Entity):
    def __init__(self, config: GameConfig) -> None:
        super().__init__(
            config=config,
            image=config.images.game_over,
            x=(config.window.width - config.images.game_over.get_width()) // 2,
            y=int(config.window.height * 0.2),
        )
        
        # 初始化回放按钮
        self.font = pygame.font.Font(None, 30)
        self.replay_button_text = self.font.render("观看回放", True, (255, 255, 255))
        self.replay_button_rect = self.replay_button_text.get_rect()
        self.replay_button_rect.center = (
            config.window.width // 2,
            int(config.window.height * 0.5)
        )
        
        # 按钮背景
        self.replay_button_bg = pygame.Surface((self.replay_button_rect.width + 20, self.replay_button_rect.height + 10))
        self.replay_button_bg.fill((0, 100, 0))
        self.replay_button_bg_rect = self.replay_button_bg.get_rect()
        self.replay_button_bg_rect.center = self.replay_button_rect.center
    
    def tick(self) -> None:
        super().tick()
        
        # 绘制回放按钮
        self.config.screen.blit(self.replay_button_bg, self.replay_button_bg_rect)
        self.config.screen.blit(self.replay_button_text, self.replay_button_rect)
    
    def is_replay_button_clicked(self, event) -> bool:
        """检查回放按钮是否被点击"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            return self.replay_button_rect.collidepoint(mouse_pos)
        
        # 支持键盘操作，按R键也可以开始回放
        if event.type == pygame.KEYDOWN:
            return event.key == pygame.K_r
        
        return False
