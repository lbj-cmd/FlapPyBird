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
        self.recorder = Recorder()
        self.recorded_data = []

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
        space_or_up = event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP)
        screen_tap = event.type == pygame.FINGERDOWN
        return m_left or space_or_up or screen_tap

    def draw_replay_button(self):
        """绘制回放按钮"""
        button_rect = pygame.Rect(
            self.config.window.width // 2 - 80, 
            self.config.window.height // 2 + 50, 
            160, 40
        )
        
        # 按钮背景
        pygame.draw.rect(self.config.screen, (0, 150, 0), button_rect, border_radius=8)
        pygame.draw.rect(self.config.screen, (0, 200, 0), button_rect, 3, border_radius=8)
        
        # 按钮文字 - 使用系统支持的中文字体
        try:
            # 尝试使用系统中文字体
            font = pygame.font.Font("msyh.ttc", 36)  # Windows默认中文字体
        except:
            try:
                font = pygame.font.Font("simhei.ttf", 36)  # 另一种常见中文字体
            except:
                font = pygame.font.Font(None, 36)  # 回退到默认字体
        
        text = font.render("观看回放", True, (255, 255, 255))
        text_rect = text.get_rect(center=button_rect.center)
        self.config.screen.blit(text, text_rect)

    async def play_replay(self):
        """播放死亡回放"""
        if not self.recorded_data:
            return

        speed = 1.0
        frame_index = 0
        frame_count = len(self.recorded_data)
        
        # 创建回放用的实体
        replay_player = Player(self.config)
        replay_score = Score(self.config)
        
        while frame_index < frame_count:
            # 处理事件
            for event in pygame.event.get():
                self.check_quit_event(event)
                if event.type == KEYDOWN and event.key == K_SPACE:
                    speed = 2.0 if speed == 1.0 else 1.0

            # 获取当前帧数据
            frame_data = self.recorded_data[frame_index]
            
            # 更新玩家状态
            replay_player.x = frame_data['player_x']
            replay_player.y = frame_data['player_y']
            replay_player.rot = frame_data['player_rot']
            
            # 更新分数
            replay_score.score = frame_data['score']
            replay_score.y = self.config.window.height * 0.1
            
            # 绘制背景和地面
            self.background.tick()
            self.floor.tick()
            
            # 绘制管道
            for i, (pipe_x, pipe_y) in enumerate(frame_data['upper_pipes']):
                pipe = Pipe(self.config, self.config.images.pipe[0], pipe_x, pipe_y)
                pipe.vel_x = 0  # 回放时管道不移动
                pipe.draw()
            for i, (pipe_x, pipe_y) in enumerate(frame_data['lower_pipes']):
                pipe = Pipe(self.config, self.config.images.pipe[1], pipe_x, pipe_y)
                pipe.vel_x = 0  # 回放时管道不移动
                pipe.draw()
            
            # 绘制分数
            replay_score.tick()
            
            # 绘制玩家
            replay_player.draw_player()
            
            # 绘制回放指示器
            self.draw_replay_indicator(speed)
            
            pygame.display.update()
            
            # 控制回放速度
            await asyncio.sleep(0)
            self.config.tick()
            
            # 根据速度推进帧
            frame_index += int(speed)
            if frame_index >= frame_count:
                frame_index = frame_count - 1
        
        # 回放结束后重新开始游戏
        await self.start()

    def draw_replay_indicator(self, speed):
        """绘制回放指示器"""
        font = pygame.font.Font(None, 32)
        
        # 闪烁效果
        current_time = pygame.time.get_ticks()
        blink = (current_time // 500) % 2 == 0
        
        if blink:
            text = font.render("REPLAYING", True, (255, 0, 0))
            text_rect = text.get_rect(topright=(self.config.window.width - 10, 10))
            self.config.screen.blit(text, text_rect)
        
        # 速度指示器
        speed_text = font.render(f"{int(speed)}x", True, (255, 255, 255))
        speed_rect = speed_text.get_rect(topright=(self.config.window.width - 10, 40))
        pygame.draw.rect(self.config.screen, (0, 0, 0), speed_rect.inflate(10, 5))
        self.config.screen.blit(speed_text, speed_rect)

    async def play(self):
        self.score.reset()
        self.player.set_mode(PlayerMode.NORMAL)
        self.recorder.start_recording()

        while True:
            if self.player.collided(self.pipes, self.floor):
                self.recorder.stop_recording()
                self.recorded_data = self.recorder.get_recorded_data()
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

            # 记录当前帧数据
            upper_pipes = [(pipe.x, pipe.y) for pipe in self.pipes.upper]
            lower_pipes = [(pipe.x, pipe.y) for pipe in self.pipes.lower]
            self.recorder.record_frame(
                self.player.x, self.player.y, self.player.rot,
                upper_pipes, lower_pipes, self.score.score
            )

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
            self.game_over_message.tick()

            self.config.tick()
            pygame.display.update()
            await asyncio.sleep(0)

        # 显示游戏结束界面和回放按钮
        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    # 检查是否点击回放按钮区域
                    replay_button_rect = pygame.Rect(
                        self.config.window.width // 2 - 80, 
                        self.config.window.height // 2 + 50, 
                        160, 40
                    )
                    mouse_pos = pygame.mouse.get_pos()
                    if replay_button_rect.collidepoint(mouse_pos) or event.type in (pygame.KEYDOWN, pygame.FINGERDOWN):
                        await self.play_replay()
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
