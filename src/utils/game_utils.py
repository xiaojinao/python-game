"""
游戏工具模块
包含各种辅助函数和工具类
"""
import pygame
import os


def load_image(filename, color_key=None):
    """
    加载图片并优化
    
    Args:
        filename: 图片文件名
        color_key: 透明色键值
        
    Returns:
        优化后的图片表面
    """
    fullname = os.path.join('assets', 'images', filename)
    try:
        # 优先尝试加载PNG文件
        png_filename = filename.replace('.svg', '.png')
        png_fullname = os.path.join('assets', 'images', png_filename)
        if os.path.exists(png_fullname):
            image = pygame.image.load(png_fullname)
        elif filename.endswith('.svg'):
            # 如果是SVG文件，需要特殊处理
            # 对于SVG，我们尝试转换为PNG
            # 这里简化处理，直接使用pygame的图像加载
            # 在实际项目中，可能需要使用cairosvg或其他库来转换SVG
            try:
                import cairosvg
                png_data = cairosvg.svg2png(url=fullname)
                import io
                image = pygame.image.load(io.BytesIO(png_data))
            except (ImportError, OSError) as e:
                # 如果没有cairosvg或cairo库，使用备用图像
                print(f"警告: 无法加载SVG文件 {filename}，使用备用图像")
                # 创建一个简单的备用图像
                if "player" in filename:
                    image = pygame.Surface((32, 32))
                    image.fill((0, 0, 0, 0))  # 透明背景
                    pygame.draw.rect(image, (74, 144, 226), (8, 4, 16, 8))  # 简单的蓝色矩形代表玩家
                elif "enemy" in filename:
                    image = pygame.Surface((32, 32))
                    image.fill((0, 0, 0, 0))  # 透明背景
                    if "basic" in filename:
                        pygame.draw.rect(image, (211, 47, 47), (6, 12, 20, 10))  # 简单的红色矩形代表基础敌人
                    elif "fast" in filename:
                        pygame.draw.rect(image, (255, 152, 0), (6, 12, 20, 10))  # 橙色矩形代表快速敌人
                    elif "strong" in filename:
                        pygame.draw.rect(image, (123, 31, 162), (6, 12, 20, 10))  # 紫色矩形代表强壮敌人
                elif "platform" in filename:
                    image = pygame.Surface((32, 8))
                    if "grass" in filename:
                        image.fill((124, 179, 66))  # 草绿色
                    else:
                        image.fill((139, 115, 85))  # 石头色
                elif "coin" in filename:
                    image = pygame.Surface((32, 32))
                    image.fill((0, 0, 0, 0))  # 透明背景
                    pygame.draw.circle(image, (255, 193, 7), (16, 16), 14)  # 金色圆形
                elif "goal" in filename:
                    image = pygame.Surface((32, 32))
                    image.fill((0, 0, 0, 0))  # 透明背景
                    pygame.draw.rect(image, (76, 175, 80), (14, 2, 4, 28))  # 绿色旗杆
                    pygame.draw.polygon(image, (76, 175, 80), [(18, 2), (30, 8), (18, 14)])  # 绿色旗帜
                elif "powerup" in filename:
                    image = pygame.Surface((32, 32))
                    image.fill((0, 0, 0, 0))  # 透明背景
                    if "health" in filename:
                        pygame.draw.circle(image, (244, 67, 54), (16, 16), 12)  # 红心
                    elif "speed" in filename:
                        pygame.draw.polygon(image, (255, 193, 7), [(16, 2), (22, 14), (18, 14), (20, 30), (14, 18), (18, 18)])  # 闪电
                    elif "jump" in filename:
                        pygame.draw.ellipse(image, (156, 39, 176), (10, 8, 12, 16))  # 翅膀
                elif "background" in filename:
                    # 创建简单的背景
                    image = pygame.Surface((800, 600))
                    # 天空渐变
                    for y in range(600):
                        color_value = int(135 + (y / 600) * 50)  # 从浅蓝到深蓝
                        pygame.draw.line(image, (color_value, color_value + 50, 255), (0, y), (800, y))
                    # 添加一些云朵
                    for i in range(5):
                        x = 100 + i * 150
                        y = 50 + (i % 2) * 100
                        pygame.draw.ellipse(image, (255, 255, 255), (x, y, 80, 40))
                        pygame.draw.ellipse(image, (255, 255, 255), (x+20, y-10, 60, 35))
                        pygame.draw.ellipse(image, (255, 255, 255), (x+40, y, 70, 35))
                else:
                    # 默认图像
                    image = pygame.Surface((32, 32))
                    image.fill((128, 128, 128))
        else:
            image = pygame.image.load(fullname)
    except pygame.error as message:
        print(f"无法加载图片: {filename}")
        # 创建一个简单的备用图像
        image = pygame.Surface((32, 32))
        image.fill((255, 0, 255))  # 洋红色表示错误
    
    image = image.convert()
    if color_key is not None:
        if color_key == -1:
            color_key = image.get_at((0, 0))
        image.set_colorkey(color_key, pygame.RLEACCEL)
    
    return image


