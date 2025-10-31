"""
玩家实体模块
"""
import pygame
from src.config import *
from src.utils.game_utils import load_image


class Player(pygame.sprite.Sprite):
    """玩家角色类"""
    def __init__(self):
        super().__init__()
        # 加载玩家图像
        try:
            self.original_image = load_image("player.svg")
            self.image = pygame.transform.scale(self.original_image, (30, 40))
        except:
            # 如果加载失败，使用简单的矩形
            self.image = pygame.Surface((30, 40))
            self.image.fill(RED)
            self.original_image = None
            
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = SCREEN_HEIGHT - 100
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.health = INITIAL_HEALTH
        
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
        
        # 动画相关
        self.animation_counter = 0
        self.is_jumping = False
        self.is_moving = False
        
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
        self.is_moving = False
        
        # 检查左右移动
        if self.keys_pressed[pygame.K_LEFT] or self.keys_pressed[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
            self.is_moving = True
        if self.keys_pressed[pygame.K_RIGHT] or self.keys_pressed[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True
            self.is_moving = True
            
        # 检查跳跃
        if (self.keys_pressed[pygame.K_SPACE] or self.keys_pressed[pygame.K_UP] or self.keys_pressed[pygame.K_w]) and self.on_ground:
            self.vel_y = PLAYER_JUMP
            self.is_jumping = True
            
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
            
        # 更新动画
        self.animation_counter += 1
        self.update_animation()
        
    def update_animation(self):
        """更新玩家动画"""
        if self.original_image:
            # 使用加载的图像进行动画
            if self.is_jumping:
                # 跳跃时稍微拉伸图像
                self.image = pygame.transform.scale(self.original_image, (30, 45))
            elif self.is_moving:
                # 移动时轻微缩放效果
                scale = 30 + int(5 * (self.animation_counter % 10) / 10)
                self.image = pygame.transform.scale(self.original_image, (scale, 40))
            else:
                # 静止时恢复原始大小
                self.image = pygame.transform.scale(self.original_image, (30, 40))
                
            # 根据朝向翻转图像
            if not self.facing_right:
                self.image = pygame.transform.flip(self.image, True, False)
        else:
            # 如果没有加载图像，使用简单的颜色变化动画
            if self.is_jumping:
                self.image.fill(ORANGE)  # 跳跃时变为橙色
            elif self.is_moving:
                # 移动时颜色渐变效果
                color_value = 200 + int(55 * (self.animation_counter % 10) / 10)
                self.image.fill((color_value, 0, 0))
            else:
                self.image.fill(RED)  # 静止时为红色
            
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
                    self.is_jumping = False
                elif self.vel_y < 0:  # 上升
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
                    
    def take_damage(self):
        """玩家受到伤害"""
        self.health -= 1
        return self.health <= 0  # 返回是否死亡
        
    def reset(self, x=100, y=SCREEN_HEIGHT - 100):
        """重置玩家状态"""
        self.rect.x = x
        self.rect.y = y
        self.vel_x = 0
        self.vel_y = 0
        self.health = INITIAL_HEALTH
        self.on_ground = False
        self.facing_right = True
        self.is_jumping = False
        self.is_moving = False