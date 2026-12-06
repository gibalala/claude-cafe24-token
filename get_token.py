"""카페24 토큰 받기.

사용법 (보통은 '1_처음_토큰받기.command' 더블클릭으로 실행)
  python3 get_token.py          # 처음 한 번 : 허용 화면 열기 → 넘어간 주소 붙여넣기 → 토큰 저장
  python3 get_token.py refresh  # 수동 갱신 (보통은 cafe24_client.py 가 알아서 함)

토큰 값은 화면에 출력하지 않고 .env 파일에만 저장한다.
"""
import base64
import json
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

from env_util import load_env, save_env


def require(env, *keys):
    missing = [k for k in keys if not env.get(k)]
    if missing:
        raise SystemExit(f".env 에 값이 비어 있어요: {', '.join(missing)}")


def request_token(env, form):
    url = f"https://{env['CAFE24_MALL_ID']}.cafe24api.com/api/v2/oauth/token"
    basic = base64.b64encode(f"{env['CAFE24_CLIENT_ID']}:{env['CAFE24_CLIENT_SECRET']}".encode()).decode()
    req = urllib.request.Request(
        url,
        data=urllib.parse.urlencode(form).encode(),
        headers={"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            err = json.loads(body)
            detail = f"{err.get('error')} - {err.get('error_description')}"
        except ValueError:
            detail = body[:300]
        raise SystemExit(f"토큰 받기 실패 (HTTP {e.code}): {detail}")


def save_tokens(data, quiet=False):
    save_env({
        "CAFE24_ACCESS_TOKEN": data["access_token"],
        "CAFE24_REFRESH_TOKEN": data["refresh_token"],
        "CAFE24_ACCESS_EXPIRES_AT": data.get("expires_at", ""),
        "CAFE24_REFRESH_EXPIRES_AT": data.get("refresh_token_expires_at", ""),
    })
    if quiet:
        return
    print("성공! 토큰을 .env 에 저장했어요. (값은 화면에 표시하지 않음)")
    print(f"  액세스 토큰 만료 : {data.get('expires_at')}")
    print(f"  리프레시 토큰 만료 : {data.get('refresh_token_expires_at')}")
    print(f"  받은 권한 : {', '.join(data.get('scopes', []))}")


def authorize(env):
    require(env, "CAFE24_MALL_ID", "CAFE24_CLIENT_ID", "CAFE24_CLIENT_SECRET", "CAFE24_REDIRECT_URI", "CAFE24_SCOPE")
    state = secrets.token_urlsafe(12)
    params = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": env["CAFE24_CLIENT_ID"],
        "state": state,
        "redirect_uri": env["CAFE24_REDIRECT_URI"],
        "scope": env["CAFE24_SCOPE"],
    })
    url = f"https://{env['CAFE24_MALL_ID']}.cafe24api.com/api/v2/oauth/authorize?{params}"
    print("1) 브라우저에서 카페24 허용 화면을 엽니다. 관리자 로그인 후 '동의'를 눌러 주세요.")
    print(f"   (안 열리면 이 주소를 직접 여세요)\n   {url}\n")
    webbrowser.open(url)
    pasted = input("2) 동의 후 넘어간 페이지의 주소창 주소를 통째로 붙여넣고 엔터 (1분 안에!):\n> ").strip()
    query = urllib.parse.parse_qs(urllib.parse.urlparse(pasted).query)
    code = (query.get("code") or [pasted])[0]
    if query.get("state") and query["state"][0] != state:
        raise SystemExit("state 값이 달라요. 방금 연 허용 화면에서 받은 주소인지 확인하고 다시 실행해 주세요.")
    if query.get("error"):
        raise SystemExit(f"허용 실패: {query['error'][0]} - {query.get('error_description', [''])[0]}")
    data = request_token(env, {"grant_type": "authorization_code", "code": code, "redirect_uri": env["CAFE24_REDIRECT_URI"]})
    save_tokens(data)


def refresh(env, quiet=False):
    """리프레시 토큰으로 새 토큰을 받는다. 리프레시 토큰도 새로 바뀌어서 2주가 다시 시작된다."""
    require(env, "CAFE24_MALL_ID", "CAFE24_CLIENT_ID", "CAFE24_CLIENT_SECRET", "CAFE24_REFRESH_TOKEN")
    data = request_token(env, {"grant_type": "refresh_token", "refresh_token": env["CAFE24_REFRESH_TOKEN"]})
    save_tokens(data, quiet=quiet)


if __name__ == "__main__":
    env = load_env()
    refresh(env) if sys.argv[1:] == ["refresh"] else authorize(env)
