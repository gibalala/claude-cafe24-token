"""카페24 API 호출 도우미. 토큰이 만료됐거나 곧 만료되면 알아서 갱신한 뒤 호출한다.

다른 스크립트에서:
    from cafe24_client import api
    data = api("GET", "/products?limit=1")
"""
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from env_util import load_env
from get_token import refresh

KST = timezone(timedelta(hours=9))


def _expired_soon(expires_at, margin_minutes=5):
    if not expires_at:
        return True
    try:
        t = datetime.fromisoformat(expires_at)
    except ValueError:
        return True
    if t.tzinfo is None:
        t = t.replace(tzinfo=KST)  # 카페24는 한국 시간으로 준다
    return datetime.now(KST) >= t - timedelta(minutes=margin_minutes)


def _access_token():
    env = load_env()
    if not env.get("CAFE24_REFRESH_TOKEN"):
        raise SystemExit("아직 토큰이 없어요. '1_처음_토큰받기' 파일을 먼저 더블클릭해 주세요.")
    if _expired_soon(env.get("CAFE24_REFRESH_EXPIRES_AT"), margin_minutes=0):
        raise SystemExit("2주 넘게 안 써서 토큰이 완전히 만료됐어요. '1_처음_토큰받기' 파일을 다시 더블클릭해 주세요.")
    if _expired_soon(env.get("CAFE24_ACCESS_EXPIRES_AT")):
        refresh(env, quiet=True)
        env = load_env()
    return env


def api(method, path, body=None, _retried=False):
    env = _access_token()
    req = urllib.request.Request(
        f"https://{env['CAFE24_MALL_ID']}.cafe24api.com/api/v2/admin{path}",
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": f"Bearer {env['CAFE24_ACCESS_TOKEN']}",
            "Content-Type": "application/json",
            "X-Cafe24-Api-Version": env.get("CAFE24_API_VERSION", "2026-09-01"),
        },
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        if e.code == 401 and not _retried:  # 시간이 안 맞아 만료된 경우 한 번 갱신 후 재시도
            refresh(load_env(), quiet=True)
            return api(method, path, body, _retried=True)
        raise SystemExit(f"카페24 API 실패 (HTTP {e.code}): {e.read().decode(errors='replace')[:300]}")
