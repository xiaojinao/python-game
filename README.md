# 像素平台跳跃游戏

一个使用Pygame开发的2D平台跳跃游戏，采用多目录结构管理项目。支持2D和2.5D两种游戏模式。

## 项目结构

```
├── .venv/                 # Python虚拟环境
├── .vscode/               # VSCode配置文件
├── assets/                # 游戏资源目录
│   ├── audio/             # 音频文件（音乐和音效）
│   ├── fonts/             # 字体文件
│   ├── images/            # 图片资源（PNG和SVG格式）
│   └── sounds/            # 音效文件
├── src/                   # 源代码目录
│   ├── audio/             # 音频管理模块
│   ├── config.py          # 游戏配置文件
│   ├── entities/          # 游戏实体模块
│   │   ├── player.py      # 玩家类
│   │   ├── game_entities.py # 游戏实体基类
│   │   ├── character_stats.py # 角色属性系统
│   │   ├── interactive.py # 交互对象
│   │   └── npc.py         # NPC角色
│   ├── game.py            # 2D游戏主模块
│   ├── game_25d.py        # 2.5D游戏主模块
│   ├── levels/            # 关卡模块
│   │   ├── level.py       # 关卡类
│   │   ├── scene.py       # 场景管理
│   │   └── story.py       # 剧情系统
│   ├── ui/                # 用户界面模块
│   │   ├── ui.py          # UI基类
│   │   ├── dialogue.py    # 对话系统
│   │   └── inventory.py   # 物品栏系统
│   └── utils/             # 工具函数模块
│       ├── camera.py      # 摄像机系统
│       ├── game_utils.py  # 游戏工具函数
│       └── isometric.py   # 等轴测投影工具
├── create_images.py       # 图像资源生成脚本
├── demo_25d.py           # 2.5D演示程序
├── main.py               # 2D游戏入口文件
├── main_25d.py           # 2.5D游戏入口文件
├── pixel_platformer.py   # 像素平台跳跃游戏主文件
└── README.md             # 项目说明文件
```

## 游戏玩法

### 控制方式
- **左右移动**: 方向键左/右 或 A/D键
- **跳跃**: 空格键 或 W键 或 方向键上
- **暂停**: P键
- **退出**: ESC键

### 游戏目标
- 控制角色在平台间跳跃
- 收集金币获得分数
- 避开或消灭敌人
- 到达绿色终点区域完成关卡
- 完成所有关卡获得胜利

### 游戏元素
- **玩家**: 红色方块，可以左右移动和跳跃
- **平台**: 棕色方块，玩家可以在上面站立
- **敌人**: 紫色/橙色/灰色方块，接触会损失生命值
- **金币**: 黄色圆形，收集可获得分数
- **道具**: 不同颜色的方块，提供各种增益效果
- **终点**: 绿色方块，到达后进入下一关

### 敌人类型
- **基础敌人** (紫色): 移动速度中等，造成1点伤害
- **快速敌人** (橙色): 移动速度快，造成1点伤害
- **强壮敌人** (灰色): 移动速度慢，造成2点伤害

### 道具类型
- **生命恢复** (浅红色): 恢复1点生命值
- **速度提升** (浅蓝色): 临时提升移动速度
- **跳跃提升** (浅绿色): 临时提升跳跃高度

## 技术特性

### 核心功能
- **双模式支持**: 同时支持2D和2.5D游戏模式
- **模块化架构**: 采用分层设计，便于维护和扩展
- **物理引擎**: 实现重力、碰撞检测、跳跃等物理效果
- **粒子系统**: 提供丰富的视觉效果
- **音频系统**: 支持背景音乐和音效播放
- **UI系统**: 完整的用户界面，包括HUD、菜单、对话框等

### 游戏模式
- **2D模式** (`main.py`): 传统2D平台跳跃游戏
- **2.5D模式** (`main_25d.py`): 等轴测投影的2.5D游戏体验

## 运行游戏

### 环境要求
- Python 3.8+
- Pygame 2.0+

