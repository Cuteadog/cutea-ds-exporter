@echo off
echo ========================================
echo 说明：
echo 1. 相关配置可在Python源码头部修改
echo 2. 启动程序后，按照指定目录内部层级生成所有html的索引页面
echo 3. 索引依赖相对路径
echo 4. 已提供示例文件 (example目录)
echo ========================================

echo.
set /p choice=Hit Enter to start...
echo.
python index_maker.py
echo.
pause