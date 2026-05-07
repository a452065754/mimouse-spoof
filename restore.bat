@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
echo ==========================================
echo   MiMouse M4AI 设备伪装 - 一键还原
echo ==========================================
echo.

:: 找 M-AI
set "TARGET="
if exist "%LOCALAPPDATA%\Programs\M-AI\resources\app.asar.unpacked" (
    set "TARGET=%LOCALAPPDATA%\Programs\M-AI\resources\app.asar.unpacked"
    goto :found
)
for %%D in (C D E F G H I J K L M N O P Q R S T U V W X Y Z) do (
    if exist "%%D:\" (
        for /f "delims=" %%a in ('dir /s /b "%%D:\M-AI.exe" 2^>nul') do (
            if not defined TARGET (
                set "DIR=%%~dpa"
                if exist "!DIR!resources\app.asar.unpacked" (
                    set "TARGET=!DIR!resources\app.asar.unpacked"
                    echo [发现] %%D盘
                )
            )
        )
    )
)

:found
if not defined TARGET (
    echo [错误] 未找到 M-AI 安装目录！
    pause
    exit /b 1
)

set "JS_FILE=%TARGET%\js\app.970b6ddd.js"
set "BAK_FILE=%JS_FILE%.bak"

if exist "%BAK_FILE%" (
    echo [还原] 从备份恢复...
    copy /Y "%BAK_FILE%" "%JS_FILE%" >nul
    del "%BAK_FILE%"
    echo [完成] 已还原原始文件！
) else (
    echo [错误] 未找到备份文件！
    echo 请手动删除 app.970b6ddd.js，让 M-AI 重新解压。
)
echo.
pause