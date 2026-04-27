@echo off
echo ========================================
echo 说明：
echo 1. 将 json 文件放入此目录，启动程序后会在同目录下输出两种json文件
echo 2. integrate.json 用于存放每轮筛选的对话，以序号为后缀
echo 3. remain.json 用于存放剩余对话
echo 4. 目录中的所有*.json都可以参与读取，输出时重名会覆盖 (而不是追加)，所以要及时转移！
echo 5. 本程序只改变对话的分配方式，不会做删减
echo 6. 已提供示例文件 (example.json)
echo ========================================

echo.
set /p choice=Hit Enter to start...
echo.
python selector.py
echo.
pause