"""
UI模块
包含游戏界面的各种UI元素
"""
import pygame
from src.config import *
from src.utils.game_utils import draw_text, get_available_font


class UI:
    """游戏UI类"""
    def __init__(self):
        # 获取可用字体名称
        font_name = get_available_font()
        if font_name:
            self.font = pygame.font.SysFont(font_name, 24)
            self.small_font = pygame.font.SysFont(font_name, 18)
            self.large_font = pygame.font.SysFont(font_name, 36)
        else:
            # 如果没有找到中文字体，使用默认字体
            self.font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 18)
            self.large_font = pygame.font.Font(None, 36)
            
        self.score = 0
        self.lives = INITIAL_LIVES
        self.level = 1
        self.particles = []
        
    def update_score(self, points):
        """更新分数"""
        self.score += points
        
    def update_lives(self, lives):
        """更新生命值"""
        self.lives = lives
        
    def update_level(self, level):
        """更新关卡"""
        self.level = level
        
    def draw_hud(self, screen):
        """绘制HUD（抬头显示）"""
        # 绘制分数
        draw_text(screen, "Score: {}".format(self.score), self.font, WHITE, (20, 20))
        
        # 绘制生命值
        draw_text(screen, "Lives: {}".format(self.lives), self.font, WHITE, (20, 50))
        
        # 绘制关卡
        draw_text(screen, "Level: {}".format(self.level), self.font, WHITE, (20, 80))
        
        # 绘制生命条
        pygame.draw.rect(screen, RED, (SCREEN_WIDTH - 220, 20, 200, 20))
        pygame.draw.rect(screen, GREEN, (SCREEN_WIDTH - 220, 20, self.lives * 40, 20))
        pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH - 220, 20, 200, 20), 2)
        
    def draw_start_screen(self, screen):
        """绘制开始界面"""
        screen.fill(BLACK)
        
        # 标题
        draw_text(screen, "PIXEL PLATFORMER", self.large_font, WHITE, (SCREEN_WIDTH//2, 150), center=True)
        
        # 说明
        instructions = [
            "Use Arrow Keys or A/D to Move",
            "Use Space, W or Up Arrow to Jump",
            "Collect coins and reach the green goal",
            "Avoid enemies or lose health",
            "",
            "Press SPACE to Start",
            "Press ESC to Quit"
        ]
        
        y = 250
        for line in instructions:
            draw_text(screen, line, self.font, WHITE, (SCREEN_WIDTH//2, y), center=True)
            y += 30
            
    def draw_game_over_screen(self, screen, win=False):
        """绘制游戏结束界面"""
        screen.fill(BLACK)
        
        if win:
            title = "YOU WIN!"
            color = GREEN
        else:
            title = "GAME OVER"
            color = RED
            
        # 标题
        draw_text(screen, title, self.large_font, color, (SCREEN_WIDTH//2, 200), center=True)
        
        # 分数
        draw_text(screen, "Final Score: {}".format(self.score), self.font, WHITE, (SCREEN_WIDTH//2, 280), center=True)
        
        # 选项
        draw_text(screen, "Press SPACE to Play Again", self.font, WHITE, (SCREEN_WIDTH//2, 350), center=True)
        draw_text(screen, "Press ESC to Quit", self.font, WHITE, (SCREEN_WIDTH//2, 380), center=True)
        
    def draw_pause_screen(self, screen):
        """绘制暂停界面"""
        # 半透明覆盖层
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # 暂停文本
        draw_text(screen, "PAUSED", self.large_font, WHITE, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50), center=True)
        draw_text(screen, "Press P to Resume", self.font, WHITE, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20), center=True)
        draw_text(screen, "Press ESC to Quit", self.font, WHITE, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50), center=True)
        
    def draw_level_complete_screen(self, screen):
        """绘制关卡完成界面"""
        # 半透明覆盖层
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # 完成文本
        draw_text(screen, "LEVEL COMPLETE!", self.large_font, GREEN, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50), center=True)
        draw_text(screen, "Score: {}".format(self.score), self.font, WHITE, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20), center=True)
        draw_text(screen, "Press SPACE to Continue", self.font, WHITE, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50), center=True)
        
    def add_particles(self, pos, color, count=10):
        """添加粒子效果"""
        for _ in range(count):
            particle = {
                'pos': list(pos),
                'vel': [pygame.math.Vector2(pygame.math.Vector2().from_polar((random.randint(1, 5), random.randint(0, 360)))).x,
                        pygame.math.Vector2(pygame.math.Vector2().from_polar((random.randint(1, 5), random.randint(0, 360)))).y],
                'color': color,
                'life': random.randint(20, 40)
            }
            self.particles.append(particle)
            
    def update_particles(self):
        """更新粒子效果"""
        for particle in self.particles[:]:
            particle['pos'][0] += particle['vel'][0]
            particle['pos'][1] += particle['vel'][1]
            particle['vel'][1] += 0.2  # 重力
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
                
    def draw_particles(self, screen):
        """绘制粒子效果"""
        for particle in self.particles:
            alpha = int(255 * (particle['life'] / 40))
            size = max(1, int(5 * (particle['life'] / 40)))
            pygame.draw.circle(screen, particle['color'], (int(particle['pos'][0]), int(particle['pos'][1])), size)