"""
NPC角色模块
实现2.5D游戏中的非玩家角色
"""
import pygame
import random
import math
from src.config import *
from src.utils.game_utils import load_image
from src.utils.isometric import cartesian_to_isometric


class NPC:
    """NPC角色类"""
    
    def __init__(self, x, y, npc_type="villager", name="Unknown"):
        """
        初始化NPC
        
        Args:
            x: 初始x坐标
            y: 初始y坐标
            npc_type: NPC类型
            name: NPC名称
        """
        # 笛卡尔坐标
        self.cartesian_x = x
        self.cartesian_y = y
        
        # 基本属性
        self.npc_type = npc_type
        self.name = name
        self.width = 40
        self.height = 60
        
        # 移动属性
        self.speed = 1.0
        self.direction = random.uniform(0, 2 * math.pi)
        self.move_timer = 0
        self.move_duration = random.uniform(1.0, 3.0)
        self.rest_duration = random.uniform(2.0, 5.0)
        self.is_moving = False
        
        # 对话属性
        self.dialogues = []
        self.current_dialogue = 0
        self.can_interact = True
        self.interaction_radius = 80
        
        # 任务属性
        self.has_quest = False
        self.quest_id = None
        self.quest_completed = False
        
        # 图像和动画
        self.image = None
        self.shadow = None
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.2
        
        # 加载图像
        self.load_image()
        
        # 初始化阴影
        self.shadow = pygame.Surface((self.width, self.height // 2), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 128), 
                           (0, 0, self.width, self.height // 2))
    
    def load_image(self):
        """加载NPC图像"""
        try:
            self.image = load_image(f"{self.npc_type}.png", (self.width, self.height))
        except:
            # 如果加载失败，创建一个简单的占位图像
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            
            # 根据类型选择颜色
            colors = {
                "villager": (139, 69, 19),  # 棕色
                "merchant": (255, 215, 0),   # 金色
                "guard": (70, 130, 180),    # 钢蓝色
                "wizard": (128, 0, 128)     # 紫色
            }
            
            color = colors.get(self.npc_type, (200, 200, 200))
            
            # 绘制简单的NPC形状
            pygame.draw.rect(self.image, color, 
                            (self.width // 4, self.height // 4, 
                             self.width // 2, self.height // 2))
            pygame.draw.circle(self.image, (255, 220, 177),  # 肤色
                              (self.width // 2, self.height // 4), 
                              self.width // 4)
    
    def update(self, dt, player=None):
        """
        更新NPC状态
        
        Args:
            dt: 时间增量
            player: 玩家对象（用于交互检测）
        """
        # 更新移动计时器
        self.move_timer += dt
        
        # 决定是否移动
        if self.is_moving:
            if self.move_timer >= self.move_duration:
                self.is_moving = False
                self.move_timer = 0
                self.rest_duration = random.uniform(2.0, 5.0)
        else:
            if self.move_timer >= self.rest_duration:
                self.is_moving = True
                self.move_timer = 0
                self.direction = random.uniform(0, 2 * math.pi)
                self.move_duration = random.uniform(1.0, 3.0)
        
        # 移动
        if self.is_moving:
            dx = math.cos(self.direction) * self.speed * dt * 60
            dy = math.sin(self.direction) * self.speed * dt * 60
            
            self.cartesian_x += dx
            self.cartesian_y += dy
        
        # 更新动画
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
        
        # 检查玩家交互
        if player and self.can_interact:
            distance = math.sqrt(
                (player.cartesian_x - self.cartesian_x) ** 2 + 
                (player.cartesian_y - self.cartesian_y) ** 2
            )
            
            if distance < self.interaction_radius:
                return True  # 可以交互
        
        return False  # 不能交互
    
    def draw(self, surface, camera):
        """
        绘制NPC
        
        Args:
            surface: 目标表面
            camera: 摄像机对象
        """
        # 获取屏幕坐标
        screen_x, screen_y = camera.apply(self)
        
        # 绘制阴影
        shadow_rect = self.shadow.get_rect(center=(screen_x + self.width // 2, 
                                                   screen_y + self.height - 5))
        surface.blit(self.shadow, shadow_rect)
        
        # 绘制NPC
        if self.image:
            image_rect = self.image.get_rect(center=(screen_x + self.width // 2, 
                                                     screen_y + self.height // 2))
            surface.blit(self.image, image_rect)
        
        # 绘制名称
        font = pygame.font.Font(None, 20)
        text = font.render(self.name, True, WHITE)
        text_rect = text.get_rect(center=(screen_x + self.width // 2, 
                                          screen_y - 10))
        surface.blit(text, text_rect)
        
        # 如果可以交互，绘制提示
        if self.can_interact:
            hint = font.render("Press E to talk", True, WHITE)
            hint_rect = hint.get_rect(center=(screen_x + self.width // 2, 
                                             screen_y + self.height + 20))
            surface.blit(hint, hint_rect)
    
    def get_dialogue(self):
        """
        获取当前对话
        
        Returns:
            当前对话文本
        """
        if not self.dialogues:
            return f"{self.name}: Hello, traveler!"
        
        dialogue = self.dialogues[self.current_dialogue]
        self.current_dialogue = (self.current_dialogue + 1) % len(self.dialogues)
        return dialogue
    
    def add_dialogue(self, text):
        """
        添加对话
        
        Args:
            text: 对话文本
        """
        self.dialogues.append(f"{self.name}: {text}")
    
    def set_quest(self, quest_id):
        """
        设置任务
        
        Args:
            quest_id: 任务ID
        """
        self.has_quest = True
        self.quest_id = quest_id
    
    def complete_quest(self):
        """完成任务"""
        self.quest_completed = True
        
        # 更新对话
        self.dialogues = [f"{self.name}: Thank you for completing my quest!"]
    
    def interact(self, player):
        """
        与玩家交互
        
        Args:
            player: 玩家对象
            
        Returns:
            交互结果
        """
        if self.has_quest and not self.quest_completed:
            # 给予任务
            return {
                "type": "quest",
                "quest_id": self.quest_id,
                "dialogue": self.get_dialogue()
            }
        else:
            # 普通对话
            return {
                "type": "dialogue",
                "dialogue": self.get_dialogue()
            }
    
    def get_rect(self):
        """
        获取NPC的矩形区域
        
        Returns:
            矩形区域
        """
        return pygame.Rect(self.cartesian_x, self.cartesian_y, self.width, self.height)