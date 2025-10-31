"""
等距视角工具模块
提供2.5D等距视角转换和渲染功能
"""
import pygame
import math
from src.config import *


def cartesian_to_isometric(x, y):
    """
    将笛卡尔坐标转换为等距坐标
    
    Args:
        x: 笛卡尔坐标x
        y: 笛卡尔坐标y
        
    Returns:
        等距坐标 (iso_x, iso_y)
    """
    iso_x = (x - y) * math.cos(math.radians(30))
    iso_y = (x + y) * math.sin(math.radians(30))
    return iso_x, iso_y


def isometric_to_cartesian(iso_x, iso_y):
    """
    将等距坐标转换为笛卡尔坐标
    
    Args:
        iso_x: 等距坐标x
        iso_y: 等距坐标y
        
    Returns:
        笛卡尔坐标 (x, y)
    """
    x = (iso_x / math.cos(math.radians(30)) + iso_y / math.sin(math.radians(30))) / 2
    y = (iso_y / math.sin(math.radians(30)) - iso_x / math.cos(math.radians(30))) / 2
    return x, y


def sort_entities_by_depth(entities):
    """
    按深度排序实体，用于正确渲染顺序
    
    Args:
        entities: 实体列表
        
    Returns:
        按深度排序后的实体列表
    """
    return sorted(entities, key=lambda e: (e.cartesian_y, e.cartesian_x))


def draw_isometric_tile(surface, image, x, y, width, height):
    """
    绘制等距视角的瓦片
    
    Args:
        surface: 目标表面
        image: 瓦片图像
        x: 笛卡尔坐标x
        y: 笛卡尔坐标y
        width: 瓦片宽度
        height: 瓦片高度
    """
    iso_x, iso_y = cartesian_to_isometric(x, y)
    
    # 调整位置使瓦片中心对齐
    iso_x -= width / 2
    iso_y -= height / 2
    
    # 添加屏幕偏移
    screen_x = iso_x + SCREEN_WIDTH / 2
    screen_y = iso_y + 100  # 顶部留出空间
    
    surface.blit(image, (screen_x, screen_y))


def create_isometric_shadow(width, height, intensity=128):
    """
    创建等距视角的阴影
    
    Args:
        width: 阴影宽度
        height: 阴影高度
        intensity: 阴影强度 (0-255)
        
    Returns:
        阴影表面
    """
    shadow = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # 绘制椭圆形阴影
    pygame.draw.ellipse(shadow, (0, 0, 0, intensity), (0, 0, width, height))
    
    return shadow


def draw_isometric_sprite_with_shadow(surface, image, shadow, x, y, z=0):
    """
    绘制带阴影的等距视角精灵
    
    Args:
        surface: 目标表面
        image: 精灵图像
        shadow: 阴影图像
        x: 笛卡尔坐标x
        y: 笛卡尔坐标y
        z: 高度（用于悬浮效果）
    """
    iso_x, iso_y = cartesian_to_isometric(x, y)
    
    # 调整位置使精灵中心对齐
    iso_x -= image.get_width() / 2
    iso_y -= image.get_height() / 2
    
    # 添加屏幕偏移
    screen_x = iso_x + SCREEN_WIDTH / 2
    screen_y = iso_y + 100 - z  # 高度会影响y位置
    
    # 绘制阴影（稍微偏移）
    shadow_x = screen_x + 5
    shadow_y = screen_y + 5 + z / 2  # 阴影也受高度影响
    surface.blit(shadow, (shadow_x, shadow_y))
    
    # 绘制精灵
    surface.blit(image, (screen_x, screen_y))


def get_isometric_bounds(x, y, width, height):
    """
    获取等距对象的边界框
    
    Args:
        x: 笛卡尔坐标x
        y: 笛卡尔坐标y
        width: 对象宽度
        height: 对象高度
        
    Returns:
        边界框 (left, top, right, bottom)
    """
    # 四个角的坐标
    corners = [
        cartesian_to_isometric(x, y),
        cartesian_to_isometric(x + width, y),
        cartesian_to_isometric(x + width, y + height),
        cartesian_to_isometric(x, y + height)
    ]
    
    # 调整为屏幕坐标
    screen_corners = [(cx + SCREEN_WIDTH / 2, cy + 100) for cx, cy in corners]
    
    # 计算边界
    left = min(corner[0] for corner in screen_corners)
    top = min(corner[1] for corner in screen_corners)
    right = max(corner[0] for corner in screen_corners)
    bottom = max(corner[1] for corner in screen_corners)
    
    return left, top, right, bottom