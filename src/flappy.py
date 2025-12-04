import asyncio
import sys

import pygame
from pygame.locals import K_ESCAPE, K_SPACE, K_UP, KEYDOWN, QUIT

from .entities import (
    Background,
    Floor,
    GameOver,
    Pipe,
    Pipes,
    Player,
    PlayerMode,
    Score,
    WelcomeMessage,
)
from .utils import GameConfig, Images, Sounds, Window, Recorder


class Flappy:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Flappy Bird")
        window = Window(288, 512)
        screen = pygame.display.set_mode((window.width, window.height))
        images = Images()

        self.config = GameConfig(
            screen=screen,
            clock=pygame.time.Clock(),
            fps=30,
            window=window,
            images=images,
            sounds=Sounds(),
        )
        
        # 初始化记录器
        self.recorder = Recorder()
        
        # 回放相关变量
        self.replay_frames = []
        self.replay_current_frame = 0
        self.replay_speed = 1.0  # 1x 或 2x 速度
        self.is_replaying = False
        self.replay_paused = False
        self.replay_frame_counter = 0

    async def start(self):
        while True:
            self.background = Background(self.config)
            self.floor = Floor(self.config)
            self.player = Player(self.config)
            self.welcome_message = WelcomeMessage(self.config)
            self.game_over_message = GameOver(self.config)
            self.pipes = Pipes(self.config)
            self.score = Score(self.config)
            await self.splash()
            await self.play()
            await self.game_over()

    async def splash(self):
        """Shows welcome splash screen animation of flappy bird"""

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
        
        # 开始记录游戏过程
        self.recorder.start_recording()

        while True:
            if self.player.collided(self.pipes, self.floor):
                # 停止记录
                self.recorder.stop_recording()
                # 保存记录的帧数据
                self.replay_frames = self.recorder.get_frames()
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
            
            # 记录当前帧
            self.recorder.record_frame(self.player, self.pipes)

            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    async def game_over(self):
        """crashes the player down and shows gameover image"""

        self.player.set_mode(PlayerMode.CRASH)
        self.pipes.stop()
        self.floor.stop()
        
        # 等待玩家落地
        while self.player.y + self.player.h < self.floor.y - 1:
            for event in pygame.event.get():
                self.check_quit_event(event)
            
            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()
            
            self.config.tick()
            pygame.display.update()
            await asyncio.sleep(0)

        # 显示游戏结束界面和回放按钮
        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    # 检查是否点击了回放按钮
                    if self.is_click_on_replay_button(pygame.mouse.get_pos()):
                        await self.replay()
                        continue
                    
                    # 点击其他区域重新开始游戏
                    return

            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()
            self.game_over_message.tick()
            
            # 绘制回放按钮
            self.draw_replay_button()

            self.config.tick()
            pygame.display.update()
            await asyncio.sleep(0)
    
    def is_click_on_replay_button(self, mouse_pos):
        """检查鼠标是否点击了回放按钮"""
        button_x = (self.config.window.width - 120) // 2
        button_y = int(self.config.window.height * 0.6)
        button_width = 120
        button_height = 40
        
        return (button_x <= mouse_pos[0] <= button_x + button_width and
                button_y <= mouse_pos[1] <= button_y + button_height)
    
    def draw_replay_button(self):
        """绘制回放按钮"""
        button_x = (self.config.window.width - 120) // 2
        button_y = int(self.config.window.height * 0.6)
        button_width = 120
        button_height = 40
        
        # 绘制按钮背景
        pygame.draw.rect(self.config.screen, (0, 255, 0), 
                         (button_x, button_y, button_width, button_height), 0, 5)
        
        # 绘制按钮边框
        pygame.draw.rect(self.config.screen, (0, 200, 0), 
                         (button_x, button_y, button_width, button_height), 2, 5)
        
        # 绘制按钮文字 - 使用系统字体支持中文
        try:
            font = pygame.font.SysFont("Microsoft YaHei", 24)
        except:
            font = pygame.font.Font(None, 24)
        text = font.render("观看回放", True, (255, 255, 255))
        text_rect = text.get_rect(center=(button_x + button_width//2, button_y + button_height//2))
        self.config.screen.blit(text, text_rect)
    
    async def replay(self):
        """回放游戏过程"""
        if not self.replay_frames:
            return
        
        self.is_replaying = True
        self.replay_current_frame = 0
        self.replay_speed = 1.0
        self.replay_frame_counter = 0
        
        # 创建回放用的游戏对象
        replay_background = Background(self.config)
        replay_floor = Floor(self.config)
        replay_player = Player(self.config)
        replay_pipes = Pipes(self.config)
        replay_score = Score(self.config)
        
        # 隐藏所有管道，准备回放
        replay_pipes.upper.clear()
        replay_pipes.lower.clear()
        
        # 创建字体用于显示回放信息
        font = pygame.font.Font(None, 20)
        
        while self.replay_current_frame < len(self.replay_frames):
            for event in pygame.event.get():
                self.check_quit_event(event)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    # 切换回放速度
                    self.replay_speed = 2.0 if self.replay_speed == 1.0 else 1.0

            # 控制回放速度
            self.replay_frame_counter += 1
            if self.replay_frame_counter < (1 / self.replay_speed):
                await asyncio.sleep(0)
                continue
            self.replay_frame_counter = 0
            
            # 获取当前帧数据
            frame = self.replay_frames[self.replay_current_frame]
            
            # 更新玩家状态
            replay_player.x = frame.player_x
            replay_player.y = frame.player_y
            replay_player.rot = frame.player_rot
            
            # 更新管道状态
            replay_pipes.upper.clear()
            replay_pipes.lower.clear()
            for pipe_data in frame.pipes:
                # 创建上管道
                upper_pipe = Pipe(self.config, self.config.images.pipe[0], 
                                 pipe_data['upper_x'], pipe_data['upper_y'])
                replay_pipes.upper.append(upper_pipe)
                
                # 创建下管道
                lower_pipe = Pipe(self.config, self.config.images.pipe[1], 
                                 pipe_data['lower_x'], pipe_data['lower_y'])
                replay_pipes.lower.append(lower_pipe)
            
            # 绘制游戏元素
            replay_background.draw()
            replay_pipes.draw()
            replay_floor.draw()
            replay_player.draw_player()  # 只绘制玩家，不更新物理
            replay_score.draw()
            
            # 绘制回放信息
            self.draw_replay_info(font)
            
            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()
            
            # 进入下一帧
            self.replay_current_frame += 1
        
        # 回放结束
        self.is_replaying = False
        
        # 等待用户输入后返回游戏结束界面
        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    return
            
            # 再次绘制最后一帧
            replay_background.draw()
            replay_pipes.draw()
            replay_floor.draw()
            replay_player.draw_player()
            replay_score.draw()
            
            # 绘制回放结束信息
            self.draw_replay_end_info(font)
            
            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()
    
    def draw_replay_info(self, font):
        """绘制回放信息"""
        # 闪烁的 "REPLAYING" 文字
        if pygame.time.get_ticks() % 1000 < 500:
            text = font.render("REPLAYING", True, (255, 0, 0))
            text_rect = text.get_rect(topright=(self.config.window.width - 10, 10))
            self.config.screen.blit(text, text_rect)
        
        # 速度信息
        speed_text = font.render(f"SPEED: {self.replay_speed}x", True, (255, 255, 255))
        speed_rect = speed_text.get_rect(topright=(self.config.window.width - 10, 30))
        self.config.screen.blit(speed_text, speed_rect)
        
        # 提示信息
        hint_text = font.render("SPACE: 切换速度", True, (255, 255, 255))
        hint_rect = hint_text.get_rect(center=(self.config.window.width//2, self.config.window.height - 20))
        self.config.screen.blit(hint_text, hint_rect)
    
    def draw_replay_end_info(self, font):
        """绘制回放结束信息"""
        # 使用系统字体支持中文
        try:
            end_font = pygame.font.SysFont("Microsoft YaHei", 24)
        except:
            end_font = font
        text = end_font.render("回放结束", True, (255, 255, 255))
        text_rect = text.get_rect(center=(self.config.window.width//2, self.config.window.height//2))
        self.config.screen.blit(text, text_rect)
        
        try:
            hint_font = pygame.font.SysFont("Microsoft YaHei", 18)
        except:
            hint_font = font
        hint_text = hint_font.render("点击屏幕返回", True, (255, 255, 255))
        hint_rect = hint_text.get_rect(center=(self.config.window.width//2, self.config.window.height//2 + 30))
        self.config.screen.blit(hint_text, hint_rect)

