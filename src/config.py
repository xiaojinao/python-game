"""
游戏配置文件
包含游戏的各种常量和设置
"""

# 屏幕设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 物理设置
GRAVITY = 0.8
PLAYER_JUMP = -15
PLAYER_SPEED = 5

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)

# 游戏设置
INITIAL_HEALTH = 3
INITIAL_LIVES = 3
INITIAL_SCORE = 0
COIN_VALUE = 10
MAX_LEVELS = 3

# 敌人设置
DEFAULT_ENEMY_SPEED = 2
DEFAULT_ENEMY_RANGE = 100

# 字体设置
FONT_SIZE_LARGE = 36
FONT_SIZE_SMALL = 24

# 游戏状态
GAME_STATES = {
    "MENU": "menu",
    "PLAYING": "playing",
    "PAUSED": "paused",
    "GAME_OVER": "game_over",
    "LEVEL_COMPLETE": "level_complete",
    "VICTORY": "victory"
}