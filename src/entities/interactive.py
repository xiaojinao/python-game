"""
互动对象模块
实现2.5D游戏中的可互动对象
"""
import pygame
import random
from src.config import *
from src.utils.game_utils import load_image


class InteractiveObject:
    """互动对象基类"""
    
    def __init__(self, x, y, obj_type="chest", name="Interactive Object"):
        """
        初始化互动对象
        
        Args:
            x: 对象x坐标
            y: 对象y坐标
            obj_type: 对象类型
            name: 对象名称
        """
        # 笛卡尔坐标
        self.cartesian_x = x
        self.cartesian_y = y
        
        # 基本属性
        self.obj_type = obj_type
        self.name = name
        self.width = 40
        self.height = 40
        self.interaction_radius = 60
        
        # 互动属性
        self.can_interact = True
        self.is_interacted = False
        self.interaction_cooldown = 0
        self.max_cooldown = 1.0  # 冷却时间（秒）
        
        # 物品属性
        self.contains_items = False
        self.items = []
        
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
        """加载对象图像"""
        try:
            self.image = load_image(f"interactive_{self.obj_type}.png", (self.width, self.height))
        except:
            # 如果加载失败，创建一个简单的占位图像
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            
            # 根据类型选择颜色和形状
            if self.obj_type == "chest":
                # 绘制简单的箱子
                pygame.draw.rect(self.image, (139, 69, 19), 
                               (5, 10, self.width - 10, self.height - 15))
                pygame.draw.rect(self.image, (101, 67, 33), 
                               (5, 10, self.width - 10, 5))
            elif self.obj_type == "door":
                # 绘制简单的门
                pygame.draw.rect(self.image, (101, 67, 33), 
                               (5, 5, self.width - 10, self.height - 10))
                pygame.draw.circle(self.image, (255, 215, 0), 
                                 (self.width - 10, self.height // 2), 3)
            elif self.obj_type == "lever":
                # 绘制简单的杠杆
                pygame.draw.rect(self.image, (64, 64, 64), 
                               (self.width // 2 - 5, 5, 10, self.height - 10))
                pygame.draw.rect(self.image, (128, 128, 128), 
                               (self.width // 2 - 15, 5, 30, 10))
            elif self.obj_type == "sign":
                # 绘制简单的标志
                pygame.draw.rect(self.image, (139, 90, 43), 
                               (self.width // 2 - 2, 5, 4, self.height - 15))
                pygame.draw.rect(self.image, (205, 133, 63), 
                               (5, 5, self.width - 10, 15))
            else:
                # 默认对象
                pygame.draw.rect(self.image, (100, 100, 100), 
                               (0, 0, self.width, self.height))
    
    def update(self, dt, player=None):
        """
        更新对象状态
        
        Args:
            dt: 时间增量
            player: 玩家对象（用于交互检测）
            
        Returns:
            是否可以交互
        """
        # 更新冷却时间
        if self.interaction_cooldown > 0:
            self.interaction_cooldown -= dt
            if self.interaction_cooldown <= 0:
                self.interaction_cooldown = 0
        
        # 更新动画
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
        
        # 检查玩家交互
        if player and self.can_interact and self.interaction_cooldown <= 0:
            distance = ((player.cartesian_x - self.cartesian_x) ** 2 + 
                       (player.cartesian_y - self.cartesian_y) ** 2) ** 0.5
            
            if distance < self.interaction_radius:
                return True  # 可以交互
        
        return False  # 不能交互
    
    def draw(self, surface, camera):
        """
        绘制对象
        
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
        
        # 绘制对象
        if self.image:
            image_rect = self.image.get_rect(center=(screen_x + self.width // 2, 
                                                     screen_y + self.height // 2))
            surface.blit(self.image, image_rect)
        
        # 如果可以交互，绘制提示
        if self.can_interact and self.interaction_cooldown <= 0:
            font = pygame.font.Font(None, 20)
            text = font.render("按E键互动", True, WHITE)
            text_rect = text.get_rect(center=(screen_x + self.width // 2, 
                                             screen_y + self.height + 20))
            surface.blit(text, text_rect)
    
    def interact(self, player):
        """
        与玩家交互
        
        Args:
            player: 玩家对象
            
        Returns:
            交互结果
        """
        if not self.can_interact or self.interaction_cooldown > 0:
            return None
        
        # 设置冷却时间
        self.interaction_cooldown = self.max_cooldown
        
        # 根据类型执行不同的交互
        if self.obj_type == "chest":
            return self.open_chest(player)
        elif self.obj_type == "door":
            return self.open_door(player)
        elif self.obj_type == "lever":
            return self.pull_lever(player)
        elif self.obj_type == "sign":
            return self.read_sign(player)
        else:
            return {"type": "message", "text": f"你与 {self.name} 互动了。"}
    
    def open_chest(self, player):
        """打开箱子"""
        if self.is_interacted:
            return {"type": "message", "text": "箱子已经是空的。"}
        
        self.is_interacted = True
        
        # 生成随机物品
        items = []
        if random.random() < 0.7:  # 70%概率获得金币
            gold_amount = random.randint(10, 50)
            items.append({"type": "gold", "amount": gold_amount})
        
        if random.random() < 0.5:  # 50%概率获得物品
            item_types = ["health_potion", "mana_potion", "key"]
            item_type = random.choice(item_types)
            items.append({"type": "item", "id": item_type, "amount": 1})
        
        # 构建物品描述列表
        item_descriptions = []
        for i in items:
            amount = i.get("amount", "")
            item_id = i.get("id", i.get("type", ""))
            item_descriptions.append(f"{amount} {item_id}")
        
        return {
            "type": "chest_opened",
            "items": items,
            "text": f"你找到了 {' 和 '.join(item_descriptions)}!"
        }
    
    def open_door(self, player):
        """打开门"""
        if self.is_interacted:
            return {"type": "message", "text": "门已经打开了。"}
        
        # 检查玩家是否有钥匙
        has_key = player.has_item("key") if hasattr(player, 'has_item') else False
        
        if has_key:
            self.is_interacted = True
            return {
                "type": "door_opened",
                "text": "你使用钥匙打开了门。"
            }
        else:
            return {
                "type": "message",
                "text": "门锁着。你需要一把钥匙。"
            }
    
    def pull_lever(self, player):
        """拉动杠杆"""
        self.is_interacted = not self.is_interacted
        
        return {
            "type": "lever_pulled",
            "state": self.is_interacted,
            "text": f"你拉动了杠杆。它现在是{'开' if self.is_interacted else '关'}状态。"
        }
    
    def read_sign(self, player):
        """读取标志"""
        messages = [
            "欢迎来到我们的村庄！",
            "小心森林里的怪物。",
            "商店营业时间是上午9点到下午5点。",
            "传说附近藏有宝藏。",
            "旅途平安！"
        ]
        
        message = random.choice(messages)
        
        return {
            "type": "sign_read",
            "text": message
        }
    
    def add_item(self, item_type, item_id=None, amount=1):
        """
        添加物品到对象
        
        Args:
            item_type: 物品类型
            item_id: 物品ID
            amount: 物品数量
        """
        self.contains_items = True
        self.items.append({
            "type": item_type,
            "id": item_id,
            "amount": amount
        })
    
    def reset(self):
        """重置对象状态"""
        self.is_interacted = False
        self.interaction_cooldown = 0
    
    def get_rect(self):
        """
        获取对象的矩形区域
        
        Returns:
            矩形区域
        """
        return pygame.Rect(self.cartesian_x, self.cartesian_y, self.width, self.height)