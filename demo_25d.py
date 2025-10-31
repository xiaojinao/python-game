"""
简单的2.5D游戏DEMO
用于测试摄像机和NPC对话功能
"""
import pygame
import sys
import math
import random
from src.config import *
from src.utils.game_utils import get_available_font, draw_text
from src.utils.isometric import cartesian_to_isometric, isometric_to_cartesian, sort_entities_by_depth
from src.utils.camera import Camera
from src.entities.npc import NPC
from src.ui.dialogue import DialogueSystem

# 等距视角瓦片设置
TILE_WIDTH = 64
TILE_HEIGHT = 32


class SimpleNPC:
    """简化的NPC类，用于DEMO"""
    
    def __init__(self, x, y, name, color, dialogue_text):
        """
        初始化NPC
        
        Args:
            x: X坐标
            y: Y坐标
            name: NPC名称
            color: NPC颜色
            dialogue_text: 对话文本
        """
        self.name = name
        self.color = color
        self.dialogue_text = dialogue_text
        
        # 转换为等距坐标
        iso_x, iso_y = cartesian_to_isometric(x * TILE_WIDTH, y * TILE_HEIGHT)
        
        # 创建矩形
        self.rect = pygame.Rect(iso_x - 20, iso_y - 40, 40, 40)
        
        # 移动参数
        self.speed = 50
        self.direction = 0
        self.move_timer = 0
        self.move_duration = 2.0
        self.pause_duration = 1.0
        self.moving = False
        
        # 动画参数
        self.animation_timer = 0
        self.animation_speed = 0.2
        self.animation_frame = 0
    
    def update(self, dt):
        """
        更新NPC状态
        
        Args:
            dt: 时间增量（秒）
        """
        # 更新移动计时器
        self.move_timer += dt
        
        if self.moving:
            if self.move_timer >= self.move_duration:
                self.moving = False
                self.move_timer = 0
                # 随机选择新方向
                self.direction = random.uniform(0, 2 * math.pi)
            else:
                # 移动
                dx = math.cos(self.direction) * self.speed * dt
                dy = math.sin(self.direction) * self.speed * dt
                
                self.rect.x += dx
                self.rect.y += dy
        else:
            if self.move_timer >= self.pause_duration:
                self.moving = True
                self.move_timer = 0
        
        # 更新动画
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
    
    def draw(self, surface, offset_x, offset_y):
        """
        绘制NPC
        
        Args:
            surface: 目标表面
            offset_x: X偏移量
            offset_y: Y偏移量
        """
        screen_x = self.rect.x - offset_x
        screen_y = self.rect.y - offset_y
        
        # 绘制阴影
        shadow_size = 30
        shadow_surface = pygame.Surface((shadow_size, shadow_size), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, (0, 0, 0, 128), (0, 0, shadow_size, shadow_size))
        surface.blit(shadow_surface, (screen_x + self.rect.width // 2 - shadow_size // 2, screen_y + self.rect.height - 10))
        
        # 绘制身体
        body_height = 30
        body_width = 20
        body_y_offset = 10 + math.sin(self.animation_frame * 0.5) * 2 if self.moving else 0
        
        pygame.draw.rect(surface, self.color, 
                         (screen_x + self.rect.width // 2 - body_width // 2, 
                          screen_y + body_y_offset, 
                          body_width, body_height))
        
        # 绘制头部
        head_size = 15
        pygame.draw.circle(surface, self.color, 
                          (screen_x + self.rect.width // 2, 
                           screen_y + body_y_offset - head_size // 2), 
                          head_size // 2)
        
        # 绘制眼睛
        eye_size = 3
        eye_y = screen_y + body_y_offset - head_size // 2
        pygame.draw.circle(surface, (255, 255, 255), 
                          (screen_x + self.rect.width // 2 - 3, eye_y), 
                          eye_size)
        pygame.draw.circle(surface, (255, 255, 255), 
                          (screen_x + self.rect.width // 2 + 3, eye_y), 
                          eye_size)
        
        # 绘制名称 - 使用中文字体
        font_name = get_available_font()
        if font_name:
            font = pygame.font.SysFont(font_name, 16)
        else:
            font = pygame.font.Font(None, 16)
        name_text = font.render(self.name, True, WHITE)
        name_rect = name_text.get_rect(center=(screen_x + self.rect.width // 2, screen_y - 10))
        surface.blit(name_text, name_rect)


class SimplePlayer:
    """简化的玩家类，用于DEMO"""
    
    def __init__(self, x, y):
        """
        初始化玩家
        
        Args:
            x: X坐标
            y: Y坐标
        """
        # 转换为等距坐标
        iso_x, iso_y = cartesian_to_isometric(x * TILE_WIDTH, y * TILE_HEIGHT)
        
        # 创建矩形（更大）
        self.rect = pygame.Rect(iso_x - 30, iso_y - 60, 60, 60)
        
        # 移动参数
        self.speed = 200
        self.direction = 0
        
        # 动画参数
        self.animation_timer = 0
        self.animation_speed = 0.1
        self.animation_frame = 0
    
    def update(self, keys, dt):
        """
        更新玩家状态
        
        Args:
            keys: 按键状态
            dt: 时间增量（秒）
        """
        # 重置移动
        dx = 0
        dy = 0
        moving = False
        
        # 处理输入
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed * dt
            moving = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed * dt
            moving = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed * dt
            moving = True
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed * dt
            moving = True
        
        # 更新位置
        self.rect.x += dx
        self.rect.y += dy
        
        # 更新动画
        if moving:
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.animation_frame = (self.animation_frame + 1) % 4
    
    def draw(self, surface, offset_x, offset_y):
        """
        绘制玩家
        
        Args:
            surface: 目标表面
            offset_x: X偏移量
            offset_y: Y偏移量
        """
        screen_x = self.rect.x - offset_x
        screen_y = self.rect.y - offset_y
        
        # 绘制阴影
        shadow_size = 30
        shadow_surface = pygame.Surface((shadow_size, shadow_size), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, (0, 0, 0, 128), (0, 0, shadow_size, shadow_size))
        surface.blit(shadow_surface, (screen_x + self.rect.width // 2 - shadow_size // 2, screen_y + self.rect.height - 10))
        
        # 绘制身体（更大更明显）
        body_height = 50  # 增大身体高度
        body_width = 40   # 增大身体宽度
        body_y_offset = 10 + math.sin(self.animation_frame * 0.5) * 2 if self.animation_timer > 0 else 0
        
        # 绘制蓝色身体
        pygame.draw.rect(surface, (0, 100, 255), 
                         (screen_x + self.rect.width // 2 - body_width // 2, 
                          screen_y + body_y_offset, 
                          body_width, body_height))
        
        # 绘制头部（更大）
        head_size = 35  # 增大头的大小
        pygame.draw.circle(surface, (255, 200, 150), 
                          (screen_x + self.rect.width // 2, 
                           screen_y + body_y_offset - head_size // 2), 
                          head_size // 2)
        
        # 绘制眼睛（更大）
        eye_size = 8  # 增大眼睛大小
        eye_y = screen_y + body_y_offset - head_size // 2
        pygame.draw.circle(surface, (0, 0, 0), 
                          (screen_x + self.rect.width // 2 - 8, eye_y), 
                          eye_size)
        pygame.draw.circle(surface, (0, 0, 0), 
                          (screen_x + self.rect.width // 2 + 8, eye_y), 
                          eye_size)
        
        # 绘制玩家标记（更明显的边框）
        pygame.draw.rect(surface, (255, 255, 0), 
                         (screen_x + self.rect.width // 2 - body_width // 2 - 2, 
                          screen_y + body_y_offset - 2, 
                          body_width + 4, body_height + 4), 3)  # 增加边框宽度
        
        # 添加额外的玩家标记（顶部三角形）
        triangle_points = [
            (screen_x + self.rect.width // 2, screen_y + body_y_offset - head_size - 10),
            (screen_x + self.rect.width // 2 - 10, screen_y + body_y_offset - head_size + 5),
            (screen_x + self.rect.width // 2 + 10, screen_y + body_y_offset - head_size + 5)
        ]
        pygame.draw.polygon(surface, (255, 255, 0), triangle_points)


class Simple25DDemo:
    """简单的2.5D游戏DEMO"""
    
    def __init__(self):
        """初始化DEMO"""
        pygame.init()
        
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("2.5D游戏DEMO - 摄像机和NPC对话测试")
        
        # 创建时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.running = True
        self.paused = False
        self.game_state = "PLAYING"  # PLAYING, DIALOGUE
        
        # 初始化字体 - 使用中文字体
        font_name = get_available_font()
        if font_name:
            self.font = pygame.font.SysFont(font_name, 24)
            self.small_font = pygame.font.SysFont(font_name, 18)
        else:
            # 如果没有找到中文字体，使用默认字体
            self.font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 18)
        
        # 初始化摄像机
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # 初始化玩家
        self.player = SimplePlayer(15, 15)  # 修改玩家初始位置到地图中心附近
        
        # 初始化NPC
        self.npcs = []
        self._create_npcs()
        
        # 初始化对话系统
        self.dialogue_system = DialogueSystem()
        
        # 场景瓦片
        self.tiles = []
        self._create_tiles()
    
    def _create_npcs(self):
        """创建NPC"""
        # 村长
        elder = SimpleNPC(15, 15, "村长", (100, 50, 0), 
                         ["欢迎来到我们的村庄！", 
                          "最近村庄附近出现了一些奇怪的事情。",
                          "如果你能帮助我们，我们将非常感激。"])
        self.npcs.append(elder)
        
        # 商人
        merchant = SimpleNPC(5, 5, "商人", (0, 100, 100), 
                           ["你好，旅行者！", 
                            "我有一些商品可以出售给你。",
                            "如果你需要什么，随时可以来找我。"])
        self.npcs.append(merchant)
        
        # 村民
        villager1 = SimpleNPC(20, 5, "村民", (100, 100, 0), 
                             ["你好！", 
                              "今天天气真好。"])
        self.npcs.append(villager1)
        
        # 对话村民
        dialogue_villager = SimpleNPC(5, 15, "对话村民", (150, 150, 50), 
                                     ["你好，旅行者！", 
                                      "你看起来很疲惫，需要休息吗？"])
        self.npcs.append(dialogue_villager)
        
        # 任务村民
        quest_villager = SimpleNPC(15, 5, "任务村民", (100, 150, 100), 
                                  ["你好，勇敢的冒险者！", 
                                   "我有一个任务想请你帮忙。"])
        self.npcs.append(quest_villager)
        
        # 守卫
        guard = SimpleNPC(25, 15, "守卫", (150, 50, 50), 
                         ["站住！你是谁？", 
                          "哦，你是旅行者啊。",
                          "欢迎来到我们的村庄，但要遵守这里的规则。"])
        self.npcs.append(guard)
        
        # 儿童
        child = SimpleNPC(10, 20, "儿童", (255, 150, 150), 
                         ["你好，大哥哥/大姐姐！", 
                          "你能陪我玩吗？",
                          "我想听你讲讲外面的故事。"])
        self.npcs.append(child)
        
        # 玩家已在__init__方法中初始化，不需要重复初始化
    
    def _create_tiles(self):
        """创建场景瓦片"""
        for x in range(30):
            for y in range(30):
                self.tiles.append((x, y))
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # 根据游戏状态处理不同的事件
            if self.game_state == "PLAYING":
                self._handle_playing_events(event)
            elif self.game_state == "DIALOGUE":
                self._handle_dialogue_events(event)
    
    def _handle_playing_events(self, event):
        """处理游戏中的事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # 暂停游戏
                self.paused = not self.paused
            
            elif event.key == pygame.K_SPACE:
                # 互动
                self._interact()
    
    def _handle_dialogue_events(self, event):
        """处理对话事件"""
        if event.type == pygame.KEYDOWN:
            # 直接将所有按键事件传递给对话系统处理
            self.dialogue_system.handle_input(event)
            
            # 如果对话系统不再活跃，返回游戏状态
            if not self.dialogue_system.is_active():
                self.game_state = "PLAYING"
    
    def _interact(self):
        """处理互动"""
        # 获取玩家在等距坐标中的位置
        player_iso_x = self.player.rect.x + self.player.rect.width // 2
        player_iso_y = self.player.rect.y + self.player.rect.height // 2
        player_cart_x, player_cart_y = isometric_to_cartesian(player_iso_x, player_iso_y)
        player_tile_x = int(player_cart_x // TILE_WIDTH)
        player_tile_y = int(player_cart_y // TILE_HEIGHT)
        
        # 检查附近的NPC
        for npc in self.npcs:
            npc_iso_x = npc.rect.x + npc.rect.width // 2
            npc_iso_y = npc.rect.y + npc.rect.height // 2
            npc_cart_x, npc_cart_y = isometric_to_cartesian(npc_iso_x, npc_iso_y)
            npc_tile_x = int(npc_cart_x // TILE_WIDTH)
            npc_tile_y = int(npc_cart_y // TILE_HEIGHT)
            
            # 检查是否相邻
            if abs(player_tile_x - npc_tile_x) <= 1 and abs(player_tile_y - npc_tile_y) <= 1:
                # 开始对话
                if npc.name == "村长":
                    # 为村长添加选择项
                    choices = ["我想了解更多关于村庄的事情", "我愿意帮助你们", "再见"]
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name, choices, self._handle_village_elder_choice)
                elif npc.name == "商人":
                    # 为商人添加选择项
                    choices = ["看看你的商品", "了解这个村庄的情况", "再见"]
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name, choices, self._handle_merchant_choice)
                elif npc.name == "守卫":
                    # 为守卫添加选择项
                    choices = ["我想了解村庄的规则", "我只是一个旅行者", "再见"]
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name, choices, self._handle_guard_choice)
                elif npc.name == "对话村民":
                    # 为对话村民添加选择项
                    choices = ["是的，我需要休息", "不用了，谢谢", "再见"]
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name, choices, self._handle_dialogue_villager_choice)
                elif npc.name == "任务村民":
                    # 为任务村民添加选择项
                    choices = ["我愿意接受任务", "告诉我更多细节", "再见"]
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name, choices, self._handle_quest_villager_choice)
                else:
                    # 其他NPC没有选择项
                    self.dialogue_system.start_dialogue(npc.dialogue_text, npc.name)
                
                self.game_state = "DIALOGUE"
                return
    
    def _handle_village_elder_choice(self, choice_index):
        """处理村长对话选择"""
        if choice_index == 0:  # "我想了解更多关于村庄的事情"
            self.dialogue_system.start_dialogue(
                ["我们的村庄已经存在了数百年。",
                 "我们以农业和手工艺为生。",
                 "最近，森林里出现了一些奇怪的生物。",
                 "如果你能帮助我们调查，我们将非常感激。"],
                "村长",
                ["我会去调查森林", "我需要更多信息", "我需要准备一下"],
                self._handle_elder_investigation_choice
            )
        elif choice_index == 1:  # "我愿意帮助你们"
            self.dialogue_system.start_dialogue(
                ["太好了！你真是个善良的人。",
                 "请先去调查东边的森林。",
                 "小心那些奇怪的生物。",
                 "如果你成功了，村民会永远记住你的恩情。"],
                "村长",
                ["我这就出发", "我需要一些装备", "再见"],
                self._handle_elder_help_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_elder_investigation_choice(self, choice_index):
        """处理村长调查选择"""
        if choice_index == 0:  # "我会去调查森林"
            self.dialogue_system.start_dialogue(
                ["太好了！这是森林的地图。",
                 "请小心，那些生物很危险。",
                 "如果你需要帮助，可以找守卫。",
                 "祝你好运，勇敢的冒险者！"],
                "村长",
                ["谢谢，我会小心的", "再见"],
                self._handle_elder_final_choice
            )
        elif choice_index == 1:  # "我需要更多信息"
            self.dialogue_system.start_dialogue(
                ["那些生物出现在一周前。",
                 "它们看起来像是变异的野兽。",
                 "守卫已经尝试过对抗它们，但失败了。",
                 "我们认为它们可能与古老的诅咒有关。"],
                "村长",
                ["我会去调查森林", "这听起来很危险", "再见"],
                self._handle_elder_investigation_choice
            )
        elif choice_index == 2:  # "我需要准备一下"
            self.dialogue_system.start_dialogue(
                ["当然，做好准备很重要。",
                 "你可以去商人那里购买一些物品。",
                 "也可以找守卫了解一些战斗技巧。",
                 "准备好了再来找我吧。"],
                "村长",
                ["再见"],
                self._handle_elder_final_choice
            )
    
    def _handle_elder_help_choice(self, choice_index):
        """处理村长帮助选择"""
        if choice_index == 0:  # "我这就出发"
            self.dialogue_system.start_dialogue(
                ["祝你好运！",
                 "我们全村人都会为你祈祷。",
                 "如果你成功了，请尽快回来报告。"],
                "村长",
                ["再见"],
                self._handle_elder_final_choice
            )
        elif choice_index == 1:  # "我需要一些装备"
            self.dialogue_system.start_dialogue(
                ["当然，你可以去商人那里看看。",
                 "告诉他是我派你去的，他会给你优惠。",
                 "祝你好运！"],
                "村长",
                ["谢谢，我会去的", "再见"],
                self._handle_elder_final_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_elder_final_choice(self, choice_index):
        """处理村长最终选择"""
        self.game_state = "PLAYING"
    
    def _handle_merchant_choice(self, choice_index):
        """处理商人对话选择"""
        if choice_index == 0:  # "看看你的商品"
            self.dialogue_system.start_dialogue(
                ["我有一些武器、药水和护甲。",
                 "武器可以帮你对抗那些生物。",
                 "药水可以恢复你的生命值。",
                 "护甲可以减少你受到的伤害。"],
                "商人",
                ["我想买一把剑", "我需要一些药水", "我需要护甲", "我只是看看"],
                self._handle_merchant_goods_choice
            )
        elif choice_index == 1:  # "了解这个村庄的情况"
            self.dialogue_system.start_dialogue(
                ["这个村庄曾经很和平。",
                 "但最近森林里出现了奇怪的生物。",
                 "村长正在寻找勇敢的冒险者来帮助。",
                 "如果你能帮助他们，你会得到丰厚的奖励。"],
                "商人",
                ["我愿意帮助他们", "这听起来很危险", "再见"],
                self._handle_merchant_village_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_merchant_goods_choice(self, choice_index):
        """处理商人商品选择"""
        if choice_index == 0:  # "我想买一把剑"
            self.dialogue_system.start_dialogue(
                ["这是一把锋利的铁剑。",
                 "它可以帮你对抗那些生物。",
                 "价格是100金币。"],
                "商人",
                ["我买了", "太贵了", "再见"],
                self._handle_merchant_final_choice
            )
        elif choice_index == 1:  # "我需要一些药水"
            self.dialogue_system.start_dialogue(
                ["这些是治疗药水。",
                 "每瓶可以恢复50点生命值。",
                 "价格是30金币一瓶。"],
                "商人",
                ["我买一瓶", "我买三瓶", "太贵了", "再见"],
                self._handle_merchant_final_choice
            )
        elif choice_index == 2:  # "我需要护甲"
            self.dialogue_system.start_dialogue(
                ["这是一件坚固的皮甲。",
                 "它可以减少你受到的伤害。",
                 "价格是150金币。"],
                "商人",
                ["我买了", "太贵了", "再见"],
                self._handle_merchant_final_choice
            )
        elif choice_index == 3:  # "我只是看看"
            self.dialogue_system.start_dialogue(
                ["当然，欢迎随时来看看。",
                 "如果你需要什么，随时告诉我。"],
                "商人",
                ["谢谢", "再见"],
                self._handle_merchant_final_choice
            )
    
    def _handle_merchant_village_choice(self, choice_index):
        """处理商人村庄情况选择"""
        if choice_index == 0:  # "我愿意帮助他们"
            self.dialogue_system.start_dialogue(
                ["太好了！你真是个善良的人。",
                 "村长会给你详细的任务说明。",
                 "如果你需要装备，可以来找我。",
                 "我会给你优惠的。"],
                "商人",
                ["谢谢", "再见"],
                self._handle_merchant_final_choice
            )
        elif choice_index == 1:  # "这听起来很危险"
            self.dialogue_system.start_dialogue(
                ["确实很危险，但报酬也很丰厚。",
                 "如果你成功了，你会成为村庄的英雄。",
                 "而且，我会给你最好的装备。",
                 "考虑一下吧。"],
                "商人",
                ["我考虑一下", "我还是不去了", "再见"],
                self._handle_merchant_final_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_merchant_final_choice(self, choice_index):
        """处理商人最终选择"""
        self.game_state = "PLAYING"
    
    def _handle_guard_choice(self, choice_index):
        """处理守卫对话选择"""
        if choice_index == 0:  # "我想了解村庄的规则"
            self.dialogue_system.start_dialogue(
                ["村庄的规则很简单。",
                 "不要伤害村民，不要偷窃。",
                 "晚上10点后不要在街上逗留。",
                 "不要进入东边的森林，那里很危险。"],
                "守卫",
                ["我明白了", "为什么不能进入东边的森林", "再见"],
                self._handle_guard_rules_choice
            )
        elif choice_index == 1:  # "我只是一个旅行者"
            self.dialogue_system.start_dialogue(
                ["欢迎来到我们的村庄，旅行者。",
                 "如果你需要住宿，可以去村庄西边的旅馆。",
                 "如果你需要食物，可以去村庄中心的餐厅。",
                 "祝你在我们的村庄过得愉快。"],
                "守卫",
                ["谢谢", "再见"],
                self._handle_guard_final_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_guard_rules_choice(self, choice_index):
        """处理守卫规则选择"""
        if choice_index == 0:  # "我明白了"
            self.dialogue_system.start_dialogue(
                ["很好，希望你在我们的村庄过得愉快。",
                 "如果你需要帮助，可以随时找我。",
                 "祝你好运！"],
                "守卫",
                ["谢谢", "再见"],
                self._handle_guard_final_choice
            )
        elif choice_index == 1:  # "为什么不能进入东边的森林"
            self.dialogue_system.start_dialogue(
                ["东边的森林最近出现了奇怪的生物。",
                 "它们非常危险，已经伤害了一些村民。",
                 "我们尝试过清除它们，但失败了。",
                 "村长正在寻找勇敢的冒险者来帮助。"],
                "守卫",
                ["我愿意帮助他们", "这听起来很危险", "再见"],
                self._handle_guard_forest_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_guard_forest_choice(self, choice_index):
        """处理守卫森林选择"""
        if choice_index == 0:  # "我愿意帮助他们"
            self.dialogue_system.start_dialogue(
                ["太好了！你真是个勇敢的人。",
                 "你可以去找村长了解更多信息。",
                 "如果你需要装备，可以去找商人。",
                 "祝你好运，勇敢的冒险者！"],
                "守卫",
                ["谢谢", "再见"],
                self._handle_guard_final_choice
            )
        elif choice_index == 1:  # "这听起来很危险"
            self.dialogue_system.start_dialogue(
                ["确实很危险，但报酬也很丰厚。",
                 "如果你成功了，你会成为村庄的英雄。",
                 "考虑一下吧。"],
                "守卫",
                ["我考虑一下", "再见"],
                self._handle_guard_final_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_guard_final_choice(self, choice_index):
        """处理守卫最终选择"""
        self.game_state = "PLAYING"
    
    def _handle_dialogue_villager_choice(self, choice_index):
        """处理对话村民选择"""
        if choice_index == 0:  # "是的，我需要休息"
            self.dialogue_system.start_dialogue(
                ["村庄西边有一家不错的旅馆。",
                 "老板人很好，你可以去那里休息。",
                 "告诉他是我介绍你去的，他会给你优惠。"],
                "对话村民",
                ["谢谢，我会去的", "再见"],
                self._handle_dialogue_villager_final_choice
            )
        elif choice_index == 1:  # "不用了，谢谢"
            self.dialogue_system.start_dialogue(
                ["好的，如果你改变主意，随时可以来找我。",
                 "祝你在我们的村庄过得愉快。"],
                "对话村民",
                ["谢谢", "再见"],
                self._handle_dialogue_villager_final_choice
            )
        elif choice_index == 2:  # "再见"
            self.game_state = "PLAYING"
    
    def _handle_dialogue_villager_final_choice(self, choice_index):
        """处理对话村民最终选择"""
        self.game_state = "PLAYING"
    
    def update(self, dt):
        """
        更新游戏状态
        
        Args:
            dt: 时间增量（秒）
        """
        if self.game_state == "PLAYING" and not self.paused:
            # 更新玩家
            keys = pygame.key.get_pressed()
            self.player.update(keys, dt)
            
            # 更新摄像机 - 直接设置摄像机位置为玩家位置
            player_iso_x = self.player.rect.x + self.player.rect.width // 2
            player_iso_y = self.player.rect.y + self.player.rect.height // 2
            self.camera.x = player_iso_x
            self.camera.y = player_iso_y
            
            # 更新NPC
            for npc in self.npcs:
                npc.update(dt)
            
            # 更新对话系统
            self.dialogue_system.update(dt)
            
            # 打印调试信息
            if hasattr(self, '_debug_counter'):
                self._debug_counter += 1
            else:
                self._debug_counter = 0
                
            if self._debug_counter % 60 == 0:  # 每秒打印一次
                player_cart_x, player_cart_y = isometric_to_cartesian(
                    self.player.rect.x + self.player.rect.width // 2, 
                    self.player.rect.y + self.player.rect.height // 2
                )
                player_iso_x = self.player.rect.x + self.player.rect.width // 2
                player_iso_y = self.player.rect.y + self.player.rect.height // 2
                print(f"玩家位置: 笛卡尔({player_cart_x:.0f}, {player_cart_y:.0f}), 等距({player_iso_x:.0f}, {player_iso_y:.0f})")
                print(f"摄像机位置: ({self.camera.x:.0f}, {self.camera.y:.0f})")
                print(f"按键状态: W={keys[pygame.K_w]}, A={keys[pygame.K_a]}, S={keys[pygame.K_s]}, D={keys[pygame.K_d]}")
                print("---")
        
        elif self.game_state == "DIALOGUE":
            # 更新对话系统
            self.dialogue_system.update(dt)
    
    def draw(self):
        """绘制游戏画面"""
        # 清空屏幕
        self.screen.fill((50, 50, 50))
        
        # 绘制场景
        self._draw_scene()
        
        # 根据游戏状态绘制不同内容
        if self.game_state == "PLAYING":
            # 绘制控制提示
            self._draw_controls()
        elif self.game_state == "DIALOGUE":
            # 绘制对话界面
            self._draw_dialogue()
        
        # 如果游戏暂停，绘制暂停提示
        if self.paused:
            pause_text = self.font.render("游戏暂停", True, WHITE)
            pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(pause_text, pause_rect)
        
        # 更新显示
        pygame.display.flip()
    
    def _draw_scene(self):
        """绘制场景"""
        # 创建临时表面用于绘制场景
        scene_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        # 绘制瓦片
        for x, y in self.tiles:
            # 转换为等距坐标
            iso_x, iso_y = cartesian_to_isometric(x * TILE_WIDTH, y * TILE_HEIGHT)
            
            # 计算在屏幕上的位置
            screen_x = iso_x - self.camera.x + SCREEN_WIDTH // 2
            screen_y = iso_y - self.camera.y + SCREEN_HEIGHT // 2
            
            # 只绘制可见的瓦片
            if -100 < screen_x < SCREEN_WIDTH + 100 and -100 < screen_y < SCREEN_HEIGHT + 100:
                # 绘制瓦片
                points = [
                    (screen_x, screen_y),
                    (screen_x + TILE_WIDTH // 2, screen_y + TILE_HEIGHT // 2),
                    (screen_x, screen_y + TILE_HEIGHT),
                    (screen_x - TILE_WIDTH // 2, screen_y + TILE_HEIGHT // 2)
                ]
                
                # 根据位置选择颜色
                if (x + y) % 2 == 0:
                    color = (100, 150, 100)  # 浅绿色
                else:
                    color = (80, 130, 80)  # 深绿色
                
                pygame.draw.polygon(scene_surface, color, points)
                pygame.draw.polygon(scene_surface, (60, 100, 60), points, 1)
        
        # 获取所有实体并按深度排序
        all_entities = []
        
        # 添加玩家
        player_cart_x, player_cart_y = isometric_to_cartesian(
            self.player.rect.x + self.player.rect.width // 2, 
            self.player.rect.y + self.player.rect.height // 2
        )
        all_entities.append({
            "entity": self.player,
            "x": player_cart_x,
            "y": player_cart_y
        })
        
        # 添加NPC
        for npc in self.npcs:
            npc_cart_x, npc_cart_y = isometric_to_cartesian(
                npc.rect.x + npc.rect.width // 2, 
                npc.rect.y + npc.rect.height // 2
            )
            all_entities.append({
                "entity": npc,
                "x": npc_cart_x,
                "y": npc_cart_y
            })
        
        # 按深度排序实体
        sorted_entities = sorted(all_entities, key=lambda e: (e["y"], e["x"]))
        
        # 绘制实体
        for entity_data in sorted_entities:
            entity = entity_data["entity"]
            entity.draw(scene_surface, self.camera.x - SCREEN_WIDTH // 2, self.camera.y - SCREEN_HEIGHT // 2)
        
        # 绘制玩家位置标记（调试用）
        player_iso_x = self.player.rect.x + self.player.rect.width // 2 - (self.camera.x - SCREEN_WIDTH // 2)
        player_iso_y = self.player.rect.y + self.player.rect.height // 2 - (self.camera.y - SCREEN_HEIGHT // 2)
        pygame.draw.circle(scene_surface, (255, 0, 0), (int(player_iso_x), int(player_iso_y)), 10)
        
        # 绘制玩家坐标信息（调试用）
        player_cart_x_debug, player_cart_y_debug = isometric_to_cartesian(
            self.player.rect.x + self.player.rect.width // 2, 
            self.player.rect.y + self.player.rect.height // 2
        )
        debug_text = self.small_font.render(f"玩家坐标: ({player_cart_x_debug:.0f}, {player_cart_y_debug:.0f})", True, (255, 255, 255))
        scene_surface.blit(debug_text, (10, 10))
        
        # 绘制玩家屏幕坐标（调试用）
        screen_text = self.small_font.render(f"屏幕坐标: ({int(player_iso_x)}, {int(player_iso_y)})", True, (255, 255, 255))
        scene_surface.blit(screen_text, (10, 30))
        
        # 绘制场景到主屏幕
        self.screen.blit(scene_surface, (0, 0))
    
    def _draw_controls(self):
        """绘制控制提示"""
        controls_y = SCREEN_HEIGHT - 120
        controls = [
            "方向键/WASD: 移动",
            "空格: 与NPC对话",
            "ESC: 暂停",
            "玩家: 蓝色带黄色边框"
        ]
        
        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, WHITE)
            self.screen.blit(control_text, (10, controls_y + i * 20))
    
    def _draw_dialogue(self):
        """绘制对话界面"""
        self.dialogue_system.draw(self.screen)
    
    def run(self):
        """运行游戏主循环"""
        while self.running:
            # 计算时间增量
            dt = self.clock.tick(FPS) / 1000.0
            
            # 处理事件
            self.handle_events()
            
            # 更新游戏状态
            self.update(dt)
            
            # 绘制游戏画面
            self.draw()
        
        # 退出游戏
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    demo = Simple25DDemo()
    demo.run()


if __name__ == "__main__":
    main()