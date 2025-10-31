"""
剧情管理模块
实现2.5D游戏中的剧情系统和任务管理
"""
import json
import random
from src.config import *


class Quest:
    """任务类"""
    
    def __init__(self, quest_id, title, description, objectives=None, rewards=None):
        """
        初始化任务
        
        Args:
            quest_id: 任务ID
            title: 任务标题
            description: 任务描述
            objectives: 任务目标列表
            rewards: 任务奖励列表
        """
        self.quest_id = quest_id
        self.title = title
        self.description = description
        self.objectives = objectives or []
        self.rewards = rewards or []
        self.completed = False
        self.active = False
        self.progress = {}  # 目标进度
    
    def start_quest(self):
        """开始任务"""
        self.active = True
        self.completed = False
        self.progress = {}
        
        # 初始化进度
        for obj in self.objectives:
            self.progress[obj["id"]] = 0
    
    def update_progress(self, objective_id, amount=1):
        """
        更新任务进度
        
        Args:
            objective_id: 目标ID
            amount: 进度增量
            
        Returns:
            是否完成任务
        """
        if not self.active or self.completed:
            return False
        
        if objective_id in self.progress:
            self.progress[objective_id] += amount
            
            # 检查是否完成所有目标
            all_completed = True
            for obj in self.objectives:
                if self.progress[obj["id"]] < obj["required"]:
                    all_completed = False
                    break
            
            if all_completed:
                self.completed = True
                self.active = False
                return True
        
        return False
    
    def get_progress_text(self):
        """
        获取进度文本
        
        Returns:
            进度文本列表
        """
        progress_text = []
        
        for obj in self.objectives:
            current = self.progress.get(obj["id"], 0)
            required = obj["required"]
            status = "✓" if current >= required else f"{current}/{required}"
            progress_text.append(f"- {obj['description']}: {status}")
        
        return progress_text


