# Flappy Bird 虚拟环境设置指南

## 快速开始

### Windows 用户
1. 双击运行 `setup_venv.bat` 脚本
2. 按照提示完成虚拟环境创建和依赖安装
3. 运行游戏: `python main.py`

### 手动设置

#### 1. 创建虚拟环境
```bash
python -m venv venv
```

#### 2. 激活虚拟环境
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

#### 3. 安装依赖
```bash
# 基础依赖
pip install -r requirements.txt

# 开发依赖（可选）
pip install -r requirements-dev.txt
```

#### 4. 运行游戏
```bash
python main.py
```

## 依赖说明

### 主要依赖
- `pygame==2.4.0` - 游戏开发框架

### 开发依赖
- `pygbag==0.7.1` - Web 打包工具
- `black>=22.1.0` - 代码格式化
- `pre-commit>=2.18.1` - Git 钩子
- `flake8>=4.0.1` - 代码检查
- `isort>=5.10.1` - import 排序

## 注意事项
- 确保已安装 Python 3.9 或更高版本
- 虚拟环境目录 `venv` 已添加到 `.gitignore`
- 激活虚拟环境后，命令行提示符会显示 `(venv)`