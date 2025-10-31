"""
角色属性和技能系统模块
实现2.5D游戏中的角色属性、技能和升级系统
"""
import pygame
from src.config import *
from src.utils.game_utils import load_image


class Skill:
    """技能类"""
    
    def __init__(self, skill_id, name, description, skill_type="active", cooldown=0, mana_cost=0):
        """
        初始化技能
        
        Args:
            skill_id: 技能ID
            name: 技能名称
            description: 技能描述
            skill_type: 技能类型 (active, passive)
            cooldown: 冷却时间（秒）
            mana_cost: 法力消耗
        """
        self.skill_id = skill_id
        self.name = name
        self.description = description
        self.skill_type = skill_type
        self.cooldown = cooldown
        self.mana_cost = mana_cost
        
        # 技能等级
        self.level = 1
        self.max_level = 5
        
        # 技能效果
        self.effects = []
        
        # 技能图标
        self.icon = None
        self.load_icon()
        
        # 冷却计时
        self.current_cooldown = 0
    
    def load_icon(self):
        """加载技能图标"""
        try:
            self.icon = load_image(f"skill_{self.skill_id}.png", (32, 32))
        except:
            # 如果加载失败，创建一个简单的占位图像
            self.icon = pygame.Surface((32, 32), pygame.SRCALPHA)
            
            # 根据技能类型选择颜色
            if self.skill_type == "active":
                color = (0, 100, 255)  # 蓝色
            else:
                color = (0, 200, 0)  # 绿色
            
            pygame.draw.circle(self.icon, color, (16, 16), 14)
            pygame.draw.circle(self.icon, WHITE, (16, 16), 14, 2)
            
            # 添加技能类型标识
            if self.skill_type == "active":
                pygame.draw.polygon(self.icon, WHITE, [(16, 8), (20, 16), (16, 24), (12, 16)])
    
    def can_use(self, character):
        """
        检查是否可以使用技能
        
        Args:
            character: 使用技能的角色
            
        Returns:
            是否可以使用技能
        """
        if self.skill_type != "active":
            return False
        
        if self.current_cooldown > 0:
            return False
        
        if hasattr(character, 'mana') and character.mana < self.mana_cost:
            return False
        
        return True
    
    def use(self, character):
        """
        使用技能
        
        Args:
            character: 使用技能的角色
            
        Returns:
            使用结果
        """
        if not self.can_use(character):
            return {"success": False, "message": "无法使用技能"}
        
        # 消耗法力
        if hasattr(character, 'mana') and self.mana_cost > 0:
            character.mana -= self.mana_cost
        
        # 设置冷却
        self.current_cooldown = self.cooldown
        
        # 应用技能效果
        results = []
        for effect in self.effects:
            result = self._apply_effect(effect, character)
            results.append(result)
        
        return {"success": True, "effects": results}
    
    def _apply_effect(self, effect, character):
        """
        应用技能效果
        
        Args:
            effect: 效果数据
            character: 使用技能的角色
            
        Returns:
            效果结果
        """
        effect_type = effect["type"]
        
        if effect_type == "damage":
            # 造成伤害
            damage = effect["amount"] * (1 + self.level * 0.2)
            # 这里应该对目标造成伤害，简化处理
            return {"type": "damage", "amount": damage}
        
        elif effect_type == "heal":
            # 治疗
            heal_amount = effect["amount"] * (1 + self.level * 0.2)
            if hasattr(character, 'heal'):
                character.heal(heal_amount)
            return {"type": "heal", "amount": heal_amount}
        
        elif effect_type == "buff":
            # 增益效果
            stat = effect["stat"]
            amount = effect["amount"] * (1 + self.level * 0.2)
            duration = effect.get("duration", 10)
            
            if hasattr(character, 'add_buff'):
                character.add_buff(stat, amount, duration)
            
            return {"type": "buff", "stat": stat, "amount": amount, "duration": duration}
        
        # 可以添加更多效果类型
        
        return {"type": "unknown"}
    
    def update(self, dt):
        """
        更新技能状态
        
        Args:
            dt: 时间增量（秒）
        """
        if self.current_cooldown > 0:
            self.current_cooldown = max(0, self.current_cooldown - dt)
    
    def level_up(self):
        """升级技能"""
        if self.level < self.max_level:
            self.level += 1
            return True
        return False


