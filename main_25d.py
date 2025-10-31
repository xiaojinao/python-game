"""
2.5D游戏启动脚本
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game_25d import main

if __name__ == "__main__":
    main()