"""
关卡模块
包含关卡设计和加载逻辑
"""
import pygame
import random
from src.entities.game_entities import Platform, Enemy, Coin, Goal, PowerUp
from src.config import *


class Level:
    """关卡类"""
    def __init__(self, level_num=1):
        self.level_num = level_num
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.goal = None
        self.create_level()
        
    def create_level(self):
        """根据关卡号创建关卡"""
        if self.level_num == 1:
            self.create_level_1()
        elif self.level_num == 2:
            self.create_level_2()
        elif self.level_num == 3:
            self.create_level_3()
        else:
            # 随机生成关卡
            self.create_random_level()
            
    def create_level_1(self):
        """创建第一关 - 简单的入门关卡"""
        # 地面
        self.platforms.add(Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40))
        
        # 平台
        self.platforms.add(Platform(200, SCREEN_HEIGHT - 150, 150, 20))
        self.platforms.add(Platform(400, SCREEN_HEIGHT - 250, 150, 20))
        self.platforms.add(Platform(600, SCREEN_HEIGHT - 200, 150, 20))
        self.platforms.add(Platform(300, SCREEN_HEIGHT - 350, 100, 20))
        
        # 敌人
        self.enemies.add(Enemy(250, SCREEN_HEIGHT - 175, 100, 1, "basic"))
        self.enemies.add(Enemy(450, SCREEN_HEIGHT - 275, 100, 1, "basic"))
        
        # 金币
        self.coins.add(Coin(250, SCREEN_HEIGHT - 200))
        self.coins.add(Coin(300, SCREEN_HEIGHT - 200))
        self.coins.add(Coin(450, SCREEN_HEIGHT - 300))
        self.coins.add(Coin(500, SCREEN_HEIGHT - 300))
        self.coins.add(Coin(650, SCREEN_HEIGHT - 250))
        self.coins.add(Coin(700, SCREEN_HEIGHT - 250))
        
        # 道具
        self.powerups.add(PowerUp(350, SCREEN_HEIGHT - 400, "health"))
        
        # 终点
        self.goal = Goal(700, SCREEN_HEIGHT - 260)
        
    def create_level_2(self):
        """创建第二关 - 中等难度"""
        # 地面
        self.platforms.add(Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40))
        
        # 平台 - 更复杂的布局
        self.platforms.add(Platform(150, SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.add(Platform(300, SCREEN_HEIGHT - 220, 100, 20))
        self.platforms.add(Platform(450, SCREEN_HEIGHT - 150, 100, 20))
        self.platforms.add(Platform(600, SCREEN_HEIGHT - 280, 150, 20))
        self.platforms.add(Platform(200, SCREEN_HEIGHT - 350, 100, 20))
        self.platforms.add(Platform(350, SCREEN_HEIGHT - 400, 100, 20))
        self.platforms.add(Platform(500, SCREEN_HEIGHT - 350, 100, 20))
        
        # 敌人 - 包含不同类型
        self.enemies.add(Enemy(180, SCREEN_HEIGHT - 175, 60, 1.5, "fast"))
        self.enemies.add(Enemy(330, SCREEN_HEIGHT - 245, 60, 1, "basic"))
        self.enemies.add(Enemy(480, SCREEN_HEIGHT - 175, 60, 0.8, "strong"))
        self.enemies.add(Enemy(650, SCREEN_HEIGHT - 305, 100, 1.2, "basic"))
        
        # 金币
        for x in range(180, 230, 20):
            self.coins.add(Coin(x, SCREEN_HEIGHT - 200))
        for x in range(330, 380, 20):
            self.coins.add(Coin(x, SCREEN_HEIGHT - 270))
        for x in range(480, 530, 20):
            self.coins.add(Coin(x, SCREEN_HEIGHT - 200))
        for x in range(650, 730, 20):
            self.coins.add(Coin(x, SCREEN_HEIGHT - 330))
            
        # 道具
        self.powerups.add(PowerUp(250, SCREEN_HEIGHT - 400, "speed"))
        self.powerups.add(PowerUp(400, SCREEN_HEIGHT - 450, "jump"))
        
        # 终点
        self.goal = Goal(700, SCREEN_HEIGHT - 340)
        
    def create_level_3(self):
        """创建第三关 - 高难度"""
        # 地面
        self.platforms.add(Platform(0, SCREEN_HEIGHT - 40, 100, 40))
        self.platforms.add(Platform(SCREEN_WIDTH - 100, SCREEN_HEIGHT - 40, 100, 40))
        
        # 平台 - 挑战性布局
        platforms_data = [
            (150, SCREEN_HEIGHT - 150, 80, 20),
            (280, SCREEN_HEIGHT - 220, 80, 20),
            (410, SCREEN_HEIGHT - 290, 80, 20),
            (540, SCREEN_HEIGHT - 220, 80, 20),
            (200, SCREEN_HEIGHT - 350, 80, 20),
            (330, SCREEN_HEIGHT - 420, 80, 20),
            (460, SCREEN_HEIGHT - 350, 80, 20),
            (590, SCREEN_HEIGHT - 420, 80, 20),
            (720, SCREEN_HEIGHT - 350, 80, 20)
        ]
        
        for x, y, w, h in platforms_data:
            self.platforms.add(Platform(x, y, w, h))
            
        # 敌人 - 更多更强
        self.enemies.add(Enemy(170, SCREEN_HEIGHT - 175, 40, 1.8, "fast"))
        self.enemies.add(Enemy(300, SCREEN_HEIGHT - 245, 40, 1.2, "basic"))
        self.enemies.add(Enemy(430, SCREEN_HEIGHT - 315, 40, 1.5, "fast"))
        self.enemies.add(Enemy(560, SCREEN_HEIGHT - 245, 40, 1, "strong"))
        self.enemies.add(Enemy(220, SCREEN_HEIGHT - 375, 40, 1.3, "basic"))
        self.enemies.add(Enemy(350, SCREEN_HEIGHT - 445, 40, 1.6, "fast"))
        self.enemies.add(Enemy(480, SCREEN_HEIGHT - 375, 40, 0.9, "strong"))
        self.enemies.add(Enemy(610, SCREEN_HEIGHT - 445, 40, 1.4, "basic"))
        self.enemies.add(Enemy(740, SCREEN_HEIGHT - 375, 40, 1.7, "fast"))
        
        # 金币 - 更分散
        coins_data = [
            (170, SCREEN_HEIGHT - 200),
            (220, SCREEN_HEIGHT - 200),
            (300, SCREEN_HEIGHT - 270),
            (350, SCREEN_HEIGHT - 270),
            (430, SCREEN_HEIGHT - 340),
            (480, SCREEN_HEIGHT - 340),
            (560, SCREEN_HEIGHT - 270),
            (610, SCREEN_HEIGHT - 270),
            (220, SCREEN_HEIGHT - 400),
            (270, SCREEN_HEIGHT - 400),
            (350, SCREEN_HEIGHT - 470),
            (400, SCREEN_HEIGHT - 470),
            (480, SCREEN_HEIGHT - 400),
            (530, SCREEN_HEIGHT - 400),
            (610, SCREEN_HEIGHT - 470),
            (660, SCREEN_HEIGHT - 470),
            (740, SCREEN_HEIGHT - 400),
            (790, SCREEN_HEIGHT - 400)
        ]
        
        for x, y in coins_data:
            self.coins.add(Coin(x, y))
            
        # 道具
        self.powerups.add(PowerUp(250, SCREEN_HEIGHT - 450, "health"))
        self.powerups.add(PowerUp(400, SCREEN_HEIGHT - 520, "speed"))
        self.powerups.add(PowerUp(550, SCREEN_HEIGHT - 520, "jump"))
        self.powerups.add(PowerUp(700, SCREEN_HEIGHT - 450, "health"))
        
        # 终点
        self.goal = Goal(750, SCREEN_HEIGHT - 410)
        
    def create_random_level(self):
        """创建随机生成的关卡"""
        # 地面
        self.platforms.add(Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40))
        
        # 随机生成平台
        num_platforms = 5 + self.level_num
        for i in range(num_platforms):
            x = random.randint(100, SCREEN_WIDTH - 200)
            y = random.randint(150, SCREEN_HEIGHT - 100)
            width = random.randint(80, 150)
            self.platforms.add(Platform(x, y, width, 20))
            
        # 随机生成敌人
        num_enemies = 3 + self.level_num
        for i in range(num_enemies):
            x = random.randint(100, SCREEN_WIDTH - 150)
            y = random.randint(150, SCREEN_HEIGHT - 150)
            enemy_type = random.choice(["basic", "fast", "strong"])
            move_range = random.randint(50, 150)
            speed = random.uniform(0.8, 1.5)
            self.enemies.add(Enemy(x, y, move_range, speed, enemy_type))
            
        # 随机生成金币
        num_coins = 10 + self.level_num * 2
        for i in range(num_coins):
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(100, SCREEN_HEIGHT - 150)
            self.coins.add(Coin(x, y))
            
        # 随机生成道具
        num_powerups = 1 + self.level_num // 2
        for i in range(num_powerups):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(150, SCREEN_HEIGHT - 200)
            power_type = random.choice(["health", "speed", "jump"])
            self.powerups.add(PowerUp(x, y, power_type))
            
        # 终点
        self.goal = Goal(SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100)