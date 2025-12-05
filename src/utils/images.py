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
    
    # 存储所有可用资源
    all_backgrounds: List[pygame.Surface]
    all_players: List[Tuple[pygame.Surface]]
    all_pipes: List[Tuple[pygame.Surface]]

    def __init__(self) -> None:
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
        
        # 加载所有可用资源
        self.load_all_resources()
        # 默认使用第一个解锁的资源
        self.set_resources(0, 0, 0)

    def load_all_resources(self):
        # 加载所有背景
        self.all_backgrounds = []
        for bg in BACKGROUNDS:
            self.all_backgrounds.append(pygame.image.load(bg).convert())
        
        # 加载所有玩家皮肤
        self.all_players = []
        for player in PLAYERS:
            self.all_players.append((
                pygame.image.load(player[0]).convert_alpha(),
                pygame.image.load(player[1]).convert_alpha(),
                pygame.image.load(player[2]).convert_alpha(),
            ))
        
        # 加载所有管道
        self.all_pipes = []
        for pipe in PIPES:
            self.all_pipes.append((
                pygame.transform.flip(
                    pygame.image.load(pipe).convert_alpha(),
                    False,
                    True,
                ),
                pygame.image.load(pipe).convert_alpha(),
            ))

    def set_resources(self, background_idx: int, player_idx: int, pipe_idx: int):
        """设置当前使用的资源"""
        self.background = self.all_backgrounds[background_idx]
        self.player = self.all_players[player_idx]
        self.pipe = self.all_pipes[pipe_idx]

    def get_background_count(self) -> int:
        return len(self.all_backgrounds)

    def get_player_count(self) -> int:
        return len(self.all_players)

    def get_pipe_count(self) -> int:
        return len(self.all_pipes)