class StoryManager:
    """剧情管理器类"""
    
    def __init__(self):
        """初始化剧情管理器"""
        self.quests = {}  # 所有任务
        self.active_quests = []  # 当前活动任务
        self.completed_quests = []  # 已完成任务
        self.story_flags = {}  # 剧情标志
        self.current_chapter = 0  # 当前章节
        self.chapters = []  # 章节列表
        
        # 初始化默认任务
        self._init_default_quests()
    
    def _init_default_quests(self):
        """初始化默认任务"""
        # 主线任务1：寻找失落的物品
        main_quest1 = Quest(
            "main_1",
            "寻找失落的物品",
            "村里的老人丢失了他珍贵的传家宝，请帮他找回来。",
            [
                {"id": "talk_to_elder", "description": "与村长对话", "required": 1},
                {"id": "find_item", "description": "找到失落的物品", "required": 1},
                {"id": "return_item", "description": "将物品归还给老人", "required": 1}
            ],
            [
                {"type": "experience", "amount": 100},
                {"type": "item", "id": "health_potion", "amount": 2}
            ]
        )
        
        # 主线任务2：击败怪物
        main_quest2 = Quest(
            "main_2",
            "清除森林怪物",
            "森林里出现了许多怪物，威胁到村庄的安全，请清除它们。",
            [
                {"id": "defeat_goblins", "description": "击败哥布林", "required": 5},
                {"id": "defeat_wolf", "description": "击败森林狼", "required": 2}
            ],
            [
                {"type": "experience", "amount": 200},
                {"type": "gold", "amount": 50}
            ]
        )
        
        # 支线任务1：收集草药
        side_quest1 = Quest(
            "side_1",
            "收集草药",
            "村里的药剂师需要一些草药来制作药剂，请帮忙收集。",
            [
                {"id": "collect_herbs", "description": "收集草药", "required": 10}
            ],
            [
                {"type": "experience", "amount": 50},
                {"type": "item", "id": "healing_salve", "amount": 1}
            ]
        )
        
        self.quests = {
            "main_1": main_quest1,
            "main_2": main_quest2,
            "side_1": side_quest1
        }
    
    def start_quest(self, quest_id):
        """
        开始任务
        
        Args:
            quest_id: 任务ID
            
        Returns:
            是否成功开始任务
        """
        if quest_id in self.quests and quest_id not in self.active_quests:
            quest = self.quests[quest_id]
            quest.start_quest()
            self.active_quests.append(quest_id)
            return True
        return False
    
    def complete_quest(self, quest_id):
        """
        完成任务
        
        Args:
            quest_id: 任务ID
            
        Returns:
            任务奖励列表
        """
        if quest_id in self.active_quests and quest_id in self.quests:
            quest = self.quests[quest_id]
            
            if quest.completed:
                self.active_quests.remove(quest_id)
                self.completed_quests.append(quest_id)
                
                # 设置剧情标志
                self.story_flags[f"quest_{quest_id}_completed"] = True
                
                return quest.rewards
        
        return []
    
    def update_quest_progress(self, quest_id, objective_id, amount=1):
        """
        更新任务进度
        
        Args:
            quest_id: 任务ID
            objective_id: 目标ID
            amount: 进度增量
            
        Returns:
            是否完成任务
        """
        if quest_id in self.quests:
            quest = self.quests[quest_id]
            if quest.update_progress(objective_id, amount):
                return self.complete_quest(quest_id)
        
        return False
    
    def get_active_quests(self):
        """
        获取当前活动任务
        
        Returns:
            活动任务列表
        """
        return [self.quests[quest_id] for quest_id in self.active_quests]
    
    def get_quest_info(self, quest_id):
        """
        获取任务信息
        
        Args:
            quest_id: 任务ID
            
        Returns:
            任务信息或None
        """
        return self.quests.get(quest_id)
    
    def set_story_flag(self, flag_name, value=True):
        """
        设置剧情标志
        
        Args:
            flag_name: 标志名称
            value: 标志值
        """
        self.story_flags[flag_name] = value
    
    def get_story_flag(self, flag_name, default=False):
        """
        获取剧情标志
        
        Args:
            flag_name: 标志名称
            default: 默认值
            
        Returns:
            标志值
        """
        return self.story_flags.get(flag_name, default)
    
    def advance_chapter(self):
        """推进到下一章节"""
        self.current_chapter += 1
        self.set_story_flag(f"chapter_{self.current_chapter}_unlocked", True)
    
    def save_story_data(self):
        """
        保存剧情数据
        
        Returns:
            剧情数据字典
        """
        return {
            "active_quests": self.active_quests,
            "completed_quests": self.completed_quests,
            "story_flags": self.story_flags,
            "current_chapter": self.current_chapter,
            "quest_progress": {
                quest_id: quest.progress 
                for quest_id, quest in self.quests.items()
                if quest.active
            }
        }
    
    def load_story_data(self, data):
        """
        加载剧情数据
        
        Args:
            data: 剧情数据字典
        """
        self.active_quests = data.get("active_quests", [])
        self.completed_quests = data.get("completed_quests", [])
        self.story_flags = data.get("story_flags", {})
        self.current_chapter = data.get("current_chapter", 0)
        
        # 恢复任务进度
        quest_progress = data.get("quest_progress", {})
        for quest_id, progress in quest_progress.items():
            if quest_id in self.quests:
                quest = self.quests[quest_id]
                quest.active = True
                quest.progress = progress
    
    def generate_random_quest(self, npc_name):
        """
        生成随机任务
        
        Args:
            npc_name: NPC名称
            
        Returns:
            随机任务对象
        """
        quest_types = [
            {
                "title": "护送任务",
                "description": f"{npc_name}需要你护送他到安全的地方。",
                "objectives": [{"id": "escort", "description": "护送NPC", "required": 1}],
                "rewards": [{"type": "gold", "amount": random.randint(20, 50)}]
            },
            {
                "title": "收集任务",
                "description": f"{npc_name}需要你收集一些物品。",
                "objectives": [{"id": "collect", "description": "收集物品", "required": random.randint(5, 15)}],
                "rewards": [{"type": "experience", "amount": random.randint(30, 80)}]
            },
            {
                "title": "击败任务",
                "description": f"{npc_name}请求你击败一些威胁。",
                "objectives": [{"id": "defeat", "description": "击败敌人", "required": random.randint(3, 8)}],
                "rewards": [{"type": "item", "id": "health_potion", "amount": random.randint(1, 3)}]
            }
        ]
        
        quest_data = random.choice(quest_types)
        quest_id = f"random_{npc_name}_{random.randint(1000, 9999)}"
        
        return Quest(
            quest_id,
            quest_data["title"],
            quest_data["description"],
            quest_data["objectives"],
            quest_data["rewards"]
        )