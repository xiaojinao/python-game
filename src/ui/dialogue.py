"""
对话系统模块
实现2.5D游戏中的对话功能
"""
import pygame
from src.config import *
from src.utils.game_utils import get_available_font


class DialogueSystem:
    """对话系统类"""
    
    def __init__(self):
        """初始化对话系统"""
        self.active = False
        self.current_dialogue = ""
        self.current_speaker = ""
        self.dialogue_queue = []
        self.current_index = 0
        self.typing_speed = 0.05  # 每个字符的显示时间
        self.typing_timer = 0
        self.displayed_text = ""
        self.choices = []
        self.selected_choice = 0
        self.has_choices = False
        self.on_complete_callback = None
        
        # 对话框样式
        self.box_width = SCREEN_WIDTH - 100
        self.box_height = 200  # 增加高度以容纳更多选项
        self.box_x = (SCREEN_WIDTH - self.box_width) // 2
        self.box_y = SCREEN_HEIGHT - self.box_height - 20
        
        # 获取中文字体
        font_name = get_available_font()
        if font_name:
            self.font = pygame.font.SysFont(font_name, 24)
            self.speaker_font = pygame.font.SysFont(font_name, 28)
            self.choice_font = pygame.font.SysFont(font_name, 22)
        else:
            # 如果没有找到中文字体，使用默认字体
            self.font = pygame.font.Font(None, 24)
            self.speaker_font = pygame.font.Font(None, 28)
            self.choice_font = pygame.font.Font(None, 22)
        
        # 颜色
        self.box_color = (40, 40, 40, 200)  # 半透明黑色
        self.border_color = WHITE
        self.text_color = WHITE
        self.speaker_color = (255, 220, 100)  # 金黄色
        self.choice_color = WHITE
        self.selected_color = (100, 200, 255)  # 浅蓝色
    
    def start_dialogue(self, dialogue_text, speaker="Unknown", choices=None, on_complete=None):
        """
        开始对话
        
        Args:
            dialogue_text: 对话文本或对话列表
            speaker: 说话者名称
            choices: 选择项列表
            on_complete: 对话完成回调函数
        """
        self.active = True
        self.current_speaker = speaker
        self.on_complete_callback = on_complete
        
        # 处理对话文本
        if isinstance(dialogue_text, list):
            self.dialogue_queue = dialogue_text
        else:
            self.dialogue_queue = [dialogue_text]
        
        self.current_index = 0
        self.current_dialogue = self.dialogue_queue[0]
        self.displayed_text = ""
        self.typing_timer = 0
        
        # 处理选择项
        if choices:
            self.choices = choices
            self.has_choices = True
            self.selected_choice = 0
        else:
            self.choices = []
            self.has_choices = False
    
    def update(self, dt):
        """
        更新对话系统
        
        Args:
            dt: 时间增量
        """
        if not self.active:
            return
        
        # 打字机效果
        if len(self.displayed_text) < len(self.current_dialogue):
            self.typing_timer += dt
            
            while self.typing_timer >= self.typing_speed and len(self.displayed_text) < len(self.current_dialogue):
                self.displayed_text += self.current_dialogue[len(self.displayed_text)]
                self.typing_timer -= self.typing_speed
    
    def draw(self, surface):
        """
        绘制对话框
        
        Args:
            surface: 目标表面
        """
        if not self.active:
            return
        
        # 绘制对话框背景
        dialogue_surface = pygame.Surface((self.box_width, self.box_height), pygame.SRCALPHA)
        dialogue_surface.fill(self.box_color)
        pygame.draw.rect(dialogue_surface, self.border_color, 
                        (0, 0, self.box_width, self.box_height), 2)
        
        # 绘制说话者名称
        if self.current_speaker:
            speaker_text = self.speaker_font.render(self.current_speaker, True, self.speaker_color)
            dialogue_surface.blit(speaker_text, (20, 15))
        
        # 绘制对话文本
        if self.displayed_text:
            # 文本换行处理
            words = self.displayed_text.split(' ')
            lines = []
            current_line = []
            
            for word in words:
                test_line = ' '.join(current_line + [word])
                text_width, _ = self.font.size(test_line)
                
                if text_width > self.box_width - 40:
                    if current_line:
                        lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        lines.append(word)
                else:
                    current_line.append(word)
            
            if current_line:
                lines.append(' '.join(current_line))
            
            # 绘制文本行
            y_offset = 45
            for line in lines[:3]:  # 最多显示3行，为选项留出空间
                text_surface = self.font.render(line, True, self.text_color)
                dialogue_surface.blit(text_surface, (20, y_offset))
                y_offset += 25
        
        # 绘制选择项
        if self.has_choices and len(self.displayed_text) == len(self.current_dialogue):
            y_offset = 120
            for i, choice in enumerate(self.choices):
                color = self.selected_color if i == self.selected_choice else self.choice_color
                prefix = "> " if i == self.selected_choice else "  "
                # 如果选项太长，进行换行处理
                choice_text = self.choice_font.render(f"{prefix}{choice}", True, color)
                dialogue_surface.blit(choice_text, (20, y_offset))
                y_offset += 22  # 减少选项之间的间距，以容纳更多选项
        elif self.has_choices:
            # 如果有选择项但文本还未完全显示，显示提示信息
            hint_text = self.choice_font.render("按W/S选择选项，空格键确认...", True, self.text_color)
            dialogue_surface.blit(hint_text, (20, 120))
        
        # 绘制到主表面
        surface.blit(dialogue_surface, (self.box_x, self.box_y))
    
    def handle_input(self, event):
        """
        处理输入事件
        
        Args:
            event: 输入事件
            
        Returns:
            是否处理了事件
        """
        if not self.active:
            return False
        
        if event.type == pygame.KEYDOWN:
            # 如果文本还在显示，加速显示
            if len(self.displayed_text) < len(self.current_dialogue):
                self.displayed_text = self.current_dialogue
                return True
            
            # 如果有选择项，处理选择
            if self.has_choices:
                if event.key == pygame.K_w:
                    self.selected_choice = (self.selected_choice - 1) % len(self.choices)
                    return True
                elif event.key == pygame.K_s:
                    self.selected_choice = (self.selected_choice + 1) % len(self.choices)
                    return True
                elif event.key == pygame.K_SPACE:
                    self.select_choice()
                    return True
            # 否则继续对话或结束
            elif event.key == pygame.K_SPACE:
                # 如果没有选择项，继续对话或结束
                if not self.has_choices:
                    self.next_dialogue()
                    return True
        
        return False
    
    def next_dialogue(self):
        """继续下一段对话"""
        self.current_index += 1
        
        if self.current_index < len(self.dialogue_queue):
            self.current_dialogue = self.dialogue_queue[self.current_index]
            self.displayed_text = ""
            self.typing_timer = 0
        else:
            # 对话结束，调用回调函数
            if self.on_complete_callback:
                self.on_complete_callback(None)
            self.end_dialogue()
    
    def select_choice(self):
        """选择当前选项"""
        if self.on_complete_callback:
            self.on_complete_callback(self.selected_choice)
        
        # 不要立即结束对话，让回调函数决定是否结束
        # self.end_dialogue()
    
    def end_dialogue(self):
        """结束对话"""
        self.active = False
        self.dialogue_queue = []
        self.choices = []
        self.has_choices = False
        
        # 不再调用回调函数，因为已经在select_choice中调用了
        # if self.on_complete_callback and not self.has_choices:
        #     self.on_complete_callback(None)
    
    def is_active(self):
        """
        检查对话是否激活
        
        Returns:
            对话是否激活
        """
        return self.active