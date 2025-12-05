from typing import List, Tuple

import pygame

from .constants import BACKGROUNDS, PIPES, PLAYERS


class Images:
    numbers: List[pygame.Surface]
    game_over: pygame.Surface
    welcome_message: pygame.Surface
    base: pygame.Surface
    background: pygame.Surface
    player: Tuple[pygame.Surface]
    pipe: Tuple[pygame.Surface]

    def __init__(self, save_manager=None) -> None:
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
        
        self.save_manager = save_manager
        self.load_current_resources()

    def load_current_resources(self):
        """根据存档加载当前选择的资源"""
        if self.save_manager:
            # 加载当前选择的背景
            bg_id = self.save_manager.get_current_background()
            # 加载当前选择的玩家皮肤
            skin_id = self.save_manager.get_current_skin()
        else:
            # 如果没有存档管理器，使用默认值
            bg_id = 0
            skin_id = 0

        # 加载背景
        self.background = pygame.image.load(BACKGROUNDS[bg_id]).convert()
        
        # 加载玩家皮肤
        self.player = (
            pygame.image.load(PLAYERS[skin_id][0]).convert_alpha(),
            pygame.image.load(PLAYERS[skin_id][1]).convert_alpha(),
            pygame.image.load(PLAYERS[skin_id][2]).convert_alpha(),
        )
        
        # 暂时保持随机选择管道颜色
        # TODO: 可以添加管道颜色的解锁机制
        pipe_id = 0  # 暂时使用绿色管道
        self.pipe = (
            pygame.transform.flip(
                pygame.image.load(PIPES[pipe_id]).convert_alpha(),
                False,
                True,
            ),
            pygame.image.load(PIPES[pipe_id]).convert_alpha(),
        )

    def update_resources(self):
        """更新资源（当存档中的选择发生变化时调用）"""
        self.load_current_resources()
