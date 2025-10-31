"""
物品栏系统模块
实现2.5D游戏中的物品管理和背包功能
"""
import pygame
from src.config import *
from src.utils.game_utils import load_image


class Item:
    """物品类"""
    
    def __init__(self, item_id, name, description, item_type="consumable", stackable=True, max_stack=99):
        """
        初始化物品
        
        Args:
            item_id: 物品ID
            name: 物品名称
            description: 物品描述
            item_type: 物品类型 (consumable, equipment, key, quest)
            stackable: 是否可堆叠
            max_stack: 最大堆叠数量
        """
        self.item_id = item_id
        self.name = name
        self.description = description
        self.item_type = item_type
        self.stackable = stackable
        self.max_stack = max_stack
        
        # 物品属性
        self.value = 0  # 价值
        self.weight = 1  # 重量
        self.rarity = "common"  # 稀有度 (common, uncommon, rare, epic, legendary)
        
        # 装备属性（仅装备类型）
        self.slot = None  # 装备位置
        self.stats = {}  # 属性加成
        
        # 消耗品属性（仅消耗品类型）
        self.effects = []  # 使用效果
        
        # 图像
        self.image = None
        self.load_image()
    
    def load_image(self):
        """加载物品图像"""
        try:
            self.image = load_image(f"item_{self.item_id}.png", (32, 32))
        except:
            # 如果加载失败，创建一个简单的占位图像
            self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
            
            # 根据类型和稀有度选择颜色
            rarity_colors = {
                "common": (200, 200, 200),      # 灰色
                "uncommon": (30, 255, 0),       # 绿色
                "rare": (0, 100, 255),          # 蓝色
                "epic": (163, 53, 238),         # 紫色
                "legendary": (255, 128, 0)      # 橙色
            }
            
            type_colors = {
                "consumable": (255, 0, 0),      # 红色
                "equipment": (0, 0, 255),       # 蓝色
                "key": (255, 255, 0),           # 黄色
                "quest": (128, 0, 128)          # 紫色
            }
            
            # 使用稀有度颜色作为边框，类型颜色作为填充
            border_color = rarity_colors.get(self.rarity, (200, 200, 200))
            fill_color = type_colors.get(self.item_type, (200, 200, 200))
            
            # 绘制物品图标
            pygame.draw.rect(self.image, fill_color, (4, 4, 24, 24))
            pygame.draw.rect(self.image, border_color, (0, 0, 32, 32), 2)
            
            # 添加简单标识
            if self.item_type == "consumable":
                pygame.draw.circle(self.image, (255, 255, 255), (16, 16), 8)
            elif self.item_type == "equipment":
                pygame.draw.rect(self.image, (255, 255, 255), (8, 8, 16, 16))
            elif self.item_type == "key":
                pygame.draw.polygon(self.image, (255, 255, 255), [(16, 8), (20, 14), (16, 20), (12, 14)])
            elif self.item_type == "quest":
                pygame.draw.polygon(self.image, (255, 255, 255), [(16, 6), (24, 18), (16, 26), (8, 18)])