class CharacterStats:
    """角色属性类"""
    
    def __init__(self, level=1):
        """
        初始化角色属性
        
        Args:
            level: 初始等级
        """
        # 基础属性
        self.level = level
        self.experience = 0
        self.experience_to_next = self._calculate_exp_to_next(level)
        
        # 基础战斗属性
        self.max_health = 100 + (level - 1) * 10
        self.health = self.max_health
        self.max_mana = 50 + (level - 1) * 5
        self.mana = self.max_mana
        
        # 基础属性
        self.strength = 10 + (level - 1) * 2  # 力量
        self.dexterity = 10 + (level - 1) * 2  # 敏捷
        self.intelligence = 10 + (level - 1) * 2  # 智力
        self.vitality = 10 + (level - 1) * 2  # 体力
        
        # 派生属性
        self.attack_power = self.strength * 2
        self.defense = self.vitality
        self.magic_power = self.intelligence * 2
        self.magic_defense = self.intelligence
        self.critical_chance = 0.05 + self.dexterity * 0.001
        self.evasion = 0.05 + self.dexterity * 0.002
        
        # 技能点
        self.skill_points = 0
        
        # 增益/减益效果
        self.active_buffs = []
        
        # 技能
        self.skills = {}
        self._init_skills()
    
    def _init_skills(self):
        """初始化技能"""
        # 主动技能
        self.skills["slash"] = Skill("slash", "斩击", "对前方敌人造成伤害", "active", 2, 10)
        self.skills["slash"].effects = [{"type": "damage", "amount": 20}]
        
        self.skills["heal"] = Skill("heal", "治疗", "恢复自身生命值", "active", 5, 20)
        self.skills["heal"].effects = [{"type": "heal", "amount": 30}]
        
        self.skills["power_up"] = Skill("power_up", "强化", "增加攻击力", "active", 10, 15)
        self.skills["power_up"].effects = [{"type": "buff", "stat": "attack_power", "amount": 10, "duration": 30}]
        
        # 被动技能
        self.skills["vitality_boost"] = Skill("vitality_boost", "体力强化", "增加最大生命值", "passive")
        self.skills["vitality_boost"].effects = [{"type": "max_health_boost", "amount": 20}]
        
        self.skills["mana_regen"] = Skill("mana_regen", "法力恢复", "增加法力恢复速度", "passive")
        self.skills["mana_regen"].effects = [{"type": "mana_regen_boost", "amount": 1}]
    
    def _calculate_exp_to_next(self, level):
        """
        计算升级所需经验
        
        Args:
            level: 当前等级
            
        Returns:
            升级所需经验
        """
        return 100 * level ** 1.5
    
    def add_experience(self, amount):
        """
        添加经验值
        
        Args:
            amount: 经验值数量
            
        Returns:
            是否升级
        """
        self.experience += amount
        leveled_up = False
        
        while self.experience >= self.experience_to_next:
            self.experience -= self.experience_to_next
            self.level_up()
            leveled_up = True
        
        return leveled_up
    
    def level_up(self):
        """升级"""
        self.level += 1
        self.experience_to_next = self._calculate_exp_to_next(self.level)
        
        # 增加属性点
        self.strength += 2
        self.dexterity += 2
        self.intelligence += 2
        self.vitality += 2
        
        # 更新派生属性
        self._update_derived_stats()
        
        # 恢复生命值和法力值
        self.health = self.max_health
        self.mana = self.max_mana
        
        # 增加技能点
        self.skill_points += 1
        
        return True
    
    def _update_derived_stats(self):
        """更新派生属性"""
        self.max_health = 100 + (self.level - 1) * 10 + self.vitality * 2
        self.max_mana = 50 + (self.level - 1) * 5 + self.intelligence * 2
        
        self.attack_power = self.strength * 2
        self.defense = self.vitality
        self.magic_power = self.intelligence * 2
        self.magic_defense = self.intelligence
        self.critical_chance = 0.05 + self.dexterity * 0.001
        self.evasion = 0.05 + self.dexterity * 0.002
        
        # 应用被动技能效果
        for skill_id, skill in self.skills.items():
            if skill.skill_type == "passive" and skill.level > 0:
                for effect in skill.effects:
                    if effect["type"] == "max_health_boost":
                        self.max_health += effect["amount"] * skill.level
                    elif effect["type"] == "mana_regen_boost":
                        # 法力恢复效果在update中处理
                        pass
    
    def heal(self, amount):
        """
        治疗
        
        Args:
            amount: 治疗量
        """
        self.health = min(self.health + amount, self.max_health)
    
    def restore_mana(self, amount):
        """
        恢复法力
        
        Args:
            amount: 恢复量
        """
        self.mana = min(self.mana + amount, self.max_mana)
    
    def take_damage(self, amount):
        """
        受到伤害
        
        Args:
            amount: 伤害量
            
        Returns:
            实际受到的伤害
        """
        # 计算减伤
        damage_reduction = self.defense / (self.defense + 100)
        actual_damage = max(1, int(amount * (1 - damage_reduction)))
        
        self.health = max(0, self.health - actual_damage)
        return actual_damage
    
    def add_buff(self, stat, amount, duration):
        """
        添加增益效果
        
        Args:
            stat: 属性名称
            amount: 增加量
            duration: 持续时间（秒）
        """
        self.active_buffs.append({
            "stat": stat,
            "amount": amount,
            "duration": duration,
            "max_duration": duration
        })
        
        # 立即应用效果
        if hasattr(self, stat):
            setattr(self, stat, getattr(self, stat) + amount)
    
    def update(self, dt):
        """
        更新角色状态
        
        Args:
            dt: 时间增量（秒）
        """
        # 更新技能冷却
        for skill in self.skills.values():
            skill.update(dt)
        
        # 更新增益效果
        for buff in self.active_buffs[:]:
            buff["duration"] -= dt
            
            if buff["duration"] <= 0:
                # 移除效果
                stat = buff["stat"]
                amount = buff["amount"]
                
                if hasattr(self, stat):
                    setattr(self, stat, getattr(self, stat) - amount)
                
                self.active_buffs.remove(buff)
        
        # 法力恢复
        mana_regen = 1.0  # 基础法力恢复
        
        # 应用被动技能的法力恢复加成
        if "mana_regen" in self.skills and self.skills["mana_regen"].level > 0:
            skill = self.skills["mana_regen"]
            for effect in skill.effects:
                if effect["type"] == "mana_regen_boost":
                    mana_regen += effect["amount"] * skill.level
        
        self.restore_mana(mana_regen * dt)
    
    def use_skill(self, skill_id):
        """
        使用技能
        
        Args:
            skill_id: 技能ID
            
        Returns:
            使用结果
        """
        if skill_id not in self.skills:
            return {"success": False, "message": "未知技能"}
        
        skill = self.skills[skill_id]
        return skill.use(self)
    
    def upgrade_skill(self, skill_id):
        """
        升级技能
        
        Args:
            skill_id: 技能ID
            
        Returns:
            是否成功升级
        """
        if skill_id not in self.skills:
            return False
        
        if self.skill_points <= 0:
            return False
        
        skill = self.skills[skill_id]
        if skill.level_up():
            self.skill_points -= 1
            
            # 如果是被动技能，立即应用效果
            if skill.skill_type == "passive":
                self._update_derived_stats()
            
            return True
        
        return False
    
    def draw_stats_panel(self, surface, font, x, y, width, height):
        """
        绘制属性面板
        
        Args:
            surface: 目标表面
            font: 字体
            x: 面板X坐标
            y: 面板Y坐标
            width: 面板宽度
            height: 面板高度
        """
        # 绘制背景
        panel_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        panel_surface.fill((40, 40, 40, 200))
        pygame.draw.rect(panel_surface, WHITE, (0, 0, width, height), 2)
        
        # 标题
        title_text = font.render("角色属性", True, WHITE)
        title_rect = title_text.get_rect(center=(width // 2, 20))
        panel_surface.blit(title_text, title_rect)
        
        # 等级和经验
        level_text = font.render(f"等级: {self.level}", True, WHITE)
        panel_surface.blit(level_text, (20, 50))
        
        # 经验条
        exp_bar_width = width - 40
        exp_bar_height = 10
        exp_bar_x = 20
        exp_bar_y = 75
        
        pygame.draw.rect(panel_surface, (50, 50, 50), (exp_bar_x, exp_bar_y, exp_bar_width, exp_bar_height))
        exp_percentage = self.experience / self.experience_to_next
        pygame.draw.rect(panel_surface, (0, 200, 0), (exp_bar_x, exp_bar_y, int(exp_bar_width * exp_percentage), exp_bar_height))
        pygame.draw.rect(panel_surface, WHITE, (exp_bar_x, exp_bar_y, exp_bar_width, exp_bar_height), 1)
        
        exp_text = font.render(f"{self.experience}/{self.experience_to_next}", True, WHITE)
        exp_rect = exp_text.get_rect(center=(width // 2, exp_bar_y + exp_bar_height // 2))
        panel_surface.blit(exp_text, exp_rect)
        
        # 生命值和法力值
        health_text = font.render(f"生命值: {self.health}/{self.max_health}", True, (255, 0, 0))
        panel_surface.blit(health_text, (20, 100))
        
        mana_text = font.render(f"法力值: {self.mana}/{self.max_mana}", True, (0, 0, 255))
        panel_surface.blit(mana_text, (20, 120))
        
        # 基础属性
        stats_y = 150
        stats_spacing = 25
        
        stats = [
            ("力量", self.strength),
            ("敏捷", self.dexterity),
            ("智力", self.intelligence),
            ("体力", self.vitality),
            ("攻击力", self.attack_power),
            ("防御力", self.defense),
            ("法术力", self.magic_power),
            ("法术防御", self.magic_defense),
            ("暴击率", f"{self.critical_chance:.2%}"),
            ("闪避率", f"{self.evasion:.2%}")
        ]
        
        for i, (name, value) in enumerate(stats):
            stat_text = font.render(f"{name}: {value}", True, WHITE)
            panel_surface.blit(stat_text, (20, stats_y + i * stats_spacing))
        
        # 技能点
        skill_points_text = font.render(f"技能点: {self.skill_points}", True, (255, 215, 0))
        panel_surface.blit(skill_points_text, (20, stats_y + len(stats) * stats_spacing))
        
        # 绘制到主表面
        surface.blit(panel_surface, (x, y))
    
    def draw_skills_panel(self, surface, font, x, y, width, height):
        """
        绘制技能面板
        
        Args:
            surface: 目标表面
            font: 字体
            x: 面板X坐标
            y: 面板Y坐标
            width: 面板宽度
            height: 面板高度
        """
        # 绘制背景
        panel_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        panel_surface.fill((40, 40, 40, 200))
        pygame.draw.rect(panel_surface, WHITE, (0, 0, width, height), 2)
        
        # 标题
        title_text = font.render("技能", True, WHITE)
        title_rect = title_text.get_rect(center=(width // 2, 20))
        panel_surface.blit(title_text, title_rect)
        
        # 技能点
        skill_points_text = font.render(f"技能点: {self.skill_points}", True, (255, 215, 0))
        skill_points_rect = skill_points_text.get_rect(topright=(width - 20, 20))
        panel_surface.blit(skill_points_text, skill_points_rect)
        
        # 技能列表
        skills_y = 50
        skills_height = 60
        skills_spacing = 10
        
        skills_list = list(self.skills.items())
        
        for i, (skill_id, skill) in enumerate(skills_list):
            skill_y = skills_y + i * (skills_height + skills_spacing)
            
            # 技能背景
            skill_bg_color = (60, 60, 60) if skill.skill_type == "active" else (40, 80, 40)
            pygame.draw.rect(panel_surface, skill_bg_color, (10, skill_y, width - 20, skills_height))
            pygame.draw.rect(panel_surface, WHITE, (10, skill_y, width - 20, skills_height), 1)
            
            # 技能图标
            if skill.icon:
                panel_surface.blit(skill.icon, (20, skill_y + 10))
            
            # 技能名称和等级
            name_text = font.render(f"{skill.name} (Lv.{skill.level}/{skill.max_level})", True, WHITE)
            panel_surface.blit(name_text, (60, skill_y + 5))
            
            # 技能类型
            type_text = font.render(f"[{skill.skill_type}]", True, (200, 200, 200))
            panel_surface.blit(type_text, (60, skill_y + 25))
            
            # 技能描述
            desc_font = pygame.font.Font(None, 16)
            desc_text = desc_font.render(skill.description, True, (200, 200, 200))
            panel_surface.blit(desc_text, (60, skill_y + 40))
            
            # 冷却时间（仅主动技能）
            if skill.skill_type == "active":
                if skill.current_cooldown > 0:
                    cooldown_text = font.render(f"冷却: {skill.current_cooldown:.1f}s", True, (255, 0, 0))
                else:
                    cooldown_text = font.render("就绪", True, (0, 255, 0))
                
                panel_surface.blit(cooldown_text, (width - 100, skill_y + 10))
                
                # 法力消耗
                mana_text = font.render(f"法力: {skill.mana_cost}", True, (0, 0, 255))
                panel_surface.blit(mana_text, (width - 100, skill_y + 30))
            
            # 升级按钮（如果有技能点且未满级）
            if self.skill_points > 0 and skill.level < skill.max_level:
                upgrade_button = pygame.Rect(width - 60, skill_y + 40, 50, 20)
                pygame.draw.rect(panel_surface, (0, 200, 0), upgrade_button)
                pygame.draw.rect(panel_surface, WHITE, upgrade_button, 1)
                
                upgrade_text = font.render("升级", True, WHITE)
                upgrade_text_rect = upgrade_text.get_rect(center=upgrade_button.center)
                panel_surface.blit(upgrade_text, upgrade_text_rect)
        
        # 绘制到主表面
        surface.blit(panel_surface, (x, y))