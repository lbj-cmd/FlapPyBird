from enum import Enum
import pygame
from .save_manager import SaveManager
from .constants import PLAYERS, BACKGROUNDS, PIPES

class Scene(Enum):
    MAIN_MENU = "main_menu"
    GAME = "game"
    COLLECTION = "collection"
    STATS = "stats"
    GAME_OVER = "game_over"

class SceneManager:
    def __init__(self, config):
        self.config = config
        self.save_manager = SaveManager()
        self.current_scene = Scene.MAIN_MENU
        
        # 主菜单选项
        self.menu_options = ["Start", "Collection", "Stats"]
        self.selected_option = 0
        
        # 收藏界面选择
        self.collection_type = "players"  # "players", "backgrounds", "pipes"
        self.selected_player = 0
        self.selected_background = 0
        self.selected_pipe = 0
        
        # 字体
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 30)
        
        # 加载资源预览
        self.load_previews()

    def load_previews(self):
        # 加载玩家预览
        self.player_previews = []
        for player in PLAYERS:
            self.player_previews.append(pygame.image.load(player[1]).convert_alpha())
        
        # 加载背景预览
        self.background_previews = []
        for bg in BACKGROUNDS:
            bg_img = pygame.image.load(bg).convert()
            # 缩小背景预览
            self.background_previews.append(pygame.transform.scale(bg_img, (100, 178)))
        
        # 加载管道预览
        self.pipe_previews = []
        for pipe in PIPES:
            pipe_img = pygame.image.load(pipe).convert_alpha()
            self.pipe_previews.append(pygame.transform.scale(pipe_img, (40, 100)))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.handle_up()
            elif event.key == pygame.K_DOWN:
                self.handle_down()
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.handle_select()
            elif event.key == pygame.K_ESCAPE:
                self.handle_back()
            elif event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                self.handle_collection_navigation(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_mouse_click(event.pos)

    def handle_up(self):
        if self.current_scene == Scene.MAIN_MENU:
            self.selected_option = (self.selected_option - 1) % len(self.menu_options)
        elif self.current_scene == Scene.COLLECTION:
            if self.collection_type == "players":
                unlocked = self.save_manager.get_unlocked_players()
                if unlocked:
                    self.selected_player = (self.selected_player - 1) % len(unlocked)
            elif self.collection_type == "backgrounds":
                unlocked = self.save_manager.get_unlocked_backgrounds()
                if unlocked:
                    self.selected_background = (self.selected_background - 1) % len(unlocked)
            elif self.collection_type == "pipes":
                unlocked = self.save_manager.get_unlocked_pipes()
                if unlocked:
                    self.selected_pipe = (self.selected_pipe - 1) % len(unlocked)

    def handle_down(self):
        if self.current_scene == Scene.MAIN_MENU:
            self.selected_option = (self.selected_option + 1) % len(self.menu_options)
        elif self.current_scene == Scene.COLLECTION:
            if self.collection_type == "players":
                unlocked = self.save_manager.get_unlocked_players()
                if unlocked:
                    self.selected_player = (self.selected_player + 1) % len(unlocked)
            elif self.collection_type == "backgrounds":
                unlocked = self.save_manager.get_unlocked_backgrounds()
                if unlocked:
                    self.selected_background = (self.selected_background + 1) % len(unlocked)
            elif self.collection_type == "pipes":
                unlocked = self.save_manager.get_unlocked_pipes()
                if unlocked:
                    self.selected_pipe = (self.selected_pipe + 1) % len(unlocked)

    def handle_select(self):
        if self.current_scene == Scene.MAIN_MENU:
            if self.selected_option == 0:
                self.start_game()
            elif self.selected_option == 1:
                self.current_scene = Scene.COLLECTION
            elif self.selected_option == 2:
                self.current_scene = Scene.STATS

    def handle_collection_navigation(self, key):
        """处理收藏界面的左右导航"""
        if self.current_scene == Scene.COLLECTION:
            if key == pygame.K_LEFT:
                types = ["players", "backgrounds", "pipes"]
                current_idx = types.index(self.collection_type)
                self.collection_type = types[(current_idx - 1) % 3]
            elif key == pygame.K_RIGHT:
                types = ["players", "backgrounds", "pipes"]
                current_idx = types.index(self.collection_type)
                self.collection_type = types[(current_idx + 1) % 3]

    def handle_back(self):
        if self.current_scene in [Scene.COLLECTION, Scene.STATS, Scene.GAME_OVER]:
            self.current_scene = Scene.MAIN_MENU

    def handle_mouse_click(self, pos):
        if self.current_scene == Scene.MAIN_MENU:
            # 检查点击的菜单选项
            for i, option in enumerate(self.menu_options):
                text = self.font.render(option, True, (255, 255, 255))
                x = self.config.window.width // 2 - text.get_width() // 2
                y = 200 + i * 60
                rect = pygame.Rect(x, y, text.get_width(), text.get_height())
                if rect.collidepoint(pos):
                    self.selected_option = i
                    self.handle_select()
                    break
        elif self.current_scene == Scene.COLLECTION:
            # 检查收藏类型切换
            types = ["Players", "Backgrounds", "Pipes"]
            for i, type_name in enumerate(types):
                x = 50 + i * 120
                y = 50
                text = self.small_font.render(type_name, True, (255, 255, 255))
                rect = pygame.Rect(x, y, text.get_width(), text.get_height())
                if rect.collidepoint(pos):
                    self.collection_type = types[i].lower()
                    break

    def start_game(self):
        # 获取选中的资源
        unlocked_players = self.save_manager.get_unlocked_players()
        unlocked_backgrounds = self.save_manager.get_unlocked_backgrounds()
        unlocked_pipes = self.save_manager.get_unlocked_pipes()
        
        # 设置游戏资源
        self.config.images.set_resources(
            self.selected_background,
            self.selected_player,
            self.selected_pipe
        )
        
        self.current_scene = Scene.GAME

    def draw(self):
        if self.current_scene == Scene.MAIN_MENU:
            self.draw_main_menu()
        elif self.current_scene == Scene.COLLECTION:
            self.draw_collection()
        elif self.current_scene == Scene.STATS:
            self.draw_stats()
        elif self.current_scene == Scene.GAME_OVER:
            pass  # 游戏结束画面由Flappy类处理

    def draw_main_menu(self):
        # 绘制背景
        self.config.screen.blit(self.config.images.background, (0, 0))
        self.config.screen.blit(self.config.images.base, (0, self.config.window.height - 112))
        
        # 绘制标题
        title_font = pygame.font.Font(None, 60)
        title = title_font.render("Flappy Bird", True, (255, 255, 0))
        title_shadow = title_font.render("Flappy Bird", True, (0, 0, 0))
        x = self.config.window.width // 2 - title.get_width() // 2
        y = 80
        self.config.screen.blit(title_shadow, (x + 2, y + 2))
        self.config.screen.blit(title, (x, y))
        
        # 绘制菜单选项
        for i, option in enumerate(self.menu_options):
            color = (255, 255, 0) if i == self.selected_option else (255, 255, 255)
            text = self.font.render(option, True, color)
            text_shadow = self.font.render(option, True, (0, 0, 0))
            x = self.config.window.width // 2 - text.get_width() // 2
            y = 200 + i * 60
            self.config.screen.blit(text_shadow, (x + 2, y + 2))
            self.config.screen.blit(text, (x, y))

    def draw_collection(self):
        # 绘制背景
        self.config.screen.blit(self.config.images.background, (0, 0))
        self.config.screen.blit(self.config.images.base, (0, self.config.window.height - 112))
        
        # 绘制收藏类型选项
        types = ["Players", "Backgrounds", "Pipes"]
        for i, type_name in enumerate(types):
            color = (255, 255, 0) if self.collection_type == types[i].lower() else (255, 255, 255)
            text = self.small_font.render(type_name, True, color)
            x = 50 + i * 120
            y = 50
            self.config.screen.blit(text, (x, y))
        
        # 绘制解锁的物品
        if self.collection_type == "players":
            self.draw_player_collection()
        elif self.collection_type == "backgrounds":
            self.draw_background_collection()
        elif self.collection_type == "pipes":
            self.draw_pipe_collection()
        
        # 绘制返回提示
        back_text = self.small_font.render("Press ESC to return", True, (200, 200, 200))
        self.config.screen.blit(back_text, (10, self.config.window.height - 30))

    def draw_player_collection(self):
        unlocked = self.save_manager.get_unlocked_players()
        for i, idx in enumerate(unlocked):
            x = 50 + i * 80
            y = 150
            
            # 绘制预览框
            if i == self.selected_player:
                pygame.draw.rect(self.config.screen, (255, 255, 0), (x - 5, y - 5, 60, 60), 3)
            
            # 绘制预览图
            preview = pygame.transform.scale(self.player_previews[idx], (50, 50))
            self.config.screen.blit(preview, (x, y))
            
            # 绘制解锁状态
            if idx in unlocked:
                status = "Unlocked"
            else:
                status = "Locked"
            status_text = self.small_font.render(status, True, (200, 200, 200))
            self.config.screen.blit(status_text, (x, y + 60))

    def draw_background_collection(self):
        unlocked = self.save_manager.get_unlocked_backgrounds()
        for i, idx in enumerate(unlocked):
            x = 50 + i * 120
            y = 150
            
            # 绘制预览框
            if i == self.selected_background:
                pygame.draw.rect(self.config.screen, (255, 255, 0), (x - 5, y - 5, 100, 178), 3)
            
            # 绘制预览图
            self.config.screen.blit(self.background_previews[idx], (x, y))
            
            # 绘制解锁状态
            if idx in unlocked:
                status = "Unlocked"
            else:
                status = "Locked"
            status_text = self.small_font.render(status, True, (200, 200, 200))
            self.config.screen.blit(status_text, (x, y + 190))

    def draw_pipe_collection(self):
        unlocked = self.save_manager.get_unlocked_pipes()
        for i, idx in enumerate(unlocked):
            x = 50 + i * 80
            y = 150
            
            # 绘制预览框
            if i == self.selected_pipe:
                pygame.draw.rect(self.config.screen, (255, 255, 0), (x - 5, y - 5, 40, 100), 3)
            
            # 绘制预览图
            self.config.screen.blit(self.pipe_previews[idx], (x, y))
            
            # 绘制解锁状态
            if idx in unlocked:
                status = "Unlocked"
            else:
                status = "Locked"
            status_text = self.small_font.render(status, True, (200, 200, 200))
            self.config.screen.blit(status_text, (x, y + 110))

    def draw_stats(self):
        # 绘制背景
        self.config.screen.blit(self.config.images.background, (0, 0))
        self.config.screen.blit(self.config.images.base, (0, self.config.window.height - 112))
        
        # 绘制标题
        title = self.font.render("Statistics", True, (255, 255, 0))
        x = self.config.window.width // 2 - title.get_width() // 2
        y = 80
        self.config.screen.blit(title, (x, y))
        
        # 绘制统计数据
        stats = [
            f"High Score: {self.save_manager.get_high_score()}",
            f"Total Games: {self.save_manager.get_total_games()}",
            f"Total Score: {self.save_manager.get_total_score()}",
            f"Average Score: {self.save_manager.get_average_score()}",
            f"Unlocked Players: {len(self.save_manager.get_unlocked_players())}/3",
            f"Unlocked Backgrounds: {len(self.save_manager.get_unlocked_backgrounds())}/2",
            f"Unlocked Pipes: {len(self.save_manager.get_unlocked_pipes())}/2"
        ]
        
        for i, stat in enumerate(stats):
            text = self.small_font.render(stat, True, (255, 255, 255))
            x = self.config.window.width // 2 - text.get_width() // 2
            y = 150 + i * 40
            self.config.screen.blit(text, (x, y))
        
        # 绘制返回提示
        back_text = self.small_font.render("Press ESC to return", True, (200, 200, 200))
        self.config.screen.blit(back_text, (10, self.config.window.height - 30))

    def draw_game_over(self, score, is_new_best=False):
        # 绘制背景
        self.config.screen.blit(self.config.images.background, (0, 0))
        self.config.screen.blit(self.config.images.base, (0, self.config.window.height - 112))
        
        # 绘制游戏结束文字
        game_over_text = self.font.render("Game Over", True, (255, 0, 0))
        x = self.config.window.width // 2 - game_over_text.get_width() // 2
        y = 100
        self.config.screen.blit(game_over_text, (x, y))
        
        # 绘制得分
        score_text = self.font.render(f"Score: {score}", True, (255, 255, 255))
        x = self.config.window.width // 2 - score_text.get_width() // 2
        y = 180
        self.config.screen.blit(score_text, (x, y))
        
        # 绘制最高分
        high_score_text = self.font.render(f"High Score: {self.save_manager.get_high_score()}", True, (255, 255, 255))
        x = self.config.window.width // 2 - high_score_text.get_width() // 2
        y = 230
        self.config.screen.blit(high_score_text, (x, y))
        
        # 绘制New Best特效
        if is_new_best:
            new_best_font = pygame.font.Font(None, 50)
            new_best_text = new_best_font.render("NEW BEST!", True, (255, 255, 0))
            new_best_shadow = new_best_font.render("NEW BEST!", True, (0, 0, 0))
            x = self.config.window.width // 2 - new_best_text.get_width() // 2
            y = 280
            self.config.screen.blit(new_best_shadow, (x + 2, y + 2))
            self.config.screen.blit(new_best_text, (x, y))
        
        # 绘制重新开始提示
        restart_text = self.small_font.render("Press SPACE to restart", True, (200, 200, 200))
        x = self.config.window.width // 2 - restart_text.get_width() // 2
        y = 350
        self.config.screen.blit(restart_text, (x, y))
        
        # 绘制返回菜单提示
        menu_text = self.small_font.render("Press ESC to return to menu", True, (200, 200, 200))
        x = self.config.window.width // 2 - menu_text.get_width() // 2
        y = 390
        self.config.screen.blit(menu_text, (x, y))