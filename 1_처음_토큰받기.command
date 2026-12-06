#!/bin/zsh
# 더블클릭하면 터미널이 열리면서 실행돼요.
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  cp env.example .env
  echo ".env 파일을 새로 만들었어요. 열리는 파일에 Client ID와 Secret을 넣고 저장한 뒤, 이 파일을 다시 더블클릭해 주세요."
  open -e .env
else
  python3 get_token.py
fi
echo
read -k1 "?아무 키나 누르면 창이 닫혀요."
