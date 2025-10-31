#!/usr/bin/env python3
"""
像素平台跳跃游戏 - 主入口文件
使用多目录结构管理项目
"""
import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.game import Game

def main():
    """游戏主函数"""
    game = Game()
    game.run()

if __name__ == "__main__":
    main()