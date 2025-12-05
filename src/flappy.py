import asyncio
import sys

import pygame
from pygame.locals import K_ESCAPE, K_SPACE, K_UP, KEYDOWN, QUIT, MOUSEBUTTONDOWN

from .entities import (
    Background,
    Floor,
    GameOver,
    Pipes,
    Player,
    PlayerMode,
    Score,
    WelcomeMessage,
)
from .utils import GameConfig, Images, Sounds, Window, SaveManager


class Flappy:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Flappy Bird")
        window = Window(288, 512)
        screen = pygame.display.set_mode((window.width, window.height))
        
        # 初始化存档管理器
        self.save_manager = SaveManager()
        
        # 初始化图像管理器（传入存档管理器）
        self.images = Images(self.save_manager)
        
        # 初始化声音管理器
        self.sounds = Sounds()

        self.config = GameConfig(
            screen=screen,
            clock=pygame.time.Clock(),
            fps=30,
            window=window,
            images=self.images,
            sounds=self.sounds,
        )
        
        # 场景管理
        self.current_scene = "menu"  # 初始场景为主菜单
        
        # UI 元素
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.menu_items = ["Start", "Collection", "Stats"]
        self.selected_item = 0

    async def start(self):
        while True:
            # 初始化游戏实体
            self.background = Background(self.config)
            self.floor = Floor(self.config)
            self.player = Player(self.config)
            self.welcome_message = WelcomeMessage(self.config)
            self.game_over_message = GameOver(self.config)
            self.pipes = Pipes(self.config)
            self.score = Score(self.config)
            
            # 游戏流程循环
            # 1. 主菜单
            self.current_scene = "menu"
            await self.menu()
            
            # 2. 欢迎界面
            self.current_scene = "splash"
            await self.splash()
            
            # 3. 游戏主界面
            self.current_scene = "play"
            await self.play()
            
            # 4. 游戏结束界面
            self.current_scene = "game_over"
            await self.game_over()

    async def menu(self):
        """显示主菜单"""
        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                
                # 键盘控制菜单选择
                if event.type == KEYDOWN:
                    if event.key == K_UP:
                        self.selected_item = (self.selected_item - 1) % len(self.menu_items)
                    elif event.key == K_DOWN:
                        self.selected_item = (self.selected_item + 1) % len(self.menu_items)
                    elif event.key == K_SPACE:
                        # 处理菜单选择
                        if self.selected_item == 0:
                            # 开始游戏
                            return
                        elif self.selected_item == 1:
                            # 收藏（皮肤和背景选择）
                            await self.collection()
                        elif self.selected_item == 2:
                            # 统计信息
                            await self.stats()
                    
                # 鼠标控制菜单选择
                elif event.type == MOUSEBUTTONDOWN:
                    x, y = event.pos
                    # 检查是否点击了菜单选项
                    for i, item in enumerate(self.menu_items):
                        item_width, item_height = self.font.size(item)
                        item_x = (self.config.window.width - item_width) // 2
                        item_y = 200 + i * 50
                        
                        if item_x <= x <= item_x + item_width and item_y <= y <= item_y + item_height:
                            self.selected_item = i
                            # 处理菜单选择
                            if self.selected_item == 0:
                                # 开始游戏
                                return
                            elif self.selected_item == 1:
                                # 收藏（皮肤和背景选择）
                                await self.collection()
                            elif self.selected_item == 2:
                                # 统计信息
                                await self.stats()

            # 绘制背景和地板
            self.background.tick()
            self.floor.tick()
            
            # 绘制标题
            title = self.font.render("Flappy Bird", True, (255, 255, 255))
            title_x = (self.config.window.width - title.get_width()) // 2
            title_y = 100
            self.config.screen.blit(title, (title_x, title_y))
            
            # 绘制菜单选项
            for i, item in enumerate(self.menu_items):
                color = (255, 255, 0) if i == self.selected_item else (255, 255, 255)
                text = self.font.render(item, True, color)
                text_x = (self.config.window.width - text.get_width()) // 2
                text_y = 200 + i * 50
                self.config.screen.blit(text, (text_x, text_y))
            
            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    async def collection(self):
        """显示收藏界面（皮肤和背景选择）"""
        # TODO: 实现收藏界面
        # 暂时只返回主菜单
        return

    async def stats(self):
        """显示统计信息界面"""
        # TODO: 实现统计信息界面
        # 暂时只返回主菜单
        return

    async def splash(self):
        """Shows welcome splash screen animation of flappy bird"""

        self.player.set_mode(PlayerMode.SHM)

        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    # 从欢迎界面切换到游戏主界面
                    return

            self.background.tick()
            self.floor.tick()
            self.player.tick()
            self.welcome_message.tick()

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

    async def play(self):
        self.score.reset()
        self.player.set_mode(PlayerMode.NORMAL)

        while True:
            if self.player.collided(self.pipes, self.floor):
                # 游戏结束，检查是否打破记录
                final_score = self.score.get_score()
                is_new_record = self.save_manager.set_high_score(final_score)
                
                # 检查是否有新的解锁
                self.save_manager.check_unlocks(final_score)
                
                # 保存数据
                self.save_manager.save_data()
                
                # 从游戏主界面切换到游戏结束界面
                return

            for i, pipe in enumerate(self.pipes.upper):
                if self.player.crossed(pipe):
                    self.score.add()

            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    self.player.flap()

            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()

            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    async def game_over(self):
        """crashes the player down and shows gameover image"""

        self.player.set_mode(PlayerMode.CRASH)
        self.pipes.stop()
        self.floor.stop()
        
        # 检查是否是新记录
        final_score = self.score.get_score()
        is_new_record = final_score == self.save_manager.get_high_score()

        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    if self.player.y + self.player.h >= self.floor.y - 1:
                        # 从游戏结束界面切换回主菜单
                        return

            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()
            self.game_over_message.tick()
            
            # 显示新记录特效
            if is_new_record:
                new_best_text = self.font.render("New Best!", True, (255, 215, 0))
                text_x = (self.config.window.width - new_best_text.get_width()) // 2
                text_y = 150
                self.config.screen.blit(new_best_text, (text_x, text_y))

            self.config.tick()
            pygame.display.update()
            await asyncio.sleep(0)