### 安装依赖
```bash
pip install pygame
```

### 运行方式

**运行2D游戏**:
```bash
python main.py
```

**运行2.5D游戏**:
```bash
python main_25d.py
```

**运行演示程序**:
```bash
python demo_25d.py
```

**生成图像资源** (如果需要):
```bash
python create_images.py
```

### 使用虚拟环境 (推荐)
```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境 (Windows)
.venv\Scripts\activate

# 安装依赖
pip install pygame
```

## 游戏特性

- 多关卡设计，难度递增
- 多种敌人类型，各有不同特性
- 道具系统，提供各种增益效果
- 粒子效果，增强游戏视觉体验
- 完整的UI系统，包括HUD、暂停界面等
- 音效支持（需要添加音效文件到assets/sounds目录）

## 模块说明

### 核心模块
- **config.py**: 游戏配置文件，包含屏幕设置、物理参数、颜色定义等
- **game.py**: 2D游戏主循环，处理游戏状态、输入、渲染等
- **game_25d.py**: 2.5D游戏主循环，支持等轴测投影

### 实体模块 (entities/)
- **player.py**: 玩家角色类，处理移动、跳跃、碰撞等
- **game_entities.py**: 游戏实体基类，包含敌人、道具、平台等
- **character_stats.py**: 角色属性系统，管理生命值、分数等
- **interactive.py**: 交互对象系统，支持可交互的游戏元素
- **npc.py**: NPC角色系统，支持非玩家角色的行为

### 关卡模块 (levels/)
- **level.py**: 关卡管理，包含关卡创建、加载、切换等功能
- **scene.py**: 场景管理，处理游戏场景的渲染和逻辑
- **story.py**: 剧情系统，支持游戏剧情和对话

### UI模块 (ui/)
- **ui.py**: UI基类，提供按钮、文本、面板等UI组件
- **dialogue.py**: 对话系统，支持角色对话和剧情推进
- **inventory.py**: 物品栏系统，管理玩家收集的物品

### 工具模块 (utils/)
- **camera.py**: 摄像机系统，支持视角跟随和缩放
- **game_utils.py**: 游戏工具函数，包含辅助函数和工具类
- **isometric.py**: 等轴测投影工具，支持2.5D坐标转换

## 自定义内容

### 添加新关卡
在`src/levels/level.py`中的`Level`类中添加新的关卡创建方法。

### 添加新敌人
在`src/entities/game_entities.py`中的`Enemy`类中添加新的敌人类型。

### 添加新道具
在`src/entities/game_entities.py`中的`PowerUp`类中添加新的道具类型。

### 修改游戏参数
在`src/config.py`中修改游戏的各种参数，如屏幕大小、颜色、物理参数等。

### 添加新游戏模式
1. 在`src/`目录下创建新的游戏主文件
2. 继承或参考现有的游戏类结构
3. 在项目根目录创建对应的入口文件

### 扩展UI系统
1. 在`src/ui/`目录下添加新的UI组件
2. 继承`UI`基类实现自定义功能
3. 在游戏主循环中集成新的UI组件

## API参考

### 主要类和方法

#### Game类 (src/game.py)
- `__init__()`: 初始化游戏，设置屏幕、时钟、加载资源
- `run()`: 游戏主循环
- `handle_events()`: 处理用户输入事件
- `update()`: 更新游戏状态
- `render()`: 渲染游戏画面

#### Player类 (src/entities/player.py)
- `update()`: 更新玩家状态，处理移动和物理效果
- `jump()`: 执行跳跃动作
- `take_damage()`: 处理玩家受伤
- `collect_coin()`: 收集金币

#### Level类 (src/levels/level.py)
- `create_level()`: 创建关卡布局
- `check_collisions()`: 检测碰撞
- `spawn_enemies()`: 生成敌人
- `spawn_powerups()`: 生成道具

## 配置说明

### 游戏参数 (src/config.py)

#### 屏幕设置
```python
SCREEN_WIDTH = 800    # 屏幕宽度
SCREEN_HEIGHT = 600   # 屏幕高度
FPS = 60              # 帧率
```

