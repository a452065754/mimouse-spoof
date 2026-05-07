@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
echo ==========================================
echo   MiMouse M4AI 设备伪装 - 一键部署
echo ==========================================
echo.

:: 找 M-AI 安装目录
set "TARGET="

:: 方法1: 默认路径
if exist "%LOCALAPPDATA%\Programs\M-AI\resources\app.asar.unpacked\js\app.970b6ddd.js" (
    set "TARGET=%LOCALAPPDATA%\Programs\M-AI\resources\app.asar.unpacked"
    echo [自动] 默认安装路径
    goto :found
)

:: 方法2: 搜索所有磁盘
echo [搜索] 扫描所有磁盘...
for %%D in (C D E F G H I J K L M N O P Q R S T U V W X Y Z) do (
    if exist "%%D:\" (
        for /f "delims=" %%a in ('dir /s /b "%%D:\M-AI.exe" 2^>nul') do (
            if not defined TARGET (
                set "DIR=%%~dpa"
                if exist "!DIR!resources\app.asar.unpacked\js\app.970b6ddd.js" (
                    set "TARGET=!DIR!resources\app.asar.unpacked"
                    echo [发现] %%D盘
                )
            )
        )
    )
)

:: 方法3: 手动输入
if not defined TARGET (
    echo.
    echo [提示] 未找到，请手动输入 app.asar.unpacked\js 目录
    echo 例如: C:\Users\用户名\AppData\Local\Programs\M-AI\resources\app.asar.unpacked\js
    set /p MANUAL="路径: "
    if exist "!MANUAL!\app.970b6ddd.js" (
        for %%I in ("!MANUAL!") do set "TARGET=%%~dpI"
        set "TARGET=!TARGET:~0,-1!"
    )
)

:found
if not defined TARGET (
    echo [错误] 未找到 M-AI 安装目录！
    pause
    exit /b 1
)

set "JS_FILE=%TARGET%\js\app.970b6ddd.js"
echo [目标] %JS_FILE%

:: 检查 Python
python --version 2>nul
if errorlevel 1 (
    echo.
    echo [提示] 需要 Python 才能运行补丁器
    echo 下载: https://www.python.org/downloads/
    echo 安装时请勾选 "Add Python to PATH"
    pause
    exit /b 1
)

:: 运行补丁器
echo.
echo [运行] Python 补丁器...
python "%~dp0patcher.py" "%JS_FILE%"

echo.
echo 如果显示"补丁应用成功"，请重启咪鼠AI软件。
pause