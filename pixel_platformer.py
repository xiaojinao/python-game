import pygame
import sys
import random

# 初始化Pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GRAVITY = 0.8
PLAYER_JUMP = -15
PLAYER_SPEED = 5

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)

class Player(pygame.sprite.Sprite):
    """玩家角色类"""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 40))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = SCREEN_HEIGHT - 100
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.health = 3
        
        # 添加按键状态跟踪
        self.keys_pressed = {
            pygame.K_LEFT: False,
            pygame.K_RIGHT: False,
            pygame.K_a: False,
            pygame.K_d: False,
            pygame.K_SPACE: False,
            pygame.K_UP: False,
            pygame.K_w: False
        }
        
    def handle_event(self, event):
        """处理键盘事件"""
        if event.type == pygame.KEYDOWN:
            if event.key in self.keys_pressed:
                self.keys_pressed[event.key] = True
        elif event.type == pygame.KEYUP:
            if event.key in self.keys_pressed:
                self.keys_pressed[event.key] = False
        
    def update(self, platforms):
        """更新玩家状态"""
        # 处理输入 - 使用事件跟踪的按键状态
        self.vel_x = 0
        
        # 检查左右移动
        if self.keys_pressed[pygame.K_LEFT] or self.keys_pressed[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
        if self.keys_pressed[pygame.K_RIGHT] or self.keys_pressed[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True
            
        # 检查跳跃
        if (self.keys_pressed[pygame.K_SPACE] or self.keys_pressed[pygame.K_UP] or self.keys_pressed[pygame.K_w]) and self.on_ground:
            self.vel_y = PLAYER_JUMP
            
        # 应用重力
        self.vel_y += GRAVITY
        if self.vel_y > 20:
            self.vel_y = 20  # 限制最大下落速度
            
        # 更新位置
        self.rect.x += self.vel_x
        self.check_collisions_x(platforms)
        
        self.rect.y += self.vel_y
        self.on_ground = False
        self.check_collisions_y(platforms)
        
        # 防止玩家离开屏幕
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            
    def check_collisions_x(self, platforms):
        """检查水平碰撞"""
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:  # 向右移动
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:  # 向左移动
                    self.rect.left = platform.rect.right
                    
    def check_collisions_y(self, platforms):
        """检查垂直碰撞"""
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:  # 下落
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:  # 上升
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

class Platform(pygame.sprite.Sprite):
    """平台类"""
    def __init__(self, x, y, width, height, color=BROWN):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Enemy(pygame.sprite.Sprite):
    """敌人类"""
    def __init__(self, x, y, move_range=100, speed=2):
        super().__init__()
        self.image = pygame.Surface((25, 25))
        self.image.fill(PURPLE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_x = x
        self.move_range = move_range
        self.speed = speed
        self.direction = 1  # 1为右，-1为左
        
    def update(self):
        """更新敌人位置"""
        self.rect.x += self.speed * self.direction
        
        # 到达移动范围边缘时改变方向
        if abs(self.rect.x - self.start_x) > self.move_range:
            self.direction *= -1

class Coin(pygame.sprite.Sprite):
    """金币收集品类"""
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.animation_counter = 0
        
    def update(self):
        """更新金币动画"""
        self.animation_counter += 1
        # 简单的缩放动画效果
        if self.animation_counter % 20 < 10:
            scale = 1.0
        else:
            scale = 0.8
        self.image = pygame.transform.scale(self.image, (int(20 * scale), int(20 * scale)))

class Goal(pygame.sprite.Sprite):
    """终点类"""
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.animation_counter = 0
        
    def update(self):
        """更新终点动画"""
        self.animation_counter += 1
        # 闪烁效果
        if self.animation_counter % 30 < 15:
            self.image.fill(GREEN)
        else:
            self.image.fill((0, 200, 0))

class Game:
    """游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("像素闯关游戏")
        self.clock = pygame.time.Clock()
        self.running = True
        # 获取系统中可用的字体
        available_fonts = pygame.font.get_fonts()
        print("可用字体列表:", available_fonts[:10])  # 只打印前10个字体，避免输出过多
        
        # 尝试使用支持中文的字体
        chinese_fonts = ["microsoftyahei", "simhei", "simsun", "kaiti", "fangsong"]
        font_found = False
        
        for font_name in chinese_fonts:
            if font_name in available_fonts:
                self.font = pygame.font.SysFont(font_name, 36)
                self.small_font = pygame.font.SysFont(font_name, 24)
                print(f"使用字体: {font_name}")
                font_found = True
                break
        
        if not font_found:
            # 如果没有找到中文字体，使用默认字体
            self.font = pygame.font.SysFont(None, 36)
            self.small_font = pygame.font.SysFont(None, 24)
            print("未找到中文字体，使用默认字体")
        
        # 游戏状态
        self.current_level = 1
        self.score = 0
        self.game_state = "playing"  # playing, game_over, level_complete
        
        # 精灵组
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        
        # 创建玩家
        self.player = Player()
        self.all_sprites.add(self.player)
        
        # 创建关卡
        self.create_level(self.current_level)
        
    def create_level(self, level):
        """创建关卡"""
        # 清空现有精灵组（保留玩家）
        self.platforms.empty()
        self.enemies.empty()
        self.coins.empty()
        
        # 地面
        ground = Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40)
        self.platforms.add(ground)
        self.all_sprites.add(ground)
        
        if level == 1:
            # 第一关 - 简单平台
            platforms_data = [
                (200, 500, 100, 20),
                (400, 450, 100, 20),
                (300, 350, 150, 20),
                (550, 400, 100, 20),
                (650, 300, 100, 20),
            ]
            
            enemies_data = [
                (250, 475, 80, 2),
                (350, 325, 100, 1),
            ]
            
            coins_data = [
                (230, 470),
                (430, 420),
                (350, 320),
                (370, 320),
                (390, 320),
                (570, 370),
                (670, 270),
            ]
            
            goal_pos = (700, 240)
            
        elif level == 2:
            # 第二关 - 中等难度
            platforms_data = [
                (150, 500, 80, 20),
                (300, 450, 80, 20),
                (450, 400, 80, 20),
                (200, 350, 100, 20),
                (350, 300, 100, 20),
                (500, 250, 100, 20),
                (650, 350, 80, 20),
            ]
            
            enemies_data = [
                (170, 475, 60, 2),
                (320, 425, 60, 1),
                (470, 375, 60, 2),
                (220, 325, 80, 1),
                (370, 275, 80, 2),
                (670, 325, 60, 1),
            ]
            
            coins_data = [
                (170, 470),
                (190, 470),
                (320, 420),
                (340, 420),
                (470, 370),
                (490, 370),
                (220, 320),
                (240, 320),
                (260, 320),
                (370, 270),
                (390, 270),
                (410, 270),
                (670, 320),
            ]
            
            goal_pos = (680, 290)
            
        else:
            # 第三关及以上 - 随机生成
            platforms_data = []
            enemies_data = []
            coins_data = []
            
            # 生成随机平台
            for i in range(7 + level):
                x = random.randint(100, SCREEN_WIDTH - 150)
                y = random.randint(150, SCREEN_HEIGHT - 100)
                width = random.randint(60, 120)
                platforms_data.append((x, y, width, 20))
            
            # 生成敌人
            for i in range(3 + level):
                x = random.randint(150, SCREEN_WIDTH - 150)
                y = random.randint(150, SCREEN_HEIGHT - 150)
                move_range = random.randint(40, 100)
                speed = random.randint(1, 3)
                enemies_data.append((x, y, move_range, speed))
            
            # 生成金币
            for i in range(10 + level * 2):
                x = random.randint(100, SCREEN_WIDTH - 100)
                y = random.randint(100, SCREEN_HEIGHT - 100)
                coins_data.append((x, y))
            
            goal_pos = (SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100)
        
        # 创建平台
        for x, y, width, height in platforms_data:
            platform = Platform(x, y, width, height)
            self.platforms.add(platform)
            self.all_sprites.add(platform)
        
        # 创建敌人
        for x, y, move_range, speed in enemies_data:
            enemy = Enemy(x, y, move_range, speed)
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
        
        # 创建金币
        for x, y in coins_data:
            coin = Coin(x, y)
            self.coins.add(coin)
            self.all_sprites.add(coin)
        
        # 创建终点
        self.goal = Goal(goal_pos[0], goal_pos[1])
        self.all_sprites.add(self.goal)
        
        # 重置玩家位置
        self.player.rect.x = 100
        self.player.rect.y = SCREEN_HEIGHT - 100
        self.player.vel_y = 0
        
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r and self.game_state != "playing":
                    self.reset_game()
                elif event.key == pygame.K_SPACE and self.game_state == "level_complete":
                    # 在关卡完成界面按空格继续下一关
                    self.current_level += 1
                    self.game_state = "playing"
                    self.create_level(self.current_level)
                    
            # 将键盘事件传递给玩家对象
            self.player.handle_event(event)
                    
    def reset_game(self):
        """重置游戏"""
        self.current_level = 1
        self.score = 0
        self.player.health = 3
        self.game_state = "playing"
        self.create_level(self.current_level)
        
    def update(self):
        """更新游戏状态"""
        if self.game_state == "playing":
            # 更新玩家
            self.player.update(self.platforms)
            
            # 更新敌人
            self.enemies.update()
            
            # 更新金币
            self.coins.update()
            
            # 更新终点
            self.goal.update()
            
            # 检查玩家与敌人的碰撞
            enemy_hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
            if enemy_hits:
                self.player.health -= 1
                if self.player.health <= 0:
                    self.game_state = "game_over"
                else:
                    # 重置玩家位置
                    self.player.rect.x = 100
                    self.player.rect.y = SCREEN_HEIGHT - 100
                    self.player.vel_y = 0
            
            # 检查玩家与金币的碰撞
            coin_hits = pygame.sprite.spritecollide(self.player, self.coins, True)
            for coin in coin_hits:
                self.score += 10
            
            # 检查玩家是否到达终点
            if pygame.sprite.collide_rect(self.player, self.goal):
                self.game_state = "level_complete"
                
    def draw(self):
        """绘制游戏画面"""
        # 背景
        self.screen.fill(BLUE)
        
        # 绘制所有精灵
        self.all_sprites.draw(self.screen)
        
        # 绘制UI
        self.draw_ui()
        
        # 绘制游戏状态信息
        if self.game_state == "game_over":
            self.draw_game_over()
        elif self.game_state == "level_complete":
            self.draw_level_complete()
            
        pygame.display.flip()
        
    def draw_ui(self):
        """绘制UI元素"""
        # 生命值
        health_text = self.font.render(f"生命: {self.player.health}", True, WHITE)
        self.screen.blit(health_text, (10, 10))
        
        # 分数
        score_text = self.font.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 50))
        
        # 关卡
        level_text = self.font.render(f"关卡: {self.current_level}", True, WHITE)
        self.screen.blit(level_text, (10, 90))
        
        # 操作提示
        controls_text = self.small_font.render("方向键/WASD: 移动  空格/上键/W: 跳跃  R: 重新开始", True, WHITE)
        self.screen.blit(controls_text, (SCREEN_WIDTH // 2 - controls_text.get_width() // 2, SCREEN_HEIGHT - 30))
        
        # 调试信息 - 显示当前按下的键
        debug_y = 130
        debug_text = self.small_font.render("调试信息:", True, WHITE)
        self.screen.blit(debug_text, (10, debug_y))
        debug_y += 25
        
        if self.player.keys_pressed[pygame.K_LEFT] or self.player.keys_pressed[pygame.K_a]:
            key_text = self.small_font.render("左移: 按下", True, GREEN)
        else:
            key_text = self.small_font.render("左移: 未按下", True, RED)
        self.screen.blit(key_text, (10, debug_y))
        debug_y += 25
        
        if self.player.keys_pressed[pygame.K_RIGHT] or self.player.keys_pressed[pygame.K_d]:
            key_text = self.small_font.render("右移: 按下", True, GREEN)
        else:
            key_text = self.small_font.render("右移: 未按下", True, RED)
        self.screen.blit(key_text, (10, debug_y))
        debug_y += 25
        
        if self.player.keys_pressed[pygame.K_SPACE] or self.player.keys_pressed[pygame.K_UP] or self.player.keys_pressed[pygame.K_w]:
            key_text = self.small_font.render("跳跃: 按下", True, GREEN)
        else:
            key_text = self.small_font.render("跳跃: 未按下", True, RED)
        self.screen.blit(key_text, (10, debug_y))
        
    def draw_game_over(self):
        """绘制游戏结束画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font.render("游戏结束!", True, RED)
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        score_text = self.font.render(f"最终分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        restart_text = self.small_font.render("按 R 重新开始", True, WHITE)
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
        
    def draw_level_complete(self):
        """绘制关卡完成画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        complete_text = self.font.render(f"关卡 {self.current_level} 完成!", True, GREEN)
        self.screen.blit(complete_text, (SCREEN_WIDTH // 2 - complete_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        score_text = self.font.render(f"当前分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        continue_text = self.small_font.render("按空格继续下一关", True, WHITE)
        self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
        
        # 检查是否按下空格继续下一关
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.current_level += 1
            self.game_state = "playing"
            self.create_level(self.current_level)
        
    def run(self):
        """运行游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

# 主程序
if __name__ == "__main__":
    game = Game()
    game.run()