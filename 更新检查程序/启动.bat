@echo off
echo ========================================
echo 说明：
echo 1. 将最新导出的zip包放入此目录，启动程序后会在同目录下修改两种 json 文件 (如有更新)，并输出日志文件
echo 2. save.json 用于备份所有对话，以号码后四位为后缀，用于标记用户
echo 3. updates.json 用于存放所有更新，可以叠加 (所有用户共用)
echo 4. log.txt 用于列出具体更新信息
echo 5. 已提供示例文件 (example.zip)
echo ========================================

echo.
set /p choice=Hit Enter to start...
echo.
python update_checker.py
echo.
pause