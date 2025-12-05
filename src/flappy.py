import asyncio
import sys

import pygame
from pygame.locals import K_ESCAPE, K_SPACE, K_UP, KEYDOWN, QUIT, MOUSEBUTTONDOWN

from .entities import (
    Background,
    Floor,
    Pipes,
    Player,
    PlayerMode,
    Score,
)
from .utils import GameConfig, Images, Sounds, Window, SceneManager, Scene


class Flappy:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Flappy Bird")
        window = Window(288, 512)
        screen = pygame.display.set_mode((window.width, window.height))
        images = Images()
        images.load_all_resources()

        self.config = GameConfig(
            screen=screen,
            clock=pygame.time.Clock(),
            fps=30,
            window=window,
            images=images,
            sounds=Sounds(),
        )
        
        # 初始化场景管理器
        self.scene_manager = SceneManager(self.config)
        
        # 初始化游戏实体
        self.background = Background(self.config)
        self.floor = Floor(self.config)
        self.player = Player(self.config)
        self.pipes = Pipes(self.config)
        self.score = Score(self.config)

    async def start(self):
        while True:
            await self.handle_scenes()

    async def handle_scenes(self):
        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                self.scene_manager.handle_event(event)
                
                # 处理游戏中的点击事件
                if self.scene_manager.current_scene == Scene.GAME:
                    if self.is_tap_event(event):
                        self.player.flap()
                elif self.scene_manager.current_scene == Scene.GAME_OVER:
                    if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                        self.restart_game()

            # 根据当前场景执行相应操作
            if self.scene_manager.current_scene == Scene.MAIN_MENU:
                self.scene_manager.draw()
            elif self.scene_manager.current_scene == Scene.COLLECTION:
                self.scene_manager.draw()
            elif self.scene_manager.current_scene == Scene.STATS:
                self.scene_manager.draw()
            elif self.scene_manager.current_scene == Scene.GAME:
                await self.play_game()
            elif self.scene_manager.current_scene == Scene.GAME_OVER:
                # 绘制游戏结束画面
                self.scene_manager.draw_game_over(self.score.score, self.game_over_is_new_best)
                await self.show_game_over()

            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    def check_quit_event(self, event):
        if event.type == QUIT or (
            event.type == KEYDOWN and event.key == K_ESCAPE
        ):
            pygame.quit()
            sys.exit()

    def is_tap_event(self, event):
        m_left, _, _ = pygame.mouse.get_pressed()
        space_or_up = event.type == KEYDOWN and (
            event.key == K_SPACE or event.key == K_UP
        )
        screen_tap = event.type == pygame.FINGERDOWN
        return m_left or space_or_up or screen_tap

    async def play_game(self):
        # 检查玩家是否碰撞
        if self.player.collided(self.pipes, self.floor):
            self.end_game()
            return

        # 检查是否穿过管道得分
        for i, pipe in enumerate(self.pipes.upper):
            if self.player.crossed(pipe):
                self.score.add()

        # 更新游戏实体
        self.background.tick()
        self.floor.tick()
        self.pipes.tick()
        self.score.tick()
        self.player.tick()

        # 绘制游戏实体
        self.background.draw()
        self.pipes.draw()
        self.floor.draw()
        self.player.draw()
        self.score.draw()

    def end_game(self):
        # 保存游戏统计数据
        self.scene_manager.save_manager.add_game_statistics(self.score.score)
        
        # 检查是否解锁新内容
        self.scene_manager.save_manager.check_unlocks(self.score.score)
        
        # 检查是否打破记录
        is_new_best = self.scene_manager.save_manager.update_high_score(self.score.score)
        
        # 播放碰撞音效
        self.player.set_mode(PlayerMode.CRASH)
        self.pipes.stop()
        self.floor.stop()
        
        # 进入游戏结束场景
        self.scene_manager.current_scene = Scene.GAME_OVER
        self.game_over_is_new_best = is_new_best

    async def show_game_over(self):
        # 继续更新玩家坠落动画
        if self.player.y + self.player.h < self.floor.y - 1:
            self.player.tick()
            self.player.draw()

    def restart_game(self):
        # 重置游戏状态
        self.score.reset()
        self.player = Player(self.config)
        self.pipes = Pipes(self.config)
        
        # 重新开始游戏
        self.scene_manager.start_game()
