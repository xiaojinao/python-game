"""
游戏主模块
包含游戏的主要逻辑和循环
"""
import pygame
import sys
import random
from src.config import *
from src.entities.player import Player
from src.levels.level import Level
from src.ui.ui import UI
from src.utils.game_utils import load_sound, create_particle_effect, update_particles, draw_particles, load_image


class Game:
    """游戏主类"""
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pixel Platformer")
        self.clock = pygame.time.Clock()
        
        # 加载背景图像
        self.background_image = load_image("background.svg")
        # 缩放背景图像以适应屏幕
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # 游戏状态
        self.game_state = "START_SCREEN"
        self.running = True
        self.paused = False
        
        # 游戏对象
        self.player = Player()
        self.ui = UI()
        self.level = None
        self.current_level = 1
        
        # 粒子效果
        self.particles = []
        
        # 尝试加载音效
        self.jump_sound = None
        self.coin_sound = None
        self.hurt_sound = None
        self.win_sound = None
        self.load_sounds()
        
    def load_sounds(self):
        """加载游戏音效"""
        try:
            self.jump_sound = load_sound("jump.wav")
            self.coin_sound = load_sound("coin.wav")
            self.hurt_sound = load_sound("hurt.wav")
            self.win_sound = load_sound("win.wav")
        except:
            print("无法加载音效文件，游戏将静音运行")
            
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == "PLAYING":
                        self.paused = True
                        self.game_state = "PAUSED"
                    elif self.game_state == "PAUSED":
                        self.paused = False
                        self.game_state = "PLAYING"
                    else:
                        self.running = False
                        
                if event.key == pygame.K_p:
                    if self.game_state == "PLAYING":
                        self.paused = True
                        self.game_state = "PAUSED"
                    elif self.game_state == "PAUSED":
                        self.paused = False
                        self.game_state = "PLAYING"
                        
                if self.game_state == "START_SCREEN":
                    if event.key == pygame.K_SPACE:
                        self.start_new_game()
                        
                if self.game_state == "PLAYING":
                    self.player.handle_event(event)
                    
                if self.game_state == "LEVEL_COMPLETE":
                    if event.key == pygame.K_SPACE:
                        self.next_level()
                        
                if self.game_state == "GAME_OVER":
                    if event.key == pygame.K_SPACE:
                        self.start_new_game()
                        
            if event.type == pygame.KEYUP:
                if self.game_state == "PLAYING":
                    self.player.handle_event(event)
                    
    def start_new_game(self):
        """开始新游戏"""
        self.game_state = "PLAYING"
        self.current_level = 1
        self.level = Level(self.current_level)
        self.player.reset()
        self.ui.score = 0
        self.ui.lives = INITIAL_LIVES
        self.ui.level = self.current_level
        self.particles = []
        
    def next_level(self):
        """进入下一关"""
        self.current_level += 1
        if self.current_level > MAX_LEVELS:
            self.game_state = "GAME_OVER"
            if self.win_sound:
                self.win_sound.play()
        else:
            self.level = Level(self.current_level)
            self.player.reset()
            self.ui.level = self.current_level
            self.game_state = "PLAYING"
            
    def update(self):
        """更新游戏状态"""
        if self.game_state == "PLAYING":
            # 更新玩家
            self.player.update(self.level.platforms)
            
            # 更新敌人
            self.level.enemies.update()
            
            # 更新金币
            self.level.coins.update()
            
            # 更新道具
            self.level.powerups.update()
            
            # 更新终点
            if self.level.goal:
                self.level.goal.update()
                
            # 更新粒子效果
            update_particles(self.particles)
            self.ui.update_particles()
            
            # 检查碰撞
            self.check_collisions()
            
            # 检查游戏状态
            self.check_game_state()
            
    def check_collisions(self):
        """检查碰撞"""
        # 玩家与敌人碰撞
        enemy_hits = pygame.sprite.spritecollide(self.player, self.level.enemies, False)
        for enemy in enemy_hits:
            if self.player.take_damage():
                self.ui.lives -= 1
                if self.hurt_sound:
                    self.hurt_sound.play()
                # 添加伤害粒子效果
                self.particles.extend(create_particle_effect(self.player.rect.center, RED, 20))
                if self.ui.lives <= 0:
                    self.game_state = "GAME_OVER"
            else:
                # 重置玩家位置
                self.player.reset()
                
        # 玩家与金币碰撞
        coin_hits = pygame.sprite.spritecollide(self.player, self.level.coins, True)
        for coin in coin_hits:
            self.ui.update_score(coin.value)
            if self.coin_sound:
                self.coin_sound.play()
            # 添加收集粒子效果
            self.particles.extend(create_particle_effect(coin.rect.center, YELLOW, 15))
            
        # 玩家与道具碰撞
        powerup_hits = pygame.sprite.spritecollide(self.player, self.level.powerups, True)
        for powerup in powerup_hits:
            self.apply_powerup(powerup.power_type)
            # 添加道具粒子效果
            self.particles.extend(create_particle_effect(powerup.rect.center, WHITE, 20))
            
        # 玩家与终点碰撞
        if self.level.goal and self.player.rect.colliderect(self.level.goal.rect):
            self.game_state = "LEVEL_COMPLETE"
            self.ui.update_score(100 * self.current_level)  # 关卡奖励分数
            # 添加过关粒子效果
            self.particles.extend(create_particle_effect(self.player.rect.center, GREEN, 30))
            
        # 检查玩家是否掉出屏幕
        if self.player.rect.top > SCREEN_HEIGHT:
            self.ui.lives -= 1
            if self.ui.lives <= 0:
                self.game_state = "GAME_OVER"
            else:
                self.player.reset()
                
    def apply_powerup(self, power_type):
        """应用道具效果"""
        if power_type == "health":
            self.player.health = min(self.player.health + 1, INITIAL_HEALTH)
            self.ui.lives = min(self.ui.lives + 1, INITIAL_LIVES)
        elif power_type == "speed":
            # 临时增加速度效果
            pass  # 可以在Player类中实现临时速度提升
        elif power_type == "jump":
            # 临时增加跳跃力效果
            pass  # 可以在Player类中实现临时跳跃提升
            
    def check_game_state(self):
        """检查游戏状态"""
        # 更新UI显示的生命值
        self.ui.update_lives(self.player.health)
        
    def draw(self):
        """绘制游戏画面"""
        # 清屏
        self.screen.fill(BLACK)
        
        # 绘制背景图像
        self.screen.blit(self.background_image, (0, 0))
        
        if self.game_state == "START_SCREEN":
            self.ui.draw_start_screen(self.screen)
        elif self.game_state == "PLAYING":
            # 绘制游戏对象
            self.level.platforms.draw(self.screen)
            self.level.coins.draw(self.screen)
            self.level.powerups.draw(self.screen)
            self.level.enemies.draw(self.screen)
            if self.level.goal:
                self.screen.blit(self.level.goal.image, self.level.goal.rect)
            self.screen.blit(self.player.image, self.player.rect)
            
            # 绘制粒子效果
            draw_particles(self.screen, self.particles)
            self.ui.draw_particles(self.screen)
            
            # 绘制UI
            self.ui.draw_hud(self.screen)
            
        elif self.game_state == "PAUSED":
            # 先绘制游戏画面
            self.level.platforms.draw(self.screen)
            self.level.coins.draw(self.screen)
            self.level.powerups.draw(self.screen)
            self.level.enemies.draw(self.screen)
            if self.level.goal:
                self.screen.blit(self.level.goal.image, self.level.goal.rect)
            self.screen.blit(self.player.image, self.player.rect)
            
            # 绘制粒子效果
            draw_particles(self.screen, self.particles)
            self.ui.draw_particles(self.screen)
            
            # 绘制UI
            self.ui.draw_hud(self.screen)
            
            # 绘制暂停界面
            self.ui.draw_pause_screen(self.screen)
            
        elif self.game_state == "LEVEL_COMPLETE":
            # 先绘制游戏画面
            self.level.platforms.draw(self.screen)
            self.level.coins.draw(self.screen)
            self.level.powerups.draw(self.screen)
            self.level.enemies.draw(self.screen)
            if self.level.goal:
                self.screen.blit(self.level.goal.image, self.level.goal.rect)
            self.screen.blit(self.player.image, self.player.rect)
            
            # 绘制粒子效果
            draw_particles(self.screen, self.particles)
            self.ui.draw_particles(self.screen)
            
            # 绘制UI
            self.ui.draw_hud(self.screen)
            
            # 绘制关卡完成界面
            self.ui.draw_level_complete_screen(self.screen)
            
        elif self.game_state == "GAME_OVER":
            # 判断是胜利还是失败
            win = self.current_level > MAX_LEVELS
            self.ui.draw_game_over_screen(self.screen, win)
            
        # 更新显示
        pygame.display.flip()
        
    def run(self):
        """运行游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()