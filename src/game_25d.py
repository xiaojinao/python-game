"""
2.5D游戏主类
整合所有2.5D游戏系统组件
"""
import pygame
import sys
import math
import random
from src.config import *
from src.utils.game_utils import load_image, load_sound, get_available_font, draw_text, create_particle_effect
from src.utils.isometric import cartesian_to_isometric, isometric_to_cartesian, sort_entities_by_depth
from src.utils.camera import Camera
from src.entities.player import Player
from src.entities.npc import NPC
from src.entities.interactive import InteractiveObject
from src.entities.character_stats import CharacterStats
from src.levels.scene import Scene
from src.levels.story import StoryManager
from src.ui.dialogue import DialogueSystem
from src.ui.inventory import Inventory
from src.audio import AudioManager


class Game25D:
    """2.5D游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        pygame.init()
        
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("2.5D互动剧情游戏")
        
        # 创建时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.running = True
        self.paused = False
        self.game_state = "MENU"  # MENU, PLAYING, DIALOGUE, INVENTORY, STATS, GAME_OVER
        
        # 初始化字体
        self.font = get_available_font(24)
        self.small_font = get_available_font(18)
        
        # 初始化音频
        self.audio_manager = AudioManager()
        
        # 初始化摄像机
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # 初始化场景
        self.current_scene = None
        self.scenes = {}
        
        # 初始化玩家
        self.player = None
        self.player_stats = None
        
        # 初始化UI系统
        self.dialogue_system = DialogueSystem()
        self.inventory = Inventory()
        
        # 初始化剧情管理器
        self.story_manager = StoryManager()
        
        # 粒子效果
        self.particles = []
        
        # 初始化游戏
        self._init_game()
    
    def _init_game(self):
        """初始化游戏内容"""
        # 创建玩家
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.player_stats = CharacterStats()
        
        # 创建场景
        self._create_scenes()
        
        # 设置初始场景
        self.change_scene("village")
        
        # 初始化剧情
        self._init_story()
        
        # 播放背景音乐
        self.audio_manager.play_music("main_theme", -1)
    
    def _create_scenes(self):
        """创建游戏场景"""
        # 村庄场景
        village = Scene("village", 20, 20)
        
        # 添加地面瓦片
        for x in range(20):
            for y in range(20):
                tile_type = "grass"
                if (x + y) % 5 == 0:
                    tile_type = "flower"
                village.add_tile(x, y, tile_type)
        
        # 添加建筑物
        village.add_object(5, 5, "house")
        village.add_object(10, 5, "shop")
        village.add_object(15, 5, "inn")
        
        # 添加NPC
        village.add_npc("village_elder", 7, 7, "village_elder", "村长")
        village.add_npc("shopkeeper", 12, 7, "shopkeeper", "店主")
        village.add_npc("villager1", 8, 12, "villager", "村民")
        village.add_npc("villager2", 14, 10, "villager", "村民")
        
        # 添加互动对象
        village.add_interactive_object("village_sign", 10, 15, "sign", "村庄公告板")
        village.add_interactive_object("village_chest", 6, 8, "chest", "宝箱")
        
        # 添加入口和出口
        village.add_exit("forest", 18, 18, "forest", 2, 2)
        
        self.scenes["village"] = village
        
        # 森林场景
        forest = Scene("forest", 30, 30)
        
        # 添加地面瓦片
        for x in range(30):
            for y in range(30):
                tile_type = "grass"
                if random.random() < 0.1:
                    tile_type = "tree"
                elif random.random() < 0.05:
                    tile_type = "rock"
                forest.add_tile(x, y, tile_type)
        
        # 添加NPC
        forest.add_npc("forest_spirit", 15, 15, "forest_spirit", "森林精灵")
        forest.add_npc("lost_traveler", 20, 20, "traveler", "迷路的旅人")
        
        # 添加互动对象
        forest.add_interactive_object("forest_chest1", 10, 10, "chest", "宝箱")
        forest.add_interactive_object("forest_chest2", 25, 25, "chest", "宝箱")
        forest.add_interactive_object("ancient_stone", 15, 10, "sign", "古老的石碑")
        
        # 添加入口和出口
        forest.add_exit("village", 2, 2, "village", 18, 18)
        forest.add_exit("cave", 28, 28, "cave", 2, 2)
        
        self.scenes["forest"] = forest
        
        # 洞穴场景
        cave = Scene("cave", 15, 15)
        
        # 添加地面瓦片
        for x in range(15):
            for y in range(15):
                tile_type = "stone_floor"
                if random.random() < 0.2:
                    tile_type = "stone_wall"
                cave.add_tile(x, y, tile_type)
        
        # 添加NPC
        cave.add_npc("cave_hermit", 7, 7, "hermit", "洞穴隐士")
        
        # 添加互动对象
        cave.add_interactive_object("cave_chest", 5, 5, "chest", "宝箱")
        cave.add_interactive_object("cave_lever", 10, 10, "lever", "杠杆")
        cave.add_interactive_object("cave_door", 12, 12, "door", "石门")
        
        # 添加入口和出口
        cave.add_exit("forest", 2, 2, "forest", 28, 28)
        
        self.scenes["cave"] = cave
    
    def _init_story(self):
        """初始化剧情"""
        # 添加主线任务
        main_quest = self.story_manager.add_quest(
            "main_quest",
            "拯救村庄",
            "村庄正受到神秘威胁，你需要找出原因并解决它。",
            "main"
        )
        
        # 添加任务步骤
        main_quest.add_step("talk_elder", "与村长对话", "与村庄的村长对话，了解更多信息。")
        main_quest.add_step("investigate_forest", "调查森林", "前往森林调查神秘威胁的来源。")
        main_quest.add_step("find_artifact", "找到神器", "在洞穴中找到能够拯救村庄的神器。")
        main_quest.add_step("return_village", "返回村庄", "带着神器返回村庄，拯救村民。")
        
        # 添加支线任务
        side_quest = self.story_manager.add_quest(
            "help_traveler",
            "帮助旅人",
            "一个旅人在森林中迷路了，帮助他找到回村庄的路。",
            "side"
        )
        
        side_quest.add_step("find_traveler", "找到旅人", "在森林中找到迷路的旅人。")
        side_quest.add_step("guide_traveler", "引导旅人", "将旅人安全带回村庄。")
    
    def change_scene(self, scene_name):
        """
        切换场景
        
        Args:
            scene_name: 场景名称
        """
        if scene_name in self.scenes:
            self.current_scene = self.scenes[scene_name]
            
            # 设置玩家位置（如果有入口）
            if hasattr(self, 'prev_scene') and hasattr(self, 'prev_exit'):
                exit_data = self.current_scene.get_entrance(self.prev_scene)
                if exit_data:
                    x, y = exit_data["x"], exit_data["y"]
                    iso_x, iso_y = cartesian_to_isometric(x * TILE_WIDTH, y * TILE_HEIGHT)
                    self.player.rect.x = iso_x
                    self.player.rect.y = iso_y
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # 根据游戏状态处理不同的事件
            if self.game_state == "MENU":
                self._handle_menu_events(event)
            elif self.game_state == "PLAYING":
                self._handle_playing_events(event)
            elif self.game_state == "DIALOGUE":
                self._handle_dialogue_events(event)
            elif self.game_state == "INVENTORY":
                self._handle_inventory_events(event)
            elif self.game_state == "STATS":
                self._handle_stats_events(event)
            elif self.game_state == "GAME_OVER":
                self._handle_game_over_events(event)
    
    def _handle_menu_events(self, event):
        """处理菜单事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.game_state = "PLAYING"
                self.audio_manager.play_sound("confirm")
            elif event.key == pygame.K_ESCAPE:
                self.running = False
    
    def _handle_playing_events(self, event):
        """处理游戏中的事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # 暂停游戏
                self.paused = not self.paused
                self.audio_manager.play_sound("pause")
            
            elif event.key == pygame.K_i:
                # 打开/关闭物品栏
                self.inventory.toggle_inventory()
                if self.inventory.open:
                    self.game_state = "INVENTORY"
                else:
                    self.game_state = "PLAYING"
                self.audio_manager.play_sound("open_menu")
            
            elif event.key == pygame.K_c:
                # 打开/关闭属性面板
                self.game_state = "STATS" if self.game_state != "STATS" else "PLAYING"
                self.audio_manager.play_sound("open_menu")
            
            elif event.key == pygame.K_SPACE:
                # 互动
                self._interact()
            
            elif event.key == pygame.K_1:
                # 使用技能1
                result = self.player_stats.use_skill("slash")
                if result["success"]:
                    self.audio_manager.play_sound("skill_slash")
                    # 创建技能效果
                    self._create_skill_effect("slash")
            
            elif event.key == pygame.K_2:
                # 使用技能2
                result = self.player_stats.use_skill("heal")
                if result["success"]:
                    self.audio_manager.play_sound("heal")
                    # 创建治疗效果
                    self._create_skill_effect("heal")
            
            elif event.key == pygame.K_3:
                # 使用技能3
                result = self.player_stats.use_skill("power_up")
                if result["success"]:
                    self.audio_manager.play_sound("buff")
                    # 创建增益效果
                    self._create_skill_effect("power_up")
    
    def _handle_dialogue_events(self, event):
        """处理对话事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not self.dialogue_system.next_dialogue():
                    # 对话结束
                    self.game_state = "PLAYING"
                    self.audio_manager.play_sound("close_dialogue")
            
            elif event.key == pygame.K_UP:
                self.dialogue_system.select_previous_option()
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_DOWN:
                self.dialogue_system.select_next_option()
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_RETURN:
                self.dialogue_system.confirm_selection()
                self.audio_manager.play_sound("confirm")
    
    def _handle_inventory_events(self, event):
        """处理物品栏事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_i:
                self.inventory.toggle_inventory()
                self.game_state = "PLAYING"
                self.audio_manager.play_sound("close_menu")
            
            elif event.key == pygame.K_LEFT:
                self.inventory.select_previous_slot()
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_RIGHT:
                self.inventory.select_next_slot()
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_UP:
                self.inventory.selected_slot = (self.inventory.selected_slot - self.inventory.width) % len(self.inventory.slots)
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_DOWN:
                self.inventory.selected_slot = (self.inventory.selected_slot + self.inventory.width) % len(self.inventory.slots)
                self.audio_manager.play_sound("select")
            
            elif event.key == pygame.K_RETURN:
                # 使用物品
                result = self.inventory.use_item(self.inventory.selected_slot, self.player_stats)
                if result["success"]:
                    self.audio_manager.play_sound("use_item")
                else:
                    self.audio_manager.play_sound("error")
    
    def _handle_stats_events(self, event):
        """处理属性面板事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_c:
                self.game_state = "PLAYING"
                self.audio_manager.play_sound("close_menu")
    
    def _handle_game_over_events(self, event):
        """处理游戏结束事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # 重新开始游戏
                self._init_game()
                self.game_state = "PLAYING"
            elif event.key == pygame.K_ESCAPE:
                self.running = False
    
    def _interact(self):
        """处理互动"""
        if not self.current_scene:
            return
        
        # 获取玩家在等距坐标中的位置
        player_iso_x = self.player.rect.x + self.player.rect.width // 2
        player_iso_y = self.player.rect.y + self.player.rect.height // 2
        player_cart_x, player_cart_y = isometric_to_cartesian(player_iso_x, player_iso_y)
        player_tile_x = int(player_cart_x // TILE_WIDTH)
        player_tile_y = int(player_cart_y // TILE_HEIGHT)
        
        # 检查附近的NPC
        for npc in self.current_scene.npcs:
            npc_iso_x = npc.rect.x + npc.rect.width // 2
            npc_iso_y = npc.rect.y + npc.rect.height // 2
            npc_cart_x, npc_cart_y = isometric_to_cartesian(npc_iso_x, npc_iso_y)
            npc_tile_x = int(npc_cart_x // TILE_WIDTH)
            npc_tile_y = int(npc_cart_y // TILE_HEIGHT)
            
            # 检查是否相邻
            if abs(player_tile_x - npc_tile_x) <= 1 and abs(player_tile_y - npc_tile_y) <= 1:
                # 开始对话
                self._start_dialogue(npc)
                return
        
        # 检查附近的互动对象
        for obj in self.current_scene.interactive_objects:
            obj_iso_x = obj.rect.x + obj.rect.width // 2
            obj_iso_y = obj.rect.y + obj.rect.height // 2
            obj_cart_x, obj_cart_y = isometric_to_cartesian(obj_iso_x, obj_iso_y)
            obj_tile_x = int(obj_cart_x // TILE_WIDTH)
            obj_tile_y = int(obj_cart_y // TILE_HEIGHT)
            
            # 检查是否相邻
            if abs(player_tile_x - obj_tile_x) <= 1 and abs(player_tile_y - obj_tile_y) <= 1:
                # 互动
                result = obj.interact(self.player)
                
                # 处理互动结果
                if result["success"]:
                    self.audio_manager.play_sound("interact")
                    
                    # 如果有奖励，添加到物品栏
                    if "rewards" in result:
                        for reward in result["rewards"]:
                            if reward["type"] == "item":
                                self.inventory.add_item(reward["id"], reward.get("quantity", 1))
                            elif reward["type"] == "gold":
                                self.inventory.add_gold(reward["amount"])
                    
                    # 如果有任务更新，更新任务
                    if "quest_update" in result:
                        quest_id = result["quest_update"]
                        self.story_manager.update_quest_progress(quest_id, 1)
                    
                    # 如果有对话，显示对话
                    if "dialogue" in result:
                        self.dialogue_system.start_dialogue(result["dialogue"])
                        self.game_state = "DIALOGUE"
                else:
                    self.audio_manager.play_sound("error")
                
                return
        
        # 检查是否在出口附近
        for exit_data in self.current_scene.exits:
            exit_tile_x = exit_data["x"]
            exit_tile_y = exit_data["y"]
            
            if abs(player_tile_x - exit_tile_x) <= 1 and abs(player_tile_y - exit_tile_y) <= 1:
                # 切换场景
                self.prev_scene = self.current_scene.name
                self.prev_exit = (exit_tile_x, exit_tile_y)
                self.change_scene(exit_data["target_scene"])
                self.audio_manager.play_sound("scene_change")
                return
    
    def _start_dialogue(self, npc):
        """
        开始对话
        
        Args:
            npc: NPC对象
        """
        # 获取NPC对话
        dialogue = npc.get_dialogue()
        
        # 检查是否有相关任务
        active_quests = self.story_manager.get_active_quests()
        for quest in active_quests:
            if quest.id in npc.quest_dialogues:
                dialogue = npc.quest_dialogues[quest.id]
                break
        
        # 开始对话系统
        self.dialogue_system.start_dialogue(dialogue)
        self.game_state = "DIALOGUE"
        self.audio_manager.play_sound("open_dialogue")
    
    def _create_skill_effect(self, skill_type):
        """
        创建技能效果
        
        Args:
            skill_type: 技能类型
        """
        if skill_type == "slash":
            # 斩击效果
            for i in range(10):
                angle = self.player.direction + random.uniform(-0.5, 0.5)
                speed = random.uniform(5, 10)
                self.particles.append(create_particle_effect(
                    self.player.rect.centerx,
                    self.player.rect.centery,
                    "slash",
                    angle=angle,
                    speed=speed
                ))
        
        elif skill_type == "heal":
            # 治疗效果
            for i in range(20):
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(1, 3)
                self.particles.append(create_particle_effect(
                    self.player.rect.centerx,
                    self.player.rect.centery,
                    "heal",
                    angle=angle,
                    speed=speed
                ))
        
        elif skill_type == "power_up":
            # 增益效果
            for i in range(15):
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(1, 2)
                self.particles.append(create_particle_effect(
                    self.player.rect.centerx,
                    self.player.rect.centery,
                    "buff",
                    angle=angle,
                    speed=speed
                ))
    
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
            
            # 更新玩家属性
            self.player_stats.update(dt)
            
            # 更新摄像机
            self.camera.update(self.player)
            
            # 更新当前场景
            if self.current_scene:
                self.current_scene.update(dt)
            
            # 更新粒子效果
            for particle in self.particles[:]:
                particle["life"] -= dt
                if particle["life"] <= 0:
                    self.particles.remove(particle)
                else:
                    # 更新粒子位置
                    particle["x"] += particle["dx"] * dt
                    particle["y"] += particle["dy"] * dt
                    particle["dy"] += particle["gravity"] * dt
            
            # 更新对话系统
            self.dialogue_system.update(dt)
        
        elif self.game_state == "DIALOGUE":
            # 更新对话系统
            self.dialogue_system.update(dt)
    
    def draw(self):
        """绘制游戏画面"""
        # 清空屏幕
        self.screen.fill(BLACK)
        
        # 根据游戏状态绘制不同内容
        if self.game_state == "MENU":
            self._draw_menu()
        elif self.game_state == "PLAYING":
            self._draw_game()
        elif self.game_state == "DIALOGUE":
            self._draw_game()
            self._draw_dialogue()
        elif self.game_state == "INVENTORY":
            self._draw_game()
            self._draw_inventory()
        elif self.game_state == "STATS":
            self._draw_game()
            self._draw_stats()
        elif self.game_state == "GAME_OVER":
            self._draw_game_over()
        
        # 更新显示
        pygame.display.flip()
    
    def _draw_menu(self):
        """绘制菜单"""
        # 绘制标题
        title_text = self.font.render("2.5D互动剧情游戏", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title_text, title_rect)
        
        # 绘制开始提示
        start_text = self.small_font.render("按空格键开始游戏", True, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(start_text, start_rect)
        
        # 绘制退出提示
        quit_text = self.small_font.render("按ESC键退出游戏", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(quit_text, quit_rect)
    
    def _draw_game(self):
        """绘制游戏画面"""
        if not self.current_scene:
            return
        
        # 创建临时表面用于绘制场景
        scene_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        # 绘制场景
        self.current_scene.draw(scene_surface, self.camera)
        
        # 获取所有实体并按深度排序
        all_entities = []
        
        # 添加玩家
        all_entities.append({
            "entity": self.player,
            "x": self.player.rect.x,
            "y": self.player.rect.y
        })
        
        # 添加NPC
        for npc in self.current_scene.npcs:
            all_entities.append({
                "entity": npc,
                "x": npc.rect.x,
                "y": npc.rect.y
            })
        
        # 添加互动对象
        for obj in self.current_scene.interactive_objects:
            all_entities.append({
                "entity": obj,
                "x": obj.rect.x,
                "y": obj.rect.y
            })
        
        # 按深度排序实体
        sorted_entities = sort_entities_by_depth(all_entities)
        
        # 绘制实体
        for entity_data in sorted_entities:
            entity = entity_data["entity"]
            
            # 计算实体在屏幕上的位置
            screen_x = entity.rect.x - self.camera.x + SCREEN_WIDTH // 2
            screen_y = entity.rect.y - self.camera.y + SCREEN_HEIGHT // 2
            
            # 绘制实体
            entity.draw(scene_surface, screen_x, screen_y)
        
        # 绘制粒子效果
        for particle in self.particles:
            screen_x = particle["x"] - self.camera.x + SCREEN_WIDTH // 2
            screen_y = particle["y"] - self.camera.y + SCREEN_HEIGHT // 2
            
            # 根据粒子类型绘制不同效果
            if particle["type"] == "slash":
                pygame.draw.circle(scene_surface, (255, 255, 255), (int(screen_x), int(screen_y)), int(particle["size"]))
            elif particle["type"] == "heal":
                pygame.draw.circle(scene_surface, (0, 255, 0), (int(screen_x), int(screen_y)), int(particle["size"]))
            elif particle["type"] == "buff":
                pygame.draw.circle(scene_surface, (255, 215, 0), (int(screen_x), int(screen_y)), int(particle["size"]))
        
        # 绘制场景到主屏幕
        self.screen.blit(scene_surface, (0, 0))
        
        # 绘制HUD
        self._draw_hud()
        
        # 如果游戏暂停，绘制暂停提示
        if self.paused:
            pause_text = self.font.render("游戏暂停", True, WHITE)
            pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(pause_text, pause_rect)
    
    def _draw_hud(self):
        """绘制HUD"""
        # 绘制生命值条
        health_percentage = self.player_stats.health / self.player_stats.max_health
        health_bar_width = 200
        health_bar_height = 20
        health_bar_x = 10
        health_bar_y = 10
        
        pygame.draw.rect(self.screen, (100, 0, 0), (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        pygame.draw.rect(self.screen, (255, 0, 0), (health_bar_x, health_bar_y, int(health_bar_width * health_percentage), health_bar_height))
        pygame.draw.rect(self.screen, WHITE, (health_bar_x, health_bar_y, health_bar_width, health_bar_height), 2)
        
        health_text = self.small_font.render(f"{self.player_stats.health}/{self.player_stats.max_health}", True, WHITE)
        self.screen.blit(health_text, (health_bar_x + 5, health_bar_y))
        
        # 绘制法力值条
        mana_percentage = self.player_stats.mana / self.player_stats.max_mana
        mana_bar_y = health_bar_y + health_bar_height + 5
        
        pygame.draw.rect(self.screen, (0, 0, 100), (health_bar_x, mana_bar_y, health_bar_width, health_bar_height))
        pygame.draw.rect(self.screen, (0, 0, 255), (health_bar_x, mana_bar_y, int(health_bar_width * mana_percentage), health_bar_height))
        pygame.draw.rect(self.screen, WHITE, (health_bar_x, mana_bar_y, health_bar_width, health_bar_height), 2)
        
        mana_text = self.small_font.render(f"{self.player_stats.mana}/{self.player_stats.max_mana}", True, WHITE)
        self.screen.blit(mana_text, (health_bar_x + 5, mana_bar_y))
        
        # 绘制经验值条
        exp_percentage = self.player_stats.experience / self.player_stats.experience_to_next
        exp_bar_y = mana_bar_y + health_bar_height + 5
        
        pygame.draw.rect(self.screen, (50, 50, 0), (health_bar_x, exp_bar_y, health_bar_width, health_bar_height))
        pygame.draw.rect(self.screen, (255, 255, 0), (health_bar_x, exp_bar_y, int(health_bar_width * exp_percentage), health_bar_height))
        pygame.draw.rect(self.screen, WHITE, (health_bar_x, exp_bar_y, health_bar_width, health_bar_height), 2)
        
        level_text = self.small_font.render(f"等级: {self.player_stats.level}", True, WHITE)
        self.screen.blit(level_text, (health_bar_x, exp_bar_y))
        
        # 绘制当前场景名称
        if self.current_scene:
            scene_text = self.small_font.render(f"场景: {self.current_scene.display_name}", True, WHITE)
            self.screen.blit(scene_text, (SCREEN_WIDTH - scene_text.get_width() - 10, 10))
        
        # 绘制金币
        gold_text = self.small_font.render(f"金币: {self.inventory.gold}", True, (255, 215, 0))
        self.screen.blit(gold_text, (SCREEN_WIDTH - gold_text.get_width() - 10, 40))
        
        # 绘制控制提示
        controls_y = SCREEN_HEIGHT - 100
        controls = [
            "方向键/WASD: 移动",
            "空格: 互动/对话",
            "I: 物品栏",
            "C: 属性",
            "1/2/3: 技能",
            "ESC: 暂停"
        ]
        
        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, WHITE)
            self.screen.blit(control_text, (10, controls_y + i * 20))
    
    def _draw_dialogue(self):
        """绘制对话界面"""
        self.dialogue_system.draw(self.screen, self.font, self.small_font)
    
    def _draw_inventory(self):
        """绘制物品栏"""
        self.inventory.draw(self.screen, self.small_font)
    
    def _draw_stats(self):
        """绘制属性面板"""
        panel_width = 400
        panel_height = 500
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2
        
        self.player_stats.draw_stats_panel(self.screen, self.small_font, panel_x, panel_y, panel_width, panel_height)
        
        # 绘制技能面板
        skills_panel_width = 400
        skills_panel_height = 300
        skills_panel_x = (SCREEN_WIDTH - skills_panel_width) // 2
        skills_panel_y = panel_y + panel_height + 20
        
        self.player_stats.draw_skills_panel(self.screen, self.small_font, skills_panel_x, skills_panel_y, skills_panel_width, skills_panel_height)
    
    def _draw_game_over(self):
        """绘制游戏结束画面"""
        # 绘制游戏结束文本
        game_over_text = self.font.render("游戏结束", True, WHITE)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(game_over_text, game_over_rect)
        
        # 绘制重新开始提示
        restart_text = self.small_font.render("按空格键重新开始", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(restart_text, restart_rect)
        
        # 绘制退出提示
        quit_text = self.small_font.render("按ESC键退出游戏", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(quit_text, quit_rect)
    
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
    game = Game25D()
    game.run()


if __name__ == "__main__":
    main()