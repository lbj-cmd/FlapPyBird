import asyncio
import sys
import asyncio

import pygame
from pygame.locals import K_ESCAPE, K_SPACE, K_UP, KEYDOWN, QUIT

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
        self.replay_frames = []
        self.is_replaying = False
        self.replay_speed = 1.0
        self.replay_current_frame = 0

    async def start(self):
        while True:
            self.background = Background(self.config)
            self.floor = Floor(self.config)
            self.player = Player(self.config)
            self.welcome_message = WelcomeMessage(self.config)
            self.game_over_message = GameOver(self.config)
            self.pipes = Pipes(self.config)
            self.score = Score(self.config)
            
            # 重置回放相关变量
            self.replay_frames = []
            self.is_replaying = False
            self.replay_speed = 1.0
            self.replay_current_frame = 0
            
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
        
        # 开始记录
        self.recorder.start_recording()

        while True:
            if self.player.collided(self.pipes, self.floor):
                # 停止记录并保存数据
                self.recorder.stop_recording()
                self.replay_frames = self.recorder.get_recording()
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
            self.recorder.record_frame(
                (self.player.x, self.player.y),
                self.player.rot,
                self.pipes.upper
            )

            pygame.display.update()
            await asyncio.sleep(0)
            self.config.tick()

    async def game_over(self):
        """crashes the player down and shows gameover image"""

        self.player.set_mode(PlayerMode.CRASH)
        self.pipes.stop()
        self.floor.stop()

        while True:
            for event in pygame.event.get():
                self.check_quit_event(event)
                if self.is_tap_event(event):
                    if self.player.y + self.player.h >= self.floor.y - 1:
                        return
                
                # 检查回放按钮是否被点击
                if self.game_over_message.is_replay_button_clicked(event):
                    if self.replay_frames:
                        await self.replay()
                        
                        # 回放结束后重置游戏状态
                        self.player.set_mode(PlayerMode.CRASH)
                        self.pipes.stop()
                        self.floor.stop()

            self.background.tick()
            self.floor.tick()
            self.pipes.tick()
            self.score.tick()
            self.player.tick()
            self.game_over_message.tick()

            self.config.tick()
            pygame.display.update()
            await asyncio.sleep(0)
    
    async def replay(self):
        """回放功能"""
        self.is_replaying = True
        self.replay_current_frame = 0
        self.replay_speed = 1.0
        
        # 创建回放专用的字体
        font = pygame.font.Font(None, 40)
        
        while self.replay_current_frame < len(self.replay_frames):
            for event in pygame.event.get():
                self.check_quit_event(event)
                
                # 按空格键切换速度
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.replay_speed = 2.0 if self.replay_speed == 1.0 else 1.0
            
            # 获取当前帧数据
            frame = self.replay_frames[self.replay_current_frame]
            
            # 更新鸟的位置和旋转角度
            self.player.x = frame['bird_x']
            self.player.y = frame['bird_y']
            self.player.rot = frame['bird_rotation']
            
            # 更新管道位置
            for i, pipe_data in enumerate(frame['pipes']):
                if i < len(self.pipes.upper):
                    self.pipes.upper[i].x = pipe_data['x']
                    self.pipes.upper[i].y = pipe_data['y']
                    self.pipes.upper[i].w = pipe_data['w']
                    self.pipes.upper[i].h = pipe_data['h']
                
                if i < len(self.pipes.lower):
                    # 对于下管道，我们需要根据上管道的位置和间隙来计算
                    # 这里简单地将下管道的x位置设置为与上管道相同
                    self.pipes.lower[i].x = pipe_data['x']
            
            # 绘制所有元素（回放模式下不更新，直接使用回放数据）
            self.background.draw()
            self.floor.draw()
            for pipe in self.pipes.upper + self.pipes.lower:
                pipe.draw()
            self.player.draw()
            
            # 绘制REPLAYING字样（闪烁效果）
            if int(self.replay_current_frame / 5) % 2 == 0:
                replay_text = font.render("REPLAYING", True, (255, 0, 0))
                replay_text_rect = replay_text.get_rect()
                replay_text_rect.topright = (self.config.window.width - 10, 10)
                self.config.screen.blit(replay_text, replay_text_rect)
            
            # 绘制速度指示器
            speed_text = font.render(f"{self.replay_speed}x", True, (255, 255, 255))
            speed_text_rect = speed_text.get_rect()
            speed_text_rect.topright = (self.config.window.width - 10, 50)
            self.config.screen.blit(speed_text, speed_text_rect)
            
            pygame.display.update()
            await asyncio.sleep(0)
            
            # 根据速度更新帧计数器
            self.replay_current_frame += self.replay_speed
        
        self.is_replaying = False
