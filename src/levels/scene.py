"""
场景系统模块
实现2.5D游戏中的场景管理和剧情推进
"""
import pygame
from src.config import *
from src.entities.npc import NPC
from src.utils.isometric import cartesian_to_isometric, sort_entities_by_depth
from src.utils.game_utils import load_image


class Scene:
    """场景类，表示游戏中的一个场景"""
    
    def __init__(self, scene_id, name="Unknown Scene"):
        """
        初始化场景
        
        Args:
            scene_id: 场景ID
            name: 场景名称
        """
        self.scene_id = scene_id
        self.name = name
        self.width = 2000
        self.height = 2000
        
        # 场景元素
        self.tiles = []  # 地面瓦片
        self.objects = []  # 场景对象（树、建筑等）
        self.npcs = []  # NPC列表
        self.interactive_objects = []  # 互动对象
        
        # 场景属性
        self.background_color = (135, 206, 235)  # 天蓝色
        self.ambient_light = 1.0  # 环境光强度
        self.music = None  # 背景音乐
        
        # 场景状态
        self.visited = False
        self.unlocked = True
        
        # 入口和出口
        self.entrances = {}  # 入口点 {name: (x, y)}
        self.exits = {}  # 出口点 {name: (x, y, target_scene_id, target_entrance)}
    
    def add_tile(self, x, y, tile_type="grass"):
        """
        添加地面瓦片
        
        Args:
            x: 瓦片x坐标
            y: 瓦片y坐标
            tile_type: 瓦片类型
        """
        tile = {
            "x": x,
            "y": y,
            "type": tile_type,
            "image": None
        }
        
        # 尝试加载瓦片图像
        try:
            tile["image"] = load_image(f"tile_{tile_type}.png", (64, 32))
        except:
            # 如果加载失败，创建一个简单的瓦片
            tile["image"] = pygame.Surface((64, 32), pygame.SRCALPHA)
            
            # 根据类型选择颜色
            colors = {
                "grass": (34, 139, 34),     # 森林绿
                "stone": (128, 128, 128),   # 灰色
                "dirt": (139, 69, 19),      # 棕色
                "water": (64, 164, 223)     # 蓝色
            }
            
            color = colors.get(tile_type, (100, 100, 100))
            pygame.draw.rect(tile["image"], color, (0, 0, 64, 32))
        
        self.tiles.append(tile)
    
    def add_object(self, x, y, obj_type="tree"):
        """
        添加场景对象
        
        Args:
            x: 对象x坐标
            y: 对象y坐标
            obj_type: 对象类型
        """
        obj = {
            "x": x,
            "y": y,
            "type": obj_type,
            "image": None,
            "width": 64,
            "height": 64,
            "collidable": True
        }
        
        # 尝试加载对象图像
        try:
            obj["image"] = load_image(f"obj_{obj_type}.png", (obj["width"], obj["height"]))
        except:
            # 如果加载失败，创建一个简单的对象
            obj["image"] = pygame.Surface((obj["width"], obj["height"]), pygame.SRCALPHA)
            
            # 根据类型选择颜色和形状
            if obj_type == "tree":
                # 绘制简单的树
                pygame.draw.rect(obj["image"], (139, 69, 19), 
                               (obj["width"]//2-10, obj["height"]//2, 20, obj["height"]//2))
                pygame.draw.circle(obj["image"], (34, 139, 34), 
                                 (obj["width"]//2, obj["height"]//2), obj["width"]//3)
            elif obj_type == "rock":
                # 绘制简单的岩石
                pygame.draw.ellipse(obj["image"], (128, 128, 128), 
                                   (0, 0, obj["width"], obj["height"]))
            elif obj_type == "house":
                # 绘制简单的房子
                pygame.draw.rect(obj["image"], (139, 69, 19), 
                               (10, obj["height"]//2, obj["width"]-20, obj["height"]//2))
                pygame.draw.polygon(obj["image"], (178, 34, 34), 
                                  [(0, obj["height"]//2), 
                                   (obj["width"]//2, 10), 
                                   (obj["width"], obj["height"]//2)])
            else:
                # 默认对象
                pygame.draw.rect(obj["image"], (100, 100, 100), 
                               (0, 0, obj["width"], obj["height"]))
        
        self.objects.append(obj)
    
    def add_npc(self, npc):
        """
        添加NPC
        
        Args:
            npc: NPC对象
        """
        self.npcs.append(npc)
    
    def add_entrance(self, name, x, y):
        """
        添加入口点
        
        Args:
            name: 入口名称
            x: 入口x坐标
            y: 入口y坐标
        """
        self.entrances[name] = (x, y)
    
    def add_exit(self, name, x, y, target_scene_id, target_entrance):
        """
        添加出口点
        
        Args:
            name: 出口名称
            x: 出口x坐标
            y: 出口y坐标
            target_scene_id: 目标场景ID
            target_entrance: 目标入口名称
        """
        self.exits[name] = {
            "x": x,
            "y": y,
            "target_scene": target_scene_id,
            "target_entrance": target_entrance
        }
    
    def check_exit_collision(self, player):
        """
        检查玩家是否触碰到出口
        
        Args:
            player: 玩家对象
            
        Returns:
            出口信息或None
        """
        player_rect = player.get_rect()
        
        for name, exit in self.exits.items():
            exit_rect = pygame.Rect(exit["x"], exit["y"], 64, 64)
            if player_rect.colliderect(exit_rect):
                return exit
        
        return None
    
    def update(self, dt, player):
        """
        更新场景
        
        Args:
            dt: 时间增量
            player: 玩家对象
        """
        # 更新NPC
        for npc in self.npcs:
            npc.update(dt, player)
        
        # 检查出口碰撞
        exit_info = self.check_exit_collision(player)
        if exit_info:
            return exit_info
        
        return None
    
    def draw(self, surface, camera):
        """
        绘制场景
        
        Args:
            surface: 目标表面
            camera: 摄像机对象
        """
        # 获取可见区域
        visible_area = camera.get_visible_area()
        
        # 绘制地面瓦片
        for tile in self.tiles:
            # 检查是否在可见区域内
            if (visible_area[0] <= tile["x"] <= visible_area[2] and
                visible_area[1] <= tile["y"] <= visible_area[3]):
                
                # 获取屏幕坐标
                screen_x, screen_y = camera.world_to_screen(tile["x"], tile["y"])
                
                # 绘制瓦片
                if tile["image"]:
                    surface.blit(tile["image"], (screen_x, screen_y))
        
        # 收集所有需要按深度排序的对象
        all_objects = []
        
        # 添加场景对象
        for obj in self.objects:
            obj_entity = type('Object', (), {
                'cartesian_x': obj["x"],
                'cartesian_y': obj["y"],
                'width': obj["width"],
                'height': obj["height"],
                'image': obj["image"],
                'draw': lambda s, c, o=obj: s.blit(o["image"], c.world_to_screen(o["x"], o["y"]))
            })
            all_objects.append(obj_entity)
        
        # 添加NPC
        all_objects.extend(self.npcs)
        
        # 按深度排序
        sorted_objects = sort_entities_by_depth(all_objects)
        
        # 绘制对象和NPC
        for obj in sorted_objects:
            if hasattr(obj, 'draw'):
                obj.draw(surface, camera)
            else:
                # 场景对象
                screen_x, screen_y = camera.world_to_screen(obj.cartesian_x, obj.cartesian_y)
                surface.blit(obj.image, (screen_x, screen_y))
        
        # 绘制出口提示
        for name, exit in self.exits.items():
            # 检查是否在可见区域内
            if (visible_area[0] <= exit["x"] <= visible_area[2] and
                visible_area[1] <= exit["y"] <= visible_area[3]):
                
                # 获取屏幕坐标
                screen_x, screen_y = camera.world_to_screen(exit["x"], exit["y"])
                
                # 绘制出口提示
                font = pygame.font.Font(None, 20)
                text = font.render(f"Exit: {name}", True, WHITE)
                surface.blit(text, (screen_x, screen_y - 20))
    
    def generate_random_scene(self, tile_type="grass"):
        """
        生成随机场景
        
        Args:
            tile_type: 主要瓦片类型
        """
        # 生成地面瓦片
        tile_size = 64
        for x in range(0, self.width, tile_size):
            for y in range(0, self.height, tile_size):
                # 随机添加一些不同类型的瓦片
                if random.random() < 0.1:
                    variant = random.choice(["stone", "dirt"])
                    self.add_tile(x, y, variant)
                else:
                    self.add_tile(x, y, tile_type)
        
        # 添加随机对象
        num_objects = random.randint(10, 30)
        for _ in range(num_objects):
            x = random.randint(100, self.width - 100)
            y = random.randint(100, self.height - 100)
            obj_type = random.choice(["tree", "rock", "tree", "rock", "house"])
            self.add_object(x, y, obj_type)
        
        # 添加入口和出口
        self.add_entrance("main", self.width // 2, self.height // 2)
        self.add_exit("north", self.width // 2, 50, "scene_2", "south")
        self.add_exit("south", self.width // 2, self.height - 50, "scene_3", "north")
        self.add_exit("east", self.width - 50, self.height // 2, "scene_4", "west")
        self.add_exit("west", 50, self.height // 2, "scene_5", "east")