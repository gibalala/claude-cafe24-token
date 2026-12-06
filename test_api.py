"""연결 확인: 상품 1개만 조회해서 결과 요약만 보여준다. 토큰은 필요하면 알아서 갱신된다."""
from cafe24_client import api

products = api("GET", "/products?limit=1").get("products", [])
print("연결 성공!")
if products:
    p = products[0]
    print(f"  첫 상품 : {p.get('product_name')} / {p.get('price')}원 (상품번호 {p.get('product_no')})")
else:
    print("  등록된 상품이 아직 없어요.")
