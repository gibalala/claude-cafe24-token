# 클로드한테 토큰 키트 만들어 달라고 할 때 쓰는 요청문

아래 내용을 Claude Code에 그대로 붙여넣으세요.

```
카페24 토큰받기 스크립트 만들어 줘.
- 쇼핑몰 아이디, Client ID, Secret, Redirect URI는 .env 파일에서 읽기
- 실행하면 카페24 허용 화면을 브라우저로 열어 주고,
  허용 후 넘어간 주소를 붙여넣으면 토큰으로 바꿔서 .env에 저장
- 허용 주소는 https://{쇼핑몰아이디}.cafe24api.com/api/v2/oauth/authorize 형식 (카페24 공식 OAuth 가이드 기준)
- 토큰 값은 화면에 보여 주지 말기
- API 쓸 때 토큰이 끝나가면 리프레시 토큰으로 알아서 갱신하기
- 연결 됐는지 상품 1개 조회해서 확인하는 것도 만들기
- 나는 개발자가 아니라서 더블클릭으로 실행할 수 있게 만들어 줘
- .env 는 깃허브에 안 올라가게 .gitignore 에 넣어 줘
```

참고 : [카페24 OAuth 2.0 인증 가이드](https://apidocs.cafe24.com/docs/guide/oauth2-authentication)
