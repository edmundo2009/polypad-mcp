@echo off
chcp 65001 >nul
cd /d "C:\Users\Administrator\CODE\polypad-mcp"
call .\.venv\Scripts\activate.bat
set PYTHONIOENCODING=utf-8
python mcp_server.main