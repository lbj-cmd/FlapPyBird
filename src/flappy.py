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
from .utils import GameConfig, Images, Sounds, Window
from .utils.save_manager import SaveManager


class SceneType:
    MAIN_MENU = "main_menu"
    GAME = "game"
    COLLECTION = "collection"
    STATS = "stats"


class Flappy:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Flappy Bird")
        window = Window(288, 512)
        screen = pygame.display.set_mode((window.width, window.height))
        
        # 初始化存档管理器
        self.save_manager = SaveManager()
        
        # 初始化图像和声音
        images = Images(self.save_manager)
        sounds = Sounds()

        self.config = GameConfig(
            screen=screen,
            clock=pygame.time.Clock(),
            fps=30,
            window=window,
            images=images,
            sounds=sounds,
        )
        
        # 当前场景
        self.current_scene = SceneType.MAIN_MENU
        
        # 游戏状态
        self.new_high_score = False
        
        # 初始化所有场景
        self.init_scenes()

    def init_scenes(self):
        """初始化所有场景所需的实体"""
        self.background = Background(self.config)
        self.floor = Floor(self.config)
        self.player = Player(self.config)
        self.welcome_message = WelcomeMessage(self.config)
        self.game_over_message = GameOver(self.config)
        self.pipes = Pipes(self.config)
        self.score = Score(self.config)
        
        # 初始化主菜单按钮
        self.init_menu_buttons()
        
        # 初始化收集界面
        self.init_collection_screen()
        
        # 初始化统计界面
        self.init_stats_screen()
        
        # 加载统计数据
        self.load_stats_data()
        
    def init_menu_buttons(self):
        """初始化主菜单按钮"""
        font = pygame.font.Font(None, 36)
        
        # 按钮文本
        self.start_text = font.render("START", True, (255, 255, 255))
        self.collection_text = font.render("COLLECTION", True, (255, 255, 255))
        self.stats_text = font.render("STATS", True, (255, 255, 255))
        
        # 按钮位置和大小
        button_width = 150
        button_height = 40
        spacing = 20
        start_y = 200
        
        self.start_button = pygame.Rect(
            (self.config.window.width - button_width) // 2,
            start_y,
            button_width,
            button_height
        )
        
        self.collection_button = pygame.Rect(
            (self.config.window.width - button_width) // 2,
            start_y + button_height + spacing,
            button_width,
            button_height
        )
        
        self.stats_button = pygame.Rect(
            (self.config.window.width - button_width) // 2,
            start_y + (button_height + spacing) * 2,
            button_width,
            button_height
        )
        
        # 按钮悬停状态
        self.hovered_button = None
        
    def init_collection_screen(self):
        """初始化收集界面"""
        font = pygame.font.Font(None, 24)
        
        # 标题
        self.collection_title = font.render("COLLECTION", True, (255, 255, 255))
        
        # 返回按钮
        self.back_text = font.render("BACK", True, (255, 255, 255))
        self.back_button = pygame.Rect(20, 20, 80, 30)
        
        # 皮肤选择
        self.skin_title = font.render("Bird Skins", True, (255, 255, 255))
        self.skins = [
            {"name": "red_bird", "label": "Red Bird", "unlocked": True},
            {"name": "blue_bird", "label": "Blue Bird", "unlocked": False},
            {"name": "yellow_bird", "label": "Yellow Bird", "unlocked": False}
        ]
        
        # 背景选择
        self.bg_title = font.render("Backgrounds", True, (255, 255, 255))
        self.backgrounds = [
            {"name": "day", "label": "Day", "unlocked": True},
            {"name": "night", "label": "Night", "unlocked": False}
        ]
        
        # 管道选择
        self.pipe_title = font.render("Pipes", True, (255, 255, 255))
        self.pipes_list = [
            {"name": "green", "label": "Green Pipes", "unlocked": True},
            {"name": "red", "label": "Red Pipes", "unlocked": False}
        ]
        
        # 更新解锁状态
        self.update_collection_unlocks()
        
    def init_stats_screen(self):
        """初始化统计界面"""
        font = pygame.font.Font(None, 24)
        
        # 标题
        self.stats_title = font.render("STATISTICS", True, (255, 255, 255))
        
        # 返回按钮
        self.stats_back_button = pygame.Rect(20, 20, 80, 30)
        
        # 统计数据
        self.high_score_text = font.render("High Score:", True, (255, 255, 255))
        self.total_games_text = font.render("Total Games:", True, (255, 255, 255))
        self.total_score_text = font.render("Total Score:", True, (255, 255, 255))
        
        # 初始化统计数据
        self.total_games = 0
        self.total_score = 0
        
        # 加载统计数据
        self.load_stats_data()
        
    def load_stats_data(self):
        """加载统计数据"""
        if "total_games" in self.save_manager.save_data:
            self.total_games = self.save_manager.save_data["total_games"]
        if "total_score" in self.save_manager.save_data:
            self.total_score = self.save_manager.save_data["total_score"]
            
    def save_stats_data(self):
        """保存统计数据"""
        self.save_manager.save_data["total_games"] = self.total_games
        self.save_manager.save_data["total_score"] = self.total_score
        self.save_manager.save()
        
    def update_collection_unlocks(self):
        """更新收集界面的解锁状态"""
        for skin in self.skins:
            skin["unlocked"] = self.save_manager.is_skin_unlocked(skin["name"])
        
        for bg in self.backgrounds:
            bg["unlocked"] = self.save_manager.is_background_unlocked(bg["name"])
        
        for pipe in self.pipes_list:
            pipe["unlocked"] = self.save_manager.is_pipe_unlocked(pipe["name"])
        
    async def start(self):
        while True:
            # 根据当前场景执行相应的逻辑
            if self.current_scene == SceneType.MAIN_MENU:
                await self.main_menu()
            elif self.current_scene == SceneType.GAME:
                await self.game_loop()
            elif self.current_scene == SceneType.COLLECTION:
                await self.collection_screen()
            elif self.current_scene == SceneType.STATS:
                await self.stats_screen()
            
            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    async def main_menu(self):
        """显示主菜单"""
        # 更新背景和地板
        self.background.tick()
        self.floor.tick()
        
        # 绘制背景和地板
        self.background.draw()
        self.floor.draw()
        
        # 绘制标题
        font = pygame.font.Font(None, 48)
        title = font.render("FLAPPY BIRD", True, (255, 215, 0))
        title_rect = title.get_rect(center=(self.config.window.width // 2, 100))
        self.config.screen.blit(title, title_rect)
        
        # 绘制按钮
        self.draw_menu_buttons()
        
        # 处理事件
        for event in pygame.event.get():
            self.check_quit_event(event)
            
            # 鼠标移动事件（悬停效果）
            if event.type == pygame.MOUSEMOTION:
                mouse_pos = pygame.mouse.get_pos()
                self.hovered_button = None
                if self.start_button.collidepoint(mouse_pos):
                    self.hovered_button = "start"
                elif self.collection_button.collidepoint(mouse_pos):
                    self.hovered_button = "collection"
                elif self.stats_button.collidepoint(mouse_pos):
                    self.hovered_button = "stats"
            
            # 鼠标点击事件
            if event.type == MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if self.start_button.collidepoint(mouse_pos):
                    self.current_scene = SceneType.GAME
                elif self.collection_button.collidepoint(mouse_pos):
                    self.update_collection_unlocks()
                    self.current_scene = SceneType.COLLECTION
                elif self.stats_button.collidepoint(mouse_pos):
                    self.current_scene = SceneType.STATS
            
            # 键盘事件
            if self.is_tap_event(event):
                # 按任意键开始游戏
                self.current_scene = SceneType.GAME
                
    def draw_menu_buttons(self):
        """绘制主菜单按钮"""
        # 按钮颜色
        normal_color = (0, 100, 0)
        hover_color = (0, 150, 0)
        
        # 绘制开始按钮
        color = hover_color if self.hovered_button == "start" else normal_color
        pygame.draw.rect(self.config.screen, color, self.start_button, border_radius=5)
        text_rect = self.start_text.get_rect(center=self.start_button.center)
        self.config.screen.blit(self.start_text, text_rect)
        
        # 绘制收集按钮
        color = hover_color if self.hovered_button == "collection" else normal_color
        pygame.draw.rect(self.config.screen, color, self.collection_button, border_radius=5)
        text_rect = self.collection_text.get_rect(center=self.collection_button.center)
        self.config.screen.blit(self.collection_text, text_rect)
        
        # 绘制统计按钮
        color = hover_color if self.hovered_button == "stats" else normal_color
        pygame.draw.rect(self.config.screen, color, self.stats_button, border_radius=5)
        text_rect = self.stats_text.get_rect(center=self.stats_button.center)
        self.config.screen.blit(self.stats_text, text_rect)
        
    async def game_loop(self):
        """游戏主循环"""
        # 重置游戏状态
        self.new_high_score = False
        self.score.reset()
        self.player.reset()
        self.pipes.reset()
        self.floor.reset()
        
        # 显示欢迎界面
        await self.splash()
        
        # 开始游戏
        await self.play()
        
        # 游戏结束
        await self.game_over()
        
        # 返回主菜单
        self.current_scene = SceneType.MAIN_MENU
        
    async def splash(self):
        """显示欢迎界面"""
        self.player.set_mode(PlayerMode.SHM)

        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    return

            self.background.tick()
            self.floor.tick()
            self.player.tick()
            self.welcome_message.tick()

            # 绘制
            self.background.draw()
            self.floor.draw()
            self.player.draw()
            self.welcome_message.draw()

    async def play(self):
        self.player.set_mode(PlayerMode.NORMAL)

        while True:
            if self.player.collided(self.pipes, self.floor):
                # 检查解锁内容
                self.save_manager.check_unlocks(self.score.score)
                
                # 检查是否打破最高分
                if self.save_manager.set_high_score(self.score.score):
                    self.new_high_score = True
                
                # 更新统计数据
                self.total_games += 1
                self.total_score += self.score.score
                self.save_stats_data()
                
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

            # 绘制
            self.background.draw()
            self.pipes.draw()
            self.floor.draw()
            self.score.draw()
            self.player.draw()

    async def game_over(self):
        """游戏结束界面"""
        self.player.set_mode(PlayerMode.CRASH)
        self.pipes.stop()
        self.floor.stop()

        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    if self.player.y + self.player.h >= self.floor.y - 1:
                        return

            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()
            self.game_over_message.tick()

            # 绘制
            self.background.draw()
            self.pipes.draw()
            self.floor.draw()
            self.score.draw()
            self.player.draw()
            self.game_over_message.draw()
            
            # 显示新记录特效
            if self.new_high_score:
                new_best_rect = self.config.images.new_best.get_rect(
                    center=(self.config.window.width // 2, 150)
                )
                self.config.screen.blit(self.config.images.new_best, new_best_rect)
                
    async def collection_screen(self):
        """收集界面"""
        # 绘制背景和地板
        self.background.draw()
        self.floor.draw()
        
        # 绘制标题
        title_rect = self.collection_title.get_rect(center=(self.config.window.width // 2, 50))
        self.config.screen.blit(self.collection_title, title_rect)
        
        # 绘制返回按钮
        pygame.draw.rect(self.config.screen, (0, 100, 0), self.back_button, border_radius=5)
        text_rect = self.back_text.get_rect(center=self.back_button.center)
        self.config.screen.blit(self.back_text, text_rect)
        
        # 绘制皮肤选择
        self.draw_skin_selection()
        
        # 绘制背景选择
        self.draw_background_selection()
        
        # 绘制管道选择
        self.draw_pipe_selection()
        
        # 处理事件
        for event in pygame.event.get():
            self.check_quit_event(event)
            
            if event.type == MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # 检查返回按钮
                if self.back_button.collidepoint(mouse_pos):
                    self.current_scene = SceneType.MAIN_MENU
                    return
                
                # 检查皮肤选择
                self.check_skin_selection(mouse_pos)
                
                # 检查背景选择
                self.check_background_selection(mouse_pos)
                
                # 检查管道选择
                self.check_pipe_selection(mouse_pos)
                
    def draw_skin_selection(self):
        """绘制皮肤选择"""
        font = pygame.font.Font(None, 24)
        
        # 标题
        skin_title_rect = self.skin_title.get_rect(topleft=(20, 100))
        self.config.screen.blit(self.skin_title, skin_title_rect)
        
        # 绘制皮肤选项
        y = 130
        for skin in self.skins:
            # 按钮
            button = pygame.Rect(20, y, 200, 30)
            color = (0, 100, 0) if skin["unlocked"] else (100, 100, 100)
            pygame.draw.rect(self.config.screen, color, button, border_radius=5)
            
            # 文本
            text = font.render(skin["label"], True, (255, 255, 255) if skin["unlocked"] else (150, 150, 150))
            text_rect = text.get_rect(center=button.center)
            self.config.screen.blit(text, text_rect)
            
            # 锁定图标
            if not skin["unlocked"]:
                lock_text = font.render("🔒", True, (255, 255, 255))
                lock_rect = lock_text.get_rect(right=button.right - 10, centerx=button.centerx + 70)
                self.config.screen.blit(lock_text, lock_rect)
            
            # 当前选择标记
            if skin["name"] == self.save_manager.get_current_skin() and skin["unlocked"]:
                check_text = font.render("✓", True, (0, 255, 0))
                check_rect = check_text.get_rect(right=button.right - 10, center=button.center)
                self.config.screen.blit(check_text, check_rect)
            
            y += 40
            
    def check_skin_selection(self, mouse_pos):
        """检查皮肤选择"""
        y = 130
        for skin in self.skins:
            button = pygame.Rect(20, y, 200, 30)
            if button.collidepoint(mouse_pos) and skin["unlocked"]:
                self.save_manager.set_current_skin(skin["name"])
                self.config.images.update_images()
                self.background = Background(self.config)  # 更新背景
                break
            y += 40
            
    def draw_background_selection(self):
        """绘制背景选择"""
        font = pygame.font.Font(None, 24)
        
        # 标题
        bg_title_rect = self.bg_title.get_rect(topleft=(20, 280))
        self.config.screen.blit(self.bg_title, bg_title_rect)
        
        # 绘制背景选项
        y = 310
        for bg in self.backgrounds:
            # 按钮
            button = pygame.Rect(20, y, 200, 30)
            color = (0, 100, 0) if bg["unlocked"] else (100, 100, 100)
            pygame.draw.rect(self.config.screen, color, button, border_radius=5)
            
            # 文本
            text = font.render(bg["label"], True, (255, 255, 255) if bg["unlocked"] else (150, 150, 150))
            text_rect = text.get_rect(center=button.center)
            self.config.screen.blit(text, text_rect)
            
            # 锁定图标
            if not bg["unlocked"]:
                lock_text = font.render("🔒", True, (255, 255, 255))
                lock_rect = lock_text.get_rect(right=button.right - 10, centerx=button.centerx + 70)
                self.config.screen.blit(lock_text, lock_rect)
            
            # 当前选择标记
            if bg["name"] == self.save_manager.get_current_background() and bg["unlocked"]:
                check_text = font.render("✓", True, (0, 255, 0))
                check_rect = check_text.get_rect(right=button.right - 10, center=button.center)
                self.config.screen.blit(check_text, check_rect)
            
            y += 40
            
    def check_background_selection(self, mouse_pos):
        """检查背景选择"""
        y = 310
        for bg in self.backgrounds:
            button = pygame.Rect(20, y, 200, 30)
            if button.collidepoint(mouse_pos) and bg["unlocked"]:
                self.save_manager.set_current_background(bg["name"])
                self.config.images.update_images()
                self.background = Background(self.config)  # 更新背景
                break
            y += 40
            
    def draw_pipe_selection(self):
        """绘制管道选择"""
        font = pygame.font.Font(None, 24)
        
        # 标题
        pipe_title_rect = self.pipe_title.get_rect(topleft=(20, 380))
        self.config.screen.blit(self.pipe_title, pipe_title_rect)
        
        # 绘制管道选项
        y = 410
        for pipe in self.pipes_list:
            # 按钮
            button = pygame.Rect(20, y, 200, 30)
            color = (0, 100, 0) if pipe["unlocked"] else (100, 100, 100)
            pygame.draw.rect(self.config.screen, color, button, border_radius=5)
            
            # 文本
            text = font.render(pipe["label"], True, (255, 255, 255) if pipe["unlocked"] else (150, 150, 150))
            text_rect = text.get_rect(center=button.center)
            self.config.screen.blit(text, text_rect)
            
            # 锁定图标
            if not pipe["unlocked"]:
                lock_text = font.render("🔒", True, (255, 255, 255))
                lock_rect = lock_text.get_rect(right=button.right - 10, centerx=button.centerx + 70)
                self.config.screen.blit(lock_text, lock_rect)
            
            # 当前选择标记
            if pipe["name"] == self.save_manager.get_current_pipe() and pipe["unlocked"]:
                check_text = font.render("✓", True, (0, 255, 0))
                check_rect = check_text.get_rect(right=button.right - 10, center=button.center)
                self.config.screen.blit(check_text, check_rect)
            
            y += 40
            
    def check_pipe_selection(self, mouse_pos):
        """检查管道选择"""
        y = 410
        for pipe in self.pipes_list:
            button = pygame.Rect(20, y, 200, 30)
            if button.collidepoint(mouse_pos) and pipe["unlocked"]:
                self.save_manager.set_current_pipe(pipe["name"])
                self.config.images.update_images()
                self.pipes = Pipes(self.config)  # 更新管道
                break
            y += 40
            
    async def stats_screen(self):
        """统计界面"""
        font = pygame.font.Font(None, 24)
        
        # 绘制背景和地板
        self.background.draw()
        self.floor.draw()
        
        # 绘制标题
        title_rect = self.stats_title.get_rect(center=(self.config.window.width // 2, 50))
        self.config.screen.blit(self.stats_title, title_rect)
        
        # 绘制返回按钮
        pygame.draw.rect(self.config.screen, (0, 100, 0), self.stats_back_button, border_radius=5)
        text_rect = self.back_text.get_rect(center=self.stats_back_button.center)
        self.config.screen.blit(self.back_text, text_rect)
        
        # 绘制统计数据
        y = 100
        
        # 最高分
        self.config.screen.blit(self.high_score_text, (20, y))
        high_score = font.render(str(self.save_manager.get_high_score()), True, (255, 255, 255))
        self.config.screen.blit(high_score, (150, y))
        y += 30
        
        # 总游戏数
        self.config.screen.blit(self.total_games_text, (20, y))
        total_games = font.render(str(self.total_games), True, (255, 255, 255))
        self.config.screen.blit(total_games, (150, y))
        y += 30
        
        # 总得分
        self.config.screen.blit(self.total_score_text, (20, y))
        total_score = font.render(str(self.total_score), True, (255, 255, 255))
        self.config.screen.blit(total_score, (150, y))
        y += 30
        
        # 平均得分
        avg_score = 0
        if self.total_games > 0:
            avg_score = self.total_score // self.total_games
        avg_score_text = font.render("Average Score:", True, (255, 255, 255))
        self.config.screen.blit(avg_score_text, (20, y))
        avg_score_value = font.render(str(avg_score), True, (255, 255, 255))
        self.config.screen.blit(avg_score_value, (150, y))
        
        # 处理事件
        for event in pygame.event.get():
            self.check_quit_event(event)
            
            if event.type == MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # 检查返回按钮
                if self.stats_back_button.collidepoint(mouse_pos):
                    self.current_scene = SceneType.MAIN_MENU
                    return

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


