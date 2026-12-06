@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .env (
  copy env.example .env >nul
  echo .env 파일을 새로 만들었어요. 열리는 메모장에 Client ID와 Secret을 넣고 저장한 뒤, 이 파일을 다시 더블클릭해 주세요.
  notepad .env
) else (
  python get_token.py
)
echo.
pause
