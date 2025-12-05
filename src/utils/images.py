from typing import List, Tuple

import pygame

from .constants import BACKGROUNDS, PIPES, PLAYERS
from .save_manager import SaveManager


class Images:
    numbers: List[pygame.Surface]
    game_over: pygame.Surface
    welcome_message: pygame.Surface
    base: pygame.Surface
    background: pygame.Surface
    player: Tuple[pygame.Surface]
    pipe: Tuple[pygame.Surface]
    new_best: pygame.Surface

    def __init__(self, save_manager: SaveManager) -> None:
        self.save_manager = save_manager
        self.numbers = list(
            (
                pygame.image.load(f"assets/sprites/{num}.png").convert_alpha()
                for num in range(10)
            )
        )

        # game over sprite
        self.game_over = pygame.image.load(
            "assets/sprites/gameover.png"
        ).convert_alpha()
        # welcome_message sprite for welcome screen
        self.welcome_message = pygame.image.load(
            "assets/sprites/message.png"
        ).convert_alpha()
        # base (ground) sprite
        self.base = pygame.image.load("assets/sprites/base.png").convert_alpha()
        # new best sprite (we'll create a simple text sprite since it's not in assets)
        self.new_best = self.create_new_best_text()
        # load initial images based on save data
        self.load_images()

    def create_new_best_text(self):
        """创建"New Best"特效文字"""
        font = pygame.font.Font(None, 48)
        text = font.render("NEW BEST!", True, (255, 215, 0))  # 金色文字
        # 添加阴影效果
        shadow = font.render("NEW BEST!", True, (0, 0, 0))
        # 创建一个包含文字和阴影的表面
        surface = pygame.Surface((text.get_width() + 4, text.get_height() + 4), pygame.SRCALPHA)
        surface.blit(shadow, (2, 2))
        surface.blit(text, (0, 0))
        return surface

    def load_images(self):
        """根据存档数据加载图像"""
        # 加载玩家皮肤
        skin_map = {
            "red_bird": 0,
            "blue_bird": 1,
            "yellow_bird": 2
        }
        current_skin = self.save_manager.get_current_skin()
        skin_index = skin_map.get(current_skin, 0)
        self.player = (
            pygame.image.load(PLAYERS[skin_index][0]).convert_alpha(),
            pygame.image.load(PLAYERS[skin_index][1]).convert_alpha(),
            pygame.image.load(PLAYERS[skin_index][2]).convert_alpha(),
        )

        # 加载背景
        background_map = {
            "day": 0,
            "night": 1
        }
        current_background = self.save_manager.get_current_background()
        bg_index = background_map.get(current_background, 0)
        self.background = pygame.image.load(BACKGROUNDS[bg_index]).convert()

        # 加载管道
        pipe_map = {
            "green": 0,
            "red": 1
        }
        current_pipe = self.save_manager.get_current_pipe()
        pipe_index = pipe_map.get(current_pipe, 0)
        self.pipe = (
            pygame.transform.flip(
                pygame.image.load(PIPES[pipe_index]).convert_alpha(),
                False,
                True,
            ),
            pygame.image.load(PIPES[pipe_index]).convert_alpha(),
        )

    def update_images(self):
        """更新图像（当玩家切换皮肤/背景/管道时调用）"""
        self.load_images()