#### 物理参数
```python
GRAVITY = 0.8         # 重力加速度
PLAYER_JUMP = -15     # 跳跃初速度
PLAYER_SPEED = 5      # 玩家移动速度
```

#### 游戏设置
```python
INITIAL_HEALTH = 3    # 初始生命值
INITIAL_LIVES = 3     # 初始生命数
COIN_VALUE = 10      # 金币价值
MAX_LEVELS = 3       # 最大关卡数
```

## 开发计划

### 短期目标
- [ ] 添加更多关卡和敌人类型
- [ ] 优化游戏性能和代码结构
- [ ] 添加音效和背景音乐
- [ ] 添加更多视觉效果

## 故障排除

### 常见问题

**游戏无法启动**
- 确保已安装Python 3.8+和Pygame库
- 检查虚拟环境是否正确激活
- 验证依赖包是否完整安装

**图像显示异常**
- 检查assets/images目录下的资源文件
- 确认图像文件格式支持（PNG/SVG）
- 验证文件路径是否正确

**性能问题**
- 降低游戏帧率（修改config.py中的FPS）
- 减少同时显示的实体数量
- 优化图像资源大小

## 贡献指南

欢迎提交问题报告和功能请求！

### 提交问题
1. 在GitHub Issues中描述问题
2. 提供复现步骤和错误信息
3. 包含操作系统和Python版本信息

### 提交代码
1. Fork项目仓库
2. 创建功能分支
3. 编写测试用例
4. 提交Pull Request

### 代码规范
- 遵循PEP 8编码规范
- 添加适当的注释和文档
- 确保向后兼容性
- 编写单元测试

## GitHub上传指南

### 需要上传的文件
以下文件和目录**需要**上传到GitHub：

#### 源代码文件
- `src/` 目录下的所有Python源代码文件
- `main.py` - 2D游戏入口文件
- `main_25d.py` - 2.5D游戏入口文件
- `demo_25d.py` - 演示程序
- `pixel_platformer.py` - 像素平台跳跃游戏主文件
- `create_images.py` - 图像资源生成脚本

#### 资源文件
- `assets/images/` - 游戏图像资源（PNG/SVG格式）
- `assets/fonts/` - 字体文件
- `assets/audio/` - 音频文件目录结构（不含大文件）
- `assets/sounds/` - 音效文件目录结构

#### 文档文件
- `README.md` - 项目说明文档
- `.gitignore` - Git忽略规则文件
- `.vscode/launch.json` - VSCode调试配置（可选）
- `.vscode/settings.json` - VSCode设置（可选）

### 不需要上传的文件
以下文件和目录**不需要**上传到GitHub（已在.gitignore中配置）：

#### 虚拟环境
- `.venv/` - Python虚拟环境目录
- `venv/` - 备用虚拟环境目录

#### 编译文件
- `__pycache__/` - Python字节码缓存目录
- `*.pyc` - 编译后的Python文件
- `*.pyo` - 优化后的Python文件

#### IDE和系统文件
- `.vscode/` 中的临时文件（除配置外）
- `.idea/` - IntelliJ IDEA配置文件
- `.DS_Store` - macOS系统文件
- `Thumbs.db` - Windows缩略图缓存

#### 构建产物
- `build/` - 构建输出目录
- `dist/` - 分发文件目录
- `*.egg-info/` - Python包信息

### 上传前检查清单
1. 确保已创建并配置`.gitignore`文件
2. 检查虚拟环境目录是否已排除
3. 验证编译缓存文件是否已排除
4. 确认大文件（如音频文件）是否需要单独管理
5. 测试从干净克隆是否能正常运行项目

### 大文件管理建议
如果项目包含大型媒体文件（如高清音频、视频等）：
- 考虑使用Git LFS（Large File Storage）
- 或将大文件放在单独的存储库中
- 提供下载链接而不是直接包含在仓库中

## 许可证

本项目采用MIT许可证，详见LICENSE文件。