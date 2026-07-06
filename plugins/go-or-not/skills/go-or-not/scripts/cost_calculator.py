import argparse
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(name):
    with (DATA_DIR / name).open(encoding="utf-8") as f:
        return json.load(f)


def krw(value):
    return f"{round(value):,}원"


def product_map():
    return {p["id"]: p for p in load_json("products.json")["products"]}


def calculate(destination, nights, flight_price_krw):
    if nights < 1:
        raise ValueError("--nights는 1 이상이어야 합니다.")
    if flight_price_krw < 0:
        raise ValueError("--flight는 0 이상이어야 합니다.")

    city_costs = load_json("city_costs.json")["cities"]
    if destination not in city_costs:
        choices = ", ".join(city_costs)
        raise ValueError(f"지원하지 않는 목적지입니다: {destination}. 가능: {choices}")

    days = nights + 1
    cost = city_costs[destination]
    items = {
        "항공": flight_price_krw,
        "숙박": cost["nightly_lodging_krw"] * nights,
        "식비": cost["daily_food_krw"] * days,
        "교통": cost["daily_transport_krw"] * days,
        "입장료": cost["daily_admission_krw"] * days,
    }
    subtotal = sum(items.values())
    buffer = round(subtotal * 0.1)
    total = subtotal + buffer
    items["예비비(10%)"] = buffer
    return {
        "destination": destination,
        "nights": nights,
        "days": days,
        "items": items,
        "total_krw": total,
        "per_day_krw": round(total / days),
    }


def resolve_trip(args):
    if args.product:
        products = product_map()
        if args.product not in products:
            raise ValueError(f"없는 상품 ID입니다: {args.product}")
        product = products[args.product]
        return product["id"], product["destination"], product["nights"], product["flight_price_krw"]

    missing = [name for name in ("dest", "nights", "flight") if getattr(args, name) is None]
    if missing:
        raise ValueError("--product 또는 --dest/--nights/--flight를 입력하세요.")
    return "custom", args.dest, args.nights, args.flight


def text_output(result, product_id, budget=None):
    lines = [
        f"상품: {product_id}",
        f"여정: {result['destination']} {result['nights']}박 {result['days']}일",
        "항목별 예상 비용:",
    ]
    lines += [f"- {name}: {krw(value)}" for name, value in result["items"].items()]
    lines += [
        f"총액: {krw(result['total_krw'])}",
        f"1일 환산: {krw(result['per_day_krw'])}",
    ]
    if budget is not None:
        diff = result["total_krw"] - budget
        if diff <= 0:
            lines.append(f"예산 {krw(budget)} 안에 들어옵니다.")
        else:
            lines.append(f"예산 {krw(budget)} 대비 초과: {krw(diff)}")
            if result["nights"] > 1:
                shorter = calculate(result["destination"], result["nights"] - 1, result["items"]["항공"])
                saving = result["total_krw"] - shorter["total_krw"]
                lines.append(f"1박 줄이면 예상 총액: {krw(shorter['total_krw'])} (절감 {krw(saving)})")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="여행 총비용을 계산합니다.")
    parser.add_argument("--product", help="data/products.json의 상품 ID")
    parser.add_argument("--dest", help="목적지 이름")
    parser.add_argument("--nights", type=int, help="박수")
    parser.add_argument("--flight", type=int, help="항공권 가격(KRW)")
    parser.add_argument("--budget", type=int, help="예산(KRW)")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = parser.parse_args()

    try:
        product_id, destination, nights, flight = resolve_trip(args)
        result = calculate(destination, nights, flight)
        if args.budget is not None:
            result["budget_krw"] = args.budget
            result["budget_delta_krw"] = result["total_krw"] - args.budget
        if args.json:
            print(json.dumps({"product": product_id, **result}, ensure_ascii=False, indent=2))
        else:
            print(text_output(result, product_id, args.budget))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
