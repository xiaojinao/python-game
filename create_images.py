import pygame
import os

# 创建图像资源目录
os.makedirs('assets/images', exist_ok=True)

# 创建玩家图像 (32x32像素)
player_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 身体
pygame.draw.rect(player_surface, (74, 144, 226), (8, 12, 16, 12))
# 头部
pygame.draw.circle(player_surface, (74, 144, 226), (16, 8), 6)
# 眼睛
pygame.draw.circle(player_surface, (255, 255, 255), (13, 6), 2)
pygame.draw.circle(player_surface, (255, 255, 255), (19, 6), 2)
pygame.draw.circle(player_surface, (0, 0, 0), (13, 6), 1)
pygame.draw.circle(player_surface, (0, 0, 0), (19, 6), 1)
# 腿
pygame.draw.rect(player_surface, (74, 144, 226), (10, 24, 4, 8))
pygame.draw.rect(player_surface, (74, 144, 226), (18, 24, 4, 8))
pygame.image.save(player_surface, 'assets/images/player.png')

# 创建基础敌人图像 (32x32像素)
enemy_basic_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 身体
pygame.draw.rect(enemy_basic_surface, (211, 47, 47), (6, 10, 20, 14))
# 头部
pygame.draw.rect(enemy_basic_surface, (211, 47, 47), (10, 4, 12, 8))
# 眼睛 (红色发光)
pygame.draw.circle(enemy_basic_surface, (255, 255, 0), (14, 8), 2)
pygame.draw.circle(enemy_basic_surface, (255, 255, 0), (18, 8), 2)
# 牙齿
pygame.draw.polygon(enemy_basic_surface, (255, 255, 255), [(12, 14), (14, 16), (12, 16)])
pygame.draw.polygon(enemy_basic_surface, (255, 255, 255), [(20, 14), (18, 16), (20, 16)])
pygame.image.save(enemy_basic_surface, 'assets/images/enemy_basic.png')

# 创建快速敌人图像 (32x32像素)
enemy_fast_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 身体 (更瘦长)
pygame.draw.rect(enemy_fast_surface, (255, 152, 0), (10, 8, 12, 16))
# 头部 (三角形)
pygame.draw.polygon(enemy_fast_surface, (255, 152, 0), [(16, 2), (10, 8), (22, 8)])
# 眼睛 (黄色发光)
pygame.draw.circle(enemy_fast_surface, (255, 255, 0), (14, 6), 2)
pygame.draw.circle(enemy_fast_surface, (255, 255, 0), (18, 6), 2)
# 尾巴
pygame.draw.polygon(enemy_fast_surface, (255, 152, 0), [(22, 12), (28, 10), (28, 16)])
pygame.image.save(enemy_fast_surface, 'assets/images/enemy_fast.png')

# 创建强壮敌人图像 (32x32像素)
enemy_strong_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 身体 (更宽)
pygame.draw.rect(enemy_strong_surface, (123, 31, 162), (4, 10, 24, 16))
# 头部
pygame.draw.rect(enemy_strong_surface, (123, 31, 162), (8, 4, 16, 8))
# 眼睛 (紫色发光)
pygame.draw.circle(enemy_strong_surface, (255, 0, 255), (12, 8), 2)
pygame.draw.circle(enemy_strong_surface, (255, 0, 255), (20, 8), 2)
# 盔甲装饰
pygame.draw.rect(enemy_strong_surface, (200, 100, 200), (6, 14, 4, 8))
pygame.draw.rect(enemy_strong_surface, (200, 100, 200), (22, 14, 4, 8))
pygame.image.save(enemy_strong_surface, 'assets/images/enemy_strong.png')

# 创建草地平台图像 (96x24像素)
platform_grass_surface = pygame.Surface((96, 24), pygame.SRCALPHA)
# 土壤层
pygame.draw.rect(platform_grass_surface, (139, 115, 85), (0, 8, 96, 16))
# 草层
pygame.draw.rect(platform_grass_surface, (124, 179, 66), (0, 0, 96, 10))
# 草细节
for i in range(0, 96, 8):
    pygame.draw.line(platform_grass_surface, (104, 159, 56), (i, 8), (i+2, 12), 2)
    pygame.draw.line(platform_grass_surface, (104, 159, 56), (i+4, 8), (i+6, 12), 2)
pygame.image.save(platform_grass_surface, 'assets/images/platform_grass.png')

