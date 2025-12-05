import pygame
from ..utils import GameConfig
from .entity import Entity
from ..utils.constants import BACKGROUNDS


class Background(Entity):
    def __init__(self, config: GameConfig) -> None:
        # Load both background images
        self.day_bg = pygame.image.load(BACKGROUNDS[0]).convert()
        self.night_bg = pygame.image.load(BACKGROUNDS[1]).convert()
        
        # Scale backgrounds to fit the window
        self.day_bg = pygame.transform.scale(self.day_bg, (config.window.width, config.window.height))
        self.night_bg = pygame.transform.scale(self.night_bg, (config.window.width, config.window.height))
        
        # Start with day background
        self.is_day = True
        self.current_bg = self.day_bg
        self.transition_alpha = 255
        self.is_transitioning = False
        
        super().__init__(
            config,
            self.current_bg,
            0,
            0,
            config.window.width,
            config.window.height,
        )
    
    def toggle_day_night(self) -> None:
        """Toggle between day and night backgrounds with smooth transition"""
        if not self.is_transitioning:
            self.is_transitioning = True
            self.is_day = not self.is_day
    
    def update(self) -> None:
        """Update background transition"""
        if self.is_transitioning:
            self.transition_alpha -= 5  # Transition speed
            if self.transition_alpha <= 0:
                self.transition_alpha = 255
                self.is_transitioning = False
                # Update current background
                self.current_bg = self.day_bg if self.is_day else self.night_bg
                self.image = self.current_bg
    
    def draw(self) -> None:
        """Draw background with transition effect"""
        if self.is_transitioning:
            # Draw both backgrounds with alpha blending
            self.config.screen.blit(self.current_bg, (0, 0))
            target_bg = self.night_bg if self.is_day else self.day_bg
            target_bg.set_alpha(255 - self.transition_alpha)
            self.config.screen.blit(target_bg, (0, 0))
            target_bg.set_alpha(255)  # Reset alpha for next frame
        else:
            super().draw()
    
    def tick(self) -> None:
        """Update background state"""
        self.update()
