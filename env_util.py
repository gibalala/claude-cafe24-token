"""'.env' 파일 읽기/쓰기 도우미. 값은 화면에 출력하지 않는다."""
from pathlib import Path

ENV_PATH = Path(__file__).with_name(".env")


def load_env():
    if not ENV_PATH.exists():
        raise SystemExit(".env 파일이 없어요. env.example 을 복사해서 .env 로 만들고 값을 채워 주세요.")
    env = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip()
    return env


def save_env(updates):
    """기존 줄 순서를 지키면서 값만 바꾼다. 없던 키는 끝에 추가."""
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    done = set()
    for i, line in enumerate(lines):
        key = line.split("=", 1)[0].strip()
        if "=" in line and not line.lstrip().startswith("#") and key in updates:
            lines[i] = f"{key}={updates[key]}"
            done.add(key)
    for key, value in updates.items():
        if key not in done:
            lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