# 创建石头平台图像 (96x24像素)
platform_stone_surface = pygame.Surface((96, 24), pygame.SRCALPHA)
# 主体
pygame.draw.rect(platform_stone_surface, (139, 115, 85), (0, 0, 96, 24))
# 石头纹理
for i in range(0, 96, 16):
    pygame.draw.circle(platform_stone_surface, (119, 95, 65), (i+8, 12), 4)
    pygame.draw.rect(platform_stone_surface, (119, 95, 65), (i+4, 4, 8, 4))
    pygame.draw.rect(platform_stone_surface, (119, 95, 65), (i+12, 16, 8, 4))
pygame.image.save(platform_stone_surface, 'assets/images/platform_stone.png')

# 创建金币图像 (24x24像素)
coin_surface = pygame.Surface((24, 24), pygame.SRCALPHA)
# 外圈
pygame.draw.circle(coin_surface, (255, 193, 7), (12, 12), 10)
# 内圈
pygame.draw.circle(coin_surface, (255, 235, 59), (12, 12), 8)
# 货币符号
pygame.draw.circle(coin_surface, (255, 193, 7), (12, 12), 6, 2)
# 高光
pygame.draw.circle(coin_surface, (255, 255, 200), (10, 8), 2)
pygame.image.save(coin_surface, 'assets/images/coin.png')

# 创建终点旗帜图像 (48x64像素)
goal_surface = pygame.Surface((48, 64), pygame.SRCALPHA)
# 旗杆
pygame.draw.rect(goal_surface, (139, 69, 19), (22, 0, 4, 64))
# 旗帜
pygame.draw.polygon(goal_surface, (76, 175, 80), [(26, 0), (46, 10), (26, 20)])
# 旗帜图案
pygame.draw.circle(goal_surface, (255, 255, 255), (36, 10), 4)
pygame.image.save(goal_surface, 'assets/images/goal.png')

# 创建生命值道具图像 (32x32像素)
powerup_health_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 红心
pygame.draw.polygon(powerup_health_surface, (244, 67, 54), 
                   [(16, 8), (8, 16), (16, 24), (24, 16)])
# 高光
pygame.draw.circle(powerup_health_surface, (255, 150, 150), (14, 12), 3)
# 光环
pygame.draw.circle(powerup_health_surface, (255, 200, 200), (16, 16), 14, 2)
pygame.image.save(powerup_health_surface, 'assets/images/powerup_health.png')

# 创建速度道具图像 (32x32像素)
powerup_speed_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 闪电
pygame.draw.polygon(powerup_speed_surface, (255, 193, 7), 
                   [(16, 4), (10, 14), (14, 14), (12, 28), (20, 16), (16, 16)])
# 光环
pygame.draw.circle(powerup_speed_surface, (255, 235, 100), (16, 16), 14, 2)
# 高光
pygame.draw.circle(powerup_speed_surface, (255, 255, 200), (14, 10), 2)
pygame.image.save(powerup_speed_surface, 'assets/images/powerup_speed.png')

# 创建跳跃道具图像 (32x32像素)
powerup_jump_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
# 翅膀
pygame.draw.ellipse(powerup_jump_surface, (156, 39, 176), (4, 8, 10, 16))
pygame.draw.ellipse(powerup_jump_surface, (156, 39, 176), (18, 8, 10, 16))
# 主体
pygame.draw.ellipse(powerup_jump_surface, (200, 100, 200), (10, 12, 12, 8))
# 光环
pygame.draw.circle(powerup_jump_surface, (200, 150, 255), (16, 16), 14, 2)
# 高光
pygame.draw.circle(powerup_jump_surface, (255, 200, 255), (14, 12), 2)
pygame.image.save(powerup_jump_surface, 'assets/images/powerup_jump.png')

# 创建背景图像 (800x600像素)
background_surface = pygame.Surface((800, 600), pygame.SRCALPHA)
# 天空渐变
for y in range(600):
    color_value = int(135 + (y / 600) * 50)  # 从浅蓝到深蓝
    pygame.draw.line(background_surface, (color_value, color_value + 50, 255), (0, y), (800, y))
# 云朵
for i in range(5):
    x = 100 + i * 150
    y = 50 + (i % 2) * 100
    pygame.draw.ellipse(background_surface, (255, 255, 255), (x, y, 80, 40))
    pygame.draw.ellipse(background_surface, (255, 255, 255), (x+20, y-10, 60, 35))
    pygame.draw.ellipse(background_surface, (255, 255, 255), (x+40, y, 70, 35))
# 远山
pygame.draw.polygon(background_surface, (100, 100, 150), 
                    [(0, 400), (200, 250), (400, 350), (600, 200), (800, 300), (800, 600), (0, 600)])
pygame.draw.polygon(background_surface, (120, 120, 170), 
                    [(0, 450), (300, 300), (500, 400), (800, 350), (800, 600), (0, 600)])
pygame.image.save(background_surface, 'assets/images/background.png')

print("所有PNG图像资源已创建完成！")