def load_sound(filename):
    """
    加载声音文件
    
    Args:
        filename: 声音文件名
        
    Returns:
        声音对象
    """
    fullname = os.path.join('assets', 'sounds', filename)
    try:
        sound = pygame.mixer.Sound(fullname)
    except pygame.error as message:
        print(f"无法加载声音: {filename}")
        raise SystemExit(message)
    
    return sound


def get_available_font(chinese_fonts=None):
    """
    获取系统中可用的字体，优先选择中文字体
    
    Args:
        chinese_fonts: 中文字体名称列表
        
    Returns:
        可用的字体名称
    """
    if chinese_fonts is None:
        chinese_fonts = ["microsoftyahei", "simhei", "simsun", "kaiti", "fangsong", 
                         "notosanscjksc", "sourcehansanscn", "wqy-zenhei", "wqy-microhei"]
    
    available_fonts = pygame.font.get_fonts()
    
    # 检查是否有中文字体
    for font_name in chinese_fonts:
        if font_name in available_fonts:
            return font_name
    
    # 如果没有找到中文字体，尝试使用默认字体
    return None  # 表示使用默认字体


def draw_text(surface, text, font, color, pos, center=False):
    """
    在指定位置绘制文本
    
    Args:
        surface: 目标表面
        text: 要绘制的文本
        font: 字体对象
        color: 文本颜色
        pos: 位置坐标 (x, y)
        center: 是否居中绘制
    """
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if center:
        text_rect.center = pos
    else:
        text_rect.topleft = pos
    
    surface.blit(text_surface, text_rect)


def create_particle_effect(pos, color, count=10, speed_range=(1, 3), size_range=(2, 5)):
    """
    创建粒子效果
    
    Args:
        pos: 粒子起始位置
        color: 粒子颜色
        count: 粒子数量
        speed_range: 速度范围 (min, max)
        size_range: 大小范围 (min, max)
        
    Returns:
        粒子列表
    """
    particles = []
    for _ in range(count):
        import random
        particle = {
            'pos': list(pos),
            'vel': [random.uniform(-speed_range[1], speed_range[1]), 
                   random.uniform(-speed_range[1], speed_range[1])],
            'size': random.randint(size_range[0], size_range[1]),
            'color': color,
            'life': 30  # 粒子生命周期
        }
        particles.append(particle)
    
    return particles


def update_particles(particles):
    """
    更新粒子状态
    
    Args:
        particles: 粒子列表
        
    Returns:
        更新后的粒子列表
    """
    for particle in particles[:]:
        particle['pos'][0] += particle['vel'][0]
        particle['pos'][1] += particle['vel'][1]
        particle['vel'][1] += 0.2  # 重力效果
        particle['life'] -= 1
        
        if particle['life'] <= 0:
            particles.remove(particle)
    
    return particles


def draw_particles(surface, particles):
    """
    绘制粒子
    
    Args:
        surface: 目标表面
        particles: 粒子列表
    """
    for particle in particles:
        alpha = int(255 * (particle['life'] / 30))
        color = (*particle['color'], alpha) if len(particle['color']) == 3 else particle['color']
        pygame.draw.circle(surface, particle['color'], 
                          (int(particle['pos'][0]), int(particle['pos'][1])), 
                          particle['size'])