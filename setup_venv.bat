@echo off
echo 正在创建Python虚拟环境...
python -m venv venv

if %errorlevel% neq 0 (
    echo 错误: 无法创建虚拟环境。请确保已安装Python。
    pause
    exit /b 1
)

echo 虚拟环境创建成功！
echo.
echo 激活虚拟环境...
call venv\Scripts\activate.bat

echo 正在安装项目依赖...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo 错误: 依赖安装失败。
    pause
    exit /b 1
)

echo.
echo ====================================
echo 虚拟环境设置完成！
echo 要激活虚拟环境，请运行: venv\Scripts\activate.bat
echo 要运行游戏，请执行: python main.py
echo ====================================
pause