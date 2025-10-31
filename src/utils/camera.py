"""
摄像机系统模块
提供2.5D游戏中的摄像机控制和效果
"""
import pygame
from src.config import *


class Camera:
    """摄像机类，用于控制游戏视角"""
    
    def __init__(self, width, height):
        """
        初始化摄像机
        
        Args:
            width: 摄像机宽度
            height: 摄像机高度
        """
        self.width = width
        self.height = height
        self.x = 0
        self.y = 0
        self.zoom = 1.0
        
        # 跟随目标
        self.target = None
        self.follow_speed = 0.1
        
        # 边界限制
        self.bounds = None
        
        # 震动效果
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        self.shake_duration = 0
        self.shake_intensity = 0
        
    def update(self, dt):
        """
        更新摄像机状态
        
        Args:
            dt: 时间增量
        """
        # 跟随目标
        if self.target:
            target_x = self.target.cartesian_x - self.width / (2 * self.zoom)
            target_y = self.target.cartesian_y - self.height / (2 * self.zoom)
            
            # 平滑跟随
            self.x += (target_x - self.x) * self.follow_speed
            self.y += (target_y - self.y) * self.follow_speed
        
        # 边界限制
        if self.bounds:
            left, top, right, bottom = self.bounds
            self.x = max(left, min(self.x, right - self.width))
            self.y = max(top, min(self.y, bottom - self.height))
        
        # 震动效果
        if self.shake_duration > 0:
            self.shake_duration -= dt
            self.shake_offset_x = (pygame.time.get_ticks() % 100 - 50) * self.shake_intensity / 100
            self.shake_offset_y = (pygame.time.get_ticks() % 100 - 50) * self.shake_intensity / 100
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0
    
    def apply(self, entity):
        """
        应用摄像机变换到实体
        
        Args:
            entity: 要变换的实体
            
        Returns:
            变换后的位置 (x, y)
        """
        from src.utils.isometric import cartesian_to_isometric
        
        # 转换为等距坐标
        iso_x, iso_y = cartesian_to_isometric(
            entity.cartesian_x - self.x,
            entity.cartesian_y - self.y
        )
        
        # 应用缩放和偏移
        screen_x = iso_x * self.zoom + self.width / 2 + self.shake_offset_x
        screen_y = iso_y * self.zoom + self.height / 2 + self.shake_offset_y
        
        return screen_x, screen_y
    
    def set_target(self, target):
        """
        设置摄像机跟随目标
        
        Args:
            target: 要跟随的目标实体
        """
        self.target = target
    
    def set_bounds(self, left, top, right, bottom):
        """
        设置摄像机边界
        
        Args:
            left: 左边界
            top: 上边界
            right: 右边界
            bottom: 下边界
        """
        self.bounds = (left, top, right, bottom)
    
    def shake(self, duration, intensity):
        """
        触发摄像机震动
        
        Args:
            duration: 震动持续时间（秒）
            intensity: 震动强度
        """
        self.shake_duration = duration
        self.shake_intensity = intensity
    
    def set_zoom(self, zoom):
        """
        设置摄像机缩放
        
        Args:
            zoom: 缩放比例
        """
        self.zoom = max(0.5, min(2.0, zoom))  # 限制缩放范围
    
    def get_visible_area(self):
        """
        获取摄像机可见区域（笛卡尔坐标）
        
        Returns:
            可见区域 (left, top, right, bottom)
        """
        from src.utils.isometric import isometric_to_cartesian
        
        # 计算四个角的笛卡尔坐标
        left_top = isometric_to_cartesian(
            -self.width / (2 * self.zoom) - self.x,
            -self.height / (2 * self.zoom) - self.y
        )
        
        right_bottom = isometric_to_cartesian(
            self.width / (2 * self.zoom) - self.x,
            self.height / (2 * self.zoom) - self.y
        )
        
        return (
            left_top[0], 
            left_top[1], 
            right_bottom[0], 
            right_bottom[1]
        )
    
    def world_to_screen(self, x, y):
        """
        将世界坐标转换为屏幕坐标
        
        Args:
            x: 世界坐标x
            y: 世界坐标y
            
        Returns:
            屏幕坐标 (screen_x, screen_y)
        """
        from src.utils.isometric import cartesian_to_isometric
        
        iso_x, iso_y = cartesian_to_isometric(x - self.x, y - self.y)
        screen_x = iso_x * self.zoom + self.width / 2 + self.shake_offset_x
        screen_y = iso_y * self.zoom + self.height / 2 + self.shake_offset_y
        
        return screen_x, screen_y
    
    def screen_to_world(self, screen_x, screen_y):
        """
        将屏幕坐标转换为世界坐标
        
        Args:
            screen_x: 屏幕坐标x
            screen_y: 屏幕坐标y
            
        Returns:
            世界坐标 (world_x, world_y)
        """
        from src.utils.isometric import isometric_to_cartesian
        
        # 移除偏移和缩放
        iso_x = (screen_x - self.width / 2 - self.shake_offset_x) / self.zoom
        iso_y = (screen_y - self.height / 2 - self.shake_offset_y) / self.zoom
        
        # 转换为笛卡尔坐标
        world_x, world_y = isometric_to_cartesian(iso_x, iso_y)
        
        return world_x + self.x, world_y + self.y