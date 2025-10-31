"""
游戏实体模块
包含平台、敌人、金币和终点等实体类
"""
import pygame
import random
from src.config import *
from src.utils.game_utils import load_image


class Platform(pygame.sprite.Sprite):
    """平台类"""
    def __init__(self, x, y, width, height, color=BROWN, platform_type="stone"):
        super().__init__()
        self.platform_type = platform_type
        
        # 尝试加载平台图像
        try:
            if platform_type == "grass":
                self.original_image = load_image("platform_grass.svg")
            else:
                self.original_image = load_image("platform_stone.svg")
            self.image = pygame.transform.scale(self.original_image, (width, height))
        except:
            # 如果加载失败，使用简单的矩形
            self.image = pygame.Surface((width, height))
            if platform_type == "grass":
                self.image.fill((124, 179, 66))  # 草绿色
            else:
                self.image.fill(color)  # 默认棕色
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Enemy(pygame.sprite.Sprite):
    """敌人类"""
    def __init__(self, x, y, move_range=DEFAULT_ENEMY_RANGE, speed=DEFAULT_ENEMY_SPEED, enemy_type="basic"):
        super().__init__()
        self.enemy_type = enemy_type
        self.move_range = move_range
        self.speed = speed
        self.direction = 1  # 1为右，-1为左
        self.animation_counter = 0
        
        # 尝试加载敌人图像
        try:
            if enemy_type == "basic":
                self.original_image = load_image("enemy_basic.svg")
                self.damage = 1
            elif enemy_type == "fast":
                self.original_image = load_image("enemy_fast.svg")
                self.damage = 1
                self.speed *= 1.5
            elif enemy_type == "strong":
                self.original_image = load_image("enemy_strong.svg")
                self.damage = 2
                self.speed *= 0.7
            else:
                # 默认使用基础敌人图像
                self.original_image = load_image("enemy_basic.svg")
                self.damage = 1
                
            # 设置初始图像大小
            if enemy_type == "fast":
                self.image = pygame.transform.scale(self.original_image, (20, 20))
            elif enemy_type == "strong":
                self.image = pygame.transform.scale(self.original_image, (35, 35))
            else:
                self.image = pygame.transform.scale(self.original_image, (25, 25))
        except:
            # 如果加载失败，使用简单的矩形
            if enemy_type == "basic":
                self.image = pygame.Surface((25, 25))
                self.image.fill(PURPLE)
                self.damage = 1
            elif enemy_type == "fast":
                self.image = pygame.Surface((20, 20))
                self.image.fill(ORANGE)
                self.damage = 1
                self.speed *= 1.5
            elif enemy_type == "strong":
                self.image = pygame.Surface((35, 35))
                self.image.fill(GRAY)
                self.damage = 2
                self.speed *= 0.7
            else:
                self.image = pygame.Surface((25, 25))
                self.image.fill(PURPLE)
                self.damage = 1
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.start_x = x
        
    def update(self):
        """更新敌人位置"""
        self.rect.x += self.speed * self.direction
        
        # 到达移动范围边缘时改变方向
        if abs(self.rect.x - self.start_x) > self.move_range:
            self.direction *= -1
            
        # 更新动画
        self.animation_counter += 1
        self.update_animation()
        
    def update_animation(self):
        """更新敌人动画"""
        if self.original_image:
            # 使用加载的图像进行动画
            # 简单的缩放动画效果
            if self.animation_counter % 20 < 10:
                scale = 1.0
            else:
                scale = 0.9
                
            if self.enemy_type == "fast":
                self.image = pygame.transform.scale(self.original_image, (int(20 * scale), int(20 * scale)))
            elif self.enemy_type == "strong":
                self.image = pygame.transform.scale(self.original_image, (int(35 * scale), int(35 * scale)))
            else:
                self.image = pygame.transform.scale(self.original_image, (int(25 * scale), int(25 * scale)))
                
            # 根据移动方向翻转图像
            if self.direction < 0:
                self.image = pygame.transform.flip(self.image, True, False)
        else:
            # 如果没有加载图像，使用简单的缩放动画
            if self.animation_counter % 20 < 10:
                scale = 1.0
            else:
                scale = 0.9
                
            if self.enemy_type == "basic":
                self.image = pygame.transform.scale(self.image, (int(25 * scale), int(25 * scale)))
            elif self.enemy_type == "fast":
                self.image = pygame.transform.scale(self.image, (int(20 * scale), int(20 * scale)))
            elif self.enemy_type == "strong":
                self.image = pygame.transform.scale(self.image, (int(35 * scale), int(35 * scale)))


class Coin(pygame.sprite.Sprite):
    """金币收集品类"""
    def __init__(self, x, y):
        super().__init__()
        self.animation_counter = 0
        self.value = COIN_VALUE
        
        # 尝试加载金币图像
        try:
            self.original_image = load_image("coin.svg")
            self.image = pygame.transform.scale(self.original_image, (20, 20))
        except:
            # 如果加载失败，使用简单的圆形
            self.image = pygame.Surface((20, 20))
            self.image.fill(YELLOW)
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
    def update(self):
        """更新金币动画"""
        self.animation_counter += 1
        # 旋转效果
        angle = self.animation_counter * 5
        
        if self.original_image:
            # 使用加载的图像进行旋转
            self.image = pygame.transform.scale(self.original_image, (20, 20))
            self.image = pygame.transform.rotate(self.image, angle)
        else:
            # 如果没有加载图像，使用简单的旋转
            self.image = pygame.transform.rotate(self.image, angle)
            
        # 重新设置矩形以保持位置
        self.rect = self.image.get_rect(center=self.rect.center)


class Goal(pygame.sprite.Sprite):
    """终点类"""
    def __init__(self, x, y):
        super().__init__()
        self.animation_counter = 0
        
        # 尝试加载终点图像
        try:
            self.original_image = load_image("goal.svg")
            self.image = pygame.transform.scale(self.original_image, (40, 60))
        except:
            # 如果加载失败，使用简单的矩形
            self.image = pygame.Surface((40, 60))
            self.image.fill(GREEN)
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
    def update(self):
        """更新终点动画"""
        self.animation_counter += 1
        
        if self.original_image:
            # 使用加载的图像进行动画
            self.image = pygame.transform.scale(self.original_image, (40, 60))
            # 闪烁效果
            if self.animation_counter % 30 < 15:
                self.image.set_alpha(255)
            else:
                self.image.set_alpha(200)
        else:
            # 如果没有加载图像，使用简单的颜色变化
            # 闪烁效果
            if self.animation_counter % 30 < 15:
                self.image.fill(GREEN)
            else:
                self.image.fill((0, 200, 0))
                
        # 轻微的上下移动
        offset = int(5 * (self.animation_counter % 40) / 40)
        if self.animation_counter % 80 < 40:
            self.rect.y -= 0.2
        else:
            self.rect.y += 0.2


class PowerUp(pygame.sprite.Sprite):
    """道具类"""
    def __init__(self, x, y, power_type="health"):
        super().__init__()
        self.power_type = power_type
        self.animation_counter = 0
        
        # 根据道具类型设置属性
        if power_type == "health":
            self.color = (255, 100, 100)  # 浅红色
            self.effect = "restore_health"
            image_name = "powerup_health.svg"
        elif power_type == "speed":
            self.color = (100, 100, 255)  # 浅蓝色
            self.effect = "increase_speed"
            image_name = "powerup_speed.svg"
        elif power_type == "jump":
            self.color = (100, 255, 100)  # 浅绿色
            self.effect = "increase_jump"
            image_name = "powerup_jump.svg"
        else:
            self.color = WHITE
            self.effect = "default"
            image_name = "powerup_default.svg"
        
        # 尝试加载道具图像
        try:
            self.original_image = load_image(image_name)
            self.image = pygame.transform.scale(self.original_image, (20, 20))
        except:
            # 如果加载失败，使用简单的矩形
            self.image = pygame.Surface((20, 20))
            self.image.fill(self.color)
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
    def update(self):
        """更新道具动画"""
        self.animation_counter += 1
        
        if self.original_image:
            # 使用加载的图像进行动画
            self.image = pygame.transform.scale(self.original_image, (20, 20))
            # 旋转效果
            angle = self.animation_counter * 3
            self.image = pygame.transform.rotate(self.image, angle)
        else:
            # 如果没有加载图像，使用简单的旋转
            angle = self.animation_counter * 3
            self.image = pygame.transform.rotate(self.image, angle)
            
        # 重新设置矩形以保持位置
        self.rect = self.image.get_rect(center=self.rect.center)