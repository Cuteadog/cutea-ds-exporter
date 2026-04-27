@echo off
echo ========================================
echo 说明：
echo 1. 将 json 文件放入此目录，启动程序后会在exported_conversations目录下输出独立的 html 文件以及额外的索引文件
echo 2. 有的对话会存在多分支，SingleLine只选取最长分支，而 MultiLine 保留所有分支
echo 3. 已提供示例文件 (example.json)
echo ========================================

echo.
echo Input "1" for MultiLine.py
echo Otherwise for SingleLine.py
set /p choice=
echo.

if "%choice%"=="1" (
    python MultiLine.py
) else (
    python SingleLine.py
)

echo.
pause