"""
音频系统模块
实现2.5D游戏中的音乐和音效管理
"""
import pygame
import os
import random
from src.config import *


class AudioManager:
    """音频管理器类"""
    
    def __init__(self):
        """初始化音频管理器"""
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # 音量设置
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self.master_volume = 1.0
        
        # 当前播放的音乐
        self.current_music = None
        self.music_queue = []
        self.music_loop = True
        
        # 音效缓存
        self.sounds = {}
        
        # 音频文件路径
        self.music_path = os.path.join("assets", "audio", "music")
        self.sfx_path = os.path.join("assets", "audio", "sfx")
        
        # 创建音频目录（如果不存在）
        os.makedirs(self.music_path, exist_ok=True)
        os.makedirs(self.sfx_path, exist_ok=True)
        
        # 加载默认音效
        self.load_default_sounds()
    
    def load_default_sounds(self):
        """加载默认音效"""
        # 定义音效文件
        sound_files = {
            "footstep": "footstep.wav",
            "jump": "jump.wav",
            "land": "land.wav",
            "pickup": "pickup.wav",
            "door_open": "door_open.wav",
            "chest_open": "chest_open.wav",
            "lever_pull": "lever_pull.wav",
            "sword_swing": "sword_swing.wav",
            "hit": "hit.wav",
            "level_up": "level_up.wav",
            "quest_complete": "quest_complete.wav",
            "button_click": "button_click.wav",
            "error": "error.wav"
        }
        
        # 尝试加载音效文件
        for sound_name, filename in sound_files.items():
            try:
                filepath = os.path.join(self.sfx_path, filename)
                if os.path.exists(filepath):
                    self.sounds[sound_name] = pygame.mixer.Sound(filepath)
                else:
                    # 如果文件不存在，创建一个简单的音效
                    self.sounds[sound_name] = self.create_simple_sound(sound_name)
            except Exception as e:
                print(f"Error loading sound {sound_name}: {e}")
                self.sounds[sound_name] = self.create_simple_sound(sound_name)
    
    def create_simple_sound(self, sound_name):
        """
        创建简单的音效
        
        Args:
            sound_name: 音效名称
            
        Returns:
            生成的音效对象
        """
        # 生成简单的音效
        sample_rate = 22050
        duration = 0.2  # 秒
        samples = int(sample_rate * duration)
        
        # 根据音效类型生成不同的波形
        if sound_name in ["footstep", "jump", "land"]:
            # 低频噪音
            frequency = random.randint(100, 200)
            waves = [int(32767 * random.random() * 0.3) for _ in range(samples)]
        elif sound_name in ["pickup", "level_up", "quest_complete"]:
            # 高频正弦波
            frequency = random.randint(800, 1200)
            waves = [int(32767 * math.sin(2 * math.pi * frequency * i / sample_rate)) for i in range(samples)]
        elif sound_name in ["sword_swing", "hit"]:
            # 中频噪音
            frequency = random.randint(300, 500)
            waves = [int(32767 * random.random() * 0.5) for _ in range(samples)]
        elif sound_name in ["door_open", "chest_open", "lever_pull"]:
            # 低频正弦波
            frequency = random.randint(200, 400)
            waves = [int(32767 * math.sin(2 * math.pi * frequency * i / sample_rate)) for i in range(samples)]
        else:
            # 默认噪音
            waves = [int(32767 * random.random() * 0.2) for _ in range(samples)]
        
        # 应用淡入淡出
        fade_samples = int(samples * 0.1)
        for i in range(fade_samples):
            waves[i] = int(waves[i] * (i / fade_samples))
            waves[-(i+1)] = int(waves[-(i+1)] * (i / fade_samples))
        
        # 创建音效
        sound = pygame.sndarray.make_sound(waves)
        return sound
    
    def play_sound(self, sound_name, volume=None):
        """
        播放音效
        
        Args:
            sound_name: 音效名称
            volume: 音量（可选）
        """
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            
            # 设置音量
            if volume is None:
                volume = self.sfx_volume
            else:
                volume = volume * self.sfx_volume
            
            sound.set_volume(volume * self.master_volume)
            sound.play()
    
    def play_music(self, music_name, loop=True):
        """
        播放音乐
        
        Args:
            music_name: 音乐名称
            loop: 是否循环播放
        """
        if music_name == self.current_music and pygame.mixer.music.get_busy():
            return  # 如果已经在播放相同的音乐，则不重复播放
        
        try:
            filepath = os.path.join(self.music_path, f"{music_name}.ogg")
            if not os.path.exists(filepath):
                filepath = os.path.join(self.music_path, f"{music_name}.wav")
            
            if os.path.exists(filepath):
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
                pygame.mixer.music.play(-1 if loop else 0)
                self.current_music = music_name
                self.music_loop = loop
            else:
                # 如果文件不存在，创建一个简单的音乐
                self.create_simple_music(music_name, loop)
        except Exception as e:
            print(f"Error playing music {music_name}: {e}")
            self.create_simple_music(music_name, loop)
    
    def create_simple_music(self, music_name, loop=True):
        """
        创建简单的音乐
        
        Args:
            music_name: 音乐名称
            loop: 是否循环播放
        """
        # 生成简单的音乐
        sample_rate = 22050
        duration = 10.0  # 秒
        samples = int(sample_rate * duration)
        
        # 根据音乐名称生成不同的旋律
        if "peaceful" in music_name or "village" in music_name:
            # 平静的旋律
            notes = [261.63, 293.66, 329.63, 349.23, 392.00, 349.23, 329.63, 293.66]  # C D E F G F E D
        elif "forest" in music_name or "nature" in music_name:
            # 森林旋律
            notes = [329.63, 349.23, 392.00, 440.00, 493.88, 440.00, 392.00, 349.23]  # E F G A B A G F
        elif "battle" in music_name or "combat" in music_name:
            # 战斗旋律
            notes = [440.00, 466.16, 493.88, 523.25, 493.88, 466.16, 440.00, 415.30]  # A Bb B C B Bb A G#
        else:
            # 默认旋律
            notes = [261.63, 329.63, 392.00, 329.63, 261.63, 329.63, 392.00, 523.25]  # C E G E C E G C
        
        # 生成音乐波形
        waves = []
        note_duration = samples // len(notes)
        
        for i, frequency in enumerate(notes):
            start = i * note_duration
            end = (i + 1) * note_duration
            
            for j in range(start, min(end, samples)):
                # 添加正弦波
                value = int(16383 * math.sin(2 * math.pi * frequency * j / sample_rate))
                
                # 添加一些谐波
                value += int(8191 * math.sin(4 * math.pi * frequency * j / sample_rate))
                value += int(4095 * math.sin(6 * math.pi * frequency * j / sample_rate))
                
                # 应用包络
                envelope_pos = (j - start) / note_duration
                if envelope_pos < 0.1:  # 攻击
                    envelope = envelope_pos / 0.1
                elif envelope_pos < 0.8:  # 保持
                    envelope = 1.0
                else:  # 释放
                    envelope = (1.0 - envelope_pos) / 0.2
                
                waves.append(int(value * envelope))
        
        # 创建音乐
        music_array = pygame.sndarray.make_sound(waves)
        
        # 播放音乐
        try:
            pygame.mixer.music.load(music_array)
            pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
            pygame.mixer.music.play(-1 if loop else 0)
            self.current_music = music_name
            self.music_loop = loop
        except Exception as e:
            print(f"Error playing generated music: {e}")
    
    def stop_music(self):
        """停止音乐"""
        pygame.mixer.music.stop()
        self.current_music = None
    
    def pause_music(self):
        """暂停音乐"""
        pygame.mixer.music.pause()
    
    def resume_music(self):
        """恢复音乐"""
        pygame.mixer.music.unpause()
    
    def set_music_volume(self, volume):
        """
        设置音乐音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
    
    def set_sfx_volume(self, volume):
        """
        设置音效音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        self.sfx_volume = max(0.0, min(1.0, volume))
    
    def set_master_volume(self, volume):
        """
        设置主音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        self.master_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
    
    def play_random_footstep(self):
        """播放随机脚步声"""
        self.play_sound("footstep", random.uniform(0.7, 1.0))
    
    def is_music_playing(self):
        """
        检查音乐是否正在播放
        
        Returns:
            音乐是否正在播放
        """
        return pygame.mixer.music.get_busy()
    
    def add_to_music_queue(self, music_name):
        """
        添加音乐到播放队列
        
        Args:
            music_name: 音乐名称
        """
        self.music_queue.append(music_name)
    
    def play_next_in_queue(self):
        """播放队列中的下一首音乐"""
        if self.music_queue:
            next_music = self.music_queue.pop(0)
            self.play_music(next_music, self.music_loop)
    
    def clear_music_queue(self):
        """清空音乐队列"""
        self.music_queue = []