class Inventory:
    """物品栏类"""
    
    def __init__(self, width=5, height=4):
        """
        初始化物品栏
        
        Args:
            width: 物品栏宽度（格子数）
            height: 物品栏高度（格子数）
        """
        self.width = width
        self.height = height
        self.slots = [None] * (width * height)
        self.selected_slot = 0
        self.open = False
        
        # 背包容量限制
        self.max_weight = 100
        self.current_weight = 0
        
        # 金币
        self.gold = 0
        
        # 物品数据库
        self.item_database = self._init_item_database()
    
    def _init_item_database(self):
        """初始化物品数据库"""
        items = {}
        
        # 消耗品
        items["health_potion"] = Item(
            "health_potion", "生命药水", "恢复50点生命值", "consumable", True, 10
        )
        items["health_potion"].effects = [{"type": "heal", "amount": 50}]
        
        items["mana_potion"] = Item(
            "mana_potion", "法力药水", "恢复30点法力值", "consumable", True, 10
        )
        items["mana_potion"].effects = [{"type": "restore_mana", "amount": 30}]
        
        items["healing_salve"] = Item(
            "healing_salve", "治疗药膏", "持续恢复生命值", "consumable", True, 5
        )
        items["healing_salve"].rarity = "uncommon"
        items["healing_salve"].effects = [{"type": "heal_over_time", "amount": 20, "duration": 10}]
        
        # 装备
        items["iron_sword"] = Item(
            "iron_sword", "铁剑", "一把普通的铁剑", "equipment", False, 1
        )
        items["iron_sword"].slot = "weapon"
        items["iron_sword"].stats = {"attack": 10}
        items["iron_sword"].rarity = "common"
        
        items["leather_armor"] = Item(
            "leather_armor", "皮甲", "简单的皮甲", "equipment", False, 1
        )
        items["leather_armor"].slot = "armor"
        items["leather_armor"].stats = {"defense": 5}
        items["leather_armor"].rarity = "common"
        
        items["magic_ring"] = Item(
            "magic_ring", "魔法戒指", "增加法力值的戒指", "equipment", False, 1
        )
        items["magic_ring"].slot = "accessory"
        items["magic_ring"].stats = {"max_mana": 20}
        items["magic_ring"].rarity = "rare"
        
        # 任务物品
        items["old_key"] = Item(
            "old_key", "旧钥匙", "一把看起来很古老的钥匙", "key", False, 1
        )
        items["old_key"].rarity = "uncommon"
        
        items["crystal_shard"] = Item(
            "crystal_shard", "水晶碎片", "散发着微光的水晶碎片", "quest", True, 99
        )
        items["crystal_shard"].rarity = "rare"
        
        return items
    
    def add_item(self, item_id, quantity=1):
        """
        添加物品到物品栏
        
        Args:
            item_id: 物品ID
            quantity: 数量
            
        Returns:
            是否成功添加
        """
        if item_id not in self.item_database:
            return False
        
        item_template = self.item_database[item_id]
        
        # 检查重量限制
        if self.current_weight + (item_template.weight * quantity) > self.max_weight:
            return False
        
        # 如果物品可堆叠，先尝试堆叠到现有物品上
        if item_template.stackable:
            for i, slot in enumerate(self.slots):
                if slot and slot["item_id"] == item_id:
                    # 检查是否超过最大堆叠数
                    if slot["quantity"] + quantity <= item_template.max_stack:
                        slot["quantity"] += quantity
                        self.current_weight += item_template.weight * quantity
                        return True
                    else:
                        # 堆叠部分物品
                        can_add = item_template.max_stack - slot["quantity"]
                        slot["quantity"] = item_template.max_stack
                        self.current_weight += item_template.weight * can_add
                        quantity -= can_add
        
        # 将剩余物品添加到空槽位
        while quantity > 0:
            empty_slot = self._find_empty_slot()
            if not empty_slot:
                return False
            
            add_quantity = min(quantity, item_template.max_stack)
            self.slots[empty_slot] = {
                "item_id": item_id,
                "quantity": add_quantity
            }
            
            self.current_weight += item_template.weight * add_quantity
            quantity -= add_quantity
        
        return True
    
    def remove_item(self, slot_index, quantity=1):
        """
        从物品栏移除物品
        
        Args:
            slot_index: 槽位索引
            quantity: 数量
            
        Returns:
            是否成功移除
        """
        if slot_index < 0 or slot_index >= len(self.slots):
            return False
        
        slot = self.slots[slot_index]
        if not slot:
            return False
        
        item_id = slot["item_id"]
        if item_id not in self.item_database:
            return False
        
        item_template = self.item_database[item_id]
        
        if slot["quantity"] <= quantity:
            # 移除整个槽位
            self.current_weight -= item_template.weight * slot["quantity"]
            self.slots[slot_index] = None
        else:
            # 减少数量
            slot["quantity"] -= quantity
            self.current_weight -= item_template.weight * quantity
        
        return True
    
    def use_item(self, slot_index, user):
        """
        使用物品
        
        Args:
            slot_index: 槽位索引
            user: 使用者
            
        Returns:
            使用结果
        """
        if slot_index < 0 or slot_index >= len(self.slots):
            return {"success": False, "message": "无效的槽位"}
        
        slot = self.slots[slot_index]
        if not slot:
            return {"success": False, "message": "槽位为空"}
        
        item_id = slot["item_id"]
        if item_id not in self.item_database:
            return {"success": False, "message": "未知物品"}
        
        item = self.item_database[item_id]
        
        # 处理不同类型的物品
        if item.item_type == "consumable":
            # 应用效果
            for effect in item.effects:
                if effect["type"] == "heal":
                    if hasattr(user, 'heal'):
                        user.heal(effect["amount"])
                elif effect["type"] == "restore_mana":
                    if hasattr(user, 'restore_mana'):
                        user.restore_mana(effect["amount"])
                # 可以添加更多效果类型
            
            # 移除一个物品
            self.remove_item(slot_index, 1)
            
            return {
                "success": True, 
                "message": f"使用了 {item.name}",
                "effects": item.effects
            }
        
        elif item.item_type == "equipment":
            # 装备物品
            if hasattr(user, 'equip_item'):
                result = user.equip_item(item)
                if result["success"]:
                    # 从背包移除物品
                    self.remove_item(slot_index, 1)
                
                return result
            else:
                return {"success": False, "message": "无法装备物品"}
        
        else:
            return {"success": False, "message": f"{item.name} 无法使用"}
    
    def get_item_info(self, slot_index):
        """
        获取物品信息
        
        Args:
            slot_index: 槽位索引
            
        Returns:
            物品信息或None
        """
        if slot_index < 0 or slot_index >= len(self.slots):
            return None
        
        slot = self.slots[slot_index]
        if not slot:
            return None
        
        item_id = slot["item_id"]
        if item_id not in self.item_database:
            return None
        
        item = self.item_database[item_id]
        
        return {
            "item": item,
            "quantity": slot["quantity"],
            "slot_index": slot_index
        }
    
    def has_item(self, item_id, quantity=1):
        """
        检查是否有指定物品
        
        Args:
            item_id: 物品ID
            quantity: 数量
            
        Returns:
            是否有足够的物品
        """
        total_quantity = 0
        
        for slot in self.slots:
            if slot and slot["item_id"] == item_id:
                total_quantity += slot["quantity"]
                if total_quantity >= quantity:
                    return True
        
        return False
    
    def get_total_quantity(self, item_id):
        """
        获取指定物品的总数量
        
        Args:
            item_id: 物品ID
            
        Returns:
            物品总数量
        """
        total_quantity = 0
        
        for slot in self.slots:
            if slot and slot["item_id"] == item_id:
                total_quantity += slot["quantity"]
        
        return total_quantity
    
    def _find_empty_slot(self):
        """
        查找空槽位
        
        Returns:
            空槽位索引或None
        """
        for i, slot in enumerate(self.slots):
            if not slot:
                return i
        
        return None
    
    def toggle_inventory(self):
        """切换物品栏显示状态"""
        self.open = not self.open
    
    def select_next_slot(self):
        """选择下一个槽位"""
        self.selected_slot = (self.selected_slot + 1) % len(self.slots)
    
    def select_previous_slot(self):
        """选择上一个槽位"""
        self.selected_slot = (self.selected_slot - 1) % len(self.slots)
    
    def add_gold(self, amount):
        """
        添加金币
        
        Args:
            amount: 金币数量
        """
        self.gold += amount
    
    def remove_gold(self, amount):
        """
        移除金币
        
        Args:
            amount: 金币数量
            
        Returns:
            是否成功移除
        """
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False
    
    def draw(self, surface, font):
        """
        绘制物品栏
        
        Args:
            surface: 目标表面
            font: 字体
        """
        if not self.open:
            return
        
        # 绘制背景
        inventory_width = self.width * 50 + 20
        inventory_height = self.height * 50 + 80
        inventory_x = (SCREEN_WIDTH - inventory_width) // 2
        inventory_y = (SCREEN_HEIGHT - inventory_height) // 2
        
        # 绘制半透明背景
        inventory_surface = pygame.Surface((inventory_width, inventory_height), pygame.SRCALPHA)
        inventory_surface.fill((40, 40, 40, 200))
        pygame.draw.rect(inventory_surface, WHITE, (0, 0, inventory_width, inventory_height), 2)
        
        # 绘制标题
        title_text = font.render("物品栏", True, WHITE)
        title_rect = title_text.get_rect(center=(inventory_width // 2, 20))
        inventory_surface.blit(title_text, title_rect)
        
        # 绘制金币
        gold_text = font.render(f"金币: {self.gold}", True, (255, 215, 0))
        gold_rect = gold_text.get_rect(topleft=(20, 40))
        inventory_surface.blit(gold_text, gold_rect)
        
        # 绘制重量
        weight_text = font.render(f"重量: {self.current_weight}/{self.max_weight}", True, WHITE)
        weight_rect = weight_text.get_rect(topright=(inventory_width - 20, 40))
        inventory_surface.blit(weight_text, weight_rect)
        
        # 绘制槽位
        for i in range(self.height):
            for j in range(self.width):
                slot_index = i * self.width + j
                slot_x = 10 + j * 50
                slot_y = 70 + i * 50
                
                # 绘制槽位背景
                slot_color = (100, 100, 100) if slot_index == self.selected_slot else (60, 60, 60)
                pygame.draw.rect(inventory_surface, slot_color, (slot_x, slot_y, 45, 45))
                pygame.draw.rect(inventory_surface, WHITE, (slot_x, slot_y, 45, 45), 1)
                
                # 绘制物品
                slot = self.slots[slot_index]
                if slot:
                    item_id = slot["item_id"]
                    if item_id in self.item_database:
                        item = self.item_database[item_id]
                        if item.image:
                            inventory_surface.blit(item.image, (slot_x + 6, slot_y + 6))
                        
                        # 绘制数量
                        if slot["quantity"] > 1:
                            quantity_text = font.render(str(slot["quantity"]), True, WHITE)
                            quantity_rect = quantity_text.get_rect(bottomright=(slot_x + 44, slot_y + 44))
                            inventory_surface.blit(quantity_text, quantity_rect)
        
        # 绘制到主表面
        surface.blit(inventory_surface, (inventory_x, inventory_y))