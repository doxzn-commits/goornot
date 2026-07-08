import argparse
import json

from cost_calculator import calculate, krw, product_map
from price_context import analyze


def build_card(product_id, ask):
    products = product_map()
    if product_id not in products:
        raise ValueError(f"없는 상품 ID입니다: {product_id}")
    product = products[product_id]
    cost = calculate(product["destination"], product["nights"], product["flight_price_krw"])
    price = analyze(product_id)
    return {
        "product": product_id,
        "destination": product["destination"],
        "nights": product["nights"],
        "days": product["nights"] + 1,
        "depart_date": product["depart_date"],
        "total_krw": cost["total_krw"],
        "per_day_krw": cost["per_day_krw"],
        "price_percentile_180d": price["percentile_180d"],
        "price_trend_30d": price["trend_30d"],
        "ask": ask,
    }


def text_output(card):
    return "\n".join(
        [
            "[동행 결정 카드]",
            f"{card['destination']} {card['nights']}박 {card['days']}일 같이 갈지 봐줘.",
            f"- 출발일: {card['depart_date']}",
            f"- 예상 총비용: {krw(card['total_krw'])} / 1일 {krw(card['per_day_krw'])}",
            f"- 현재 가격 위치: 180일 기준 {card['price_percentile_180d']}백분위, 최근 30일 {card['price_trend_30d']}",
            f"- 답해줄 것: {card['ask']}",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description="동행자에게 보낼 짧은 결정 카드를 만듭니다.")
    parser.add_argument("--product", required=True, help="data/products.json의 상품 ID")
    parser.add_argument("--ask", default="이번 주 안에 같이 갈지 알려줘.", help="동행자에게 요청할 결정")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = parser.parse_args()

    try:
        card = build_card(args.product, args.ask)
        print(json.dumps(card, ensure_ascii=False, indent=2) if args.json else text_output(card))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
