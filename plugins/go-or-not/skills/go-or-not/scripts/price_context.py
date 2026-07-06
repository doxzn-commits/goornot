import argparse
import json
from pathlib import Path
from statistics import median


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(name):
    with (DATA_DIR / name).open(encoding="utf-8") as f:
        return json.load(f)


def krw(value):
    return f"{round(value):,}원"


def analyze(product_id):
    series_by_product = load_json("price_history.json")["series"]
    if product_id not in series_by_product:
        raise ValueError(f"없는 상품 ID입니다: {product_id}")
    series = series_by_product[product_id]
    if len(series) < 30:
        raise ValueError("가격 시계열은 최소 30일 이상이어야 합니다.")

    values = [item["price_krw"] for item in series]
    current = values[-1]
    percentile = round(sum(1 for value in values if value <= current) / len(values) * 100, 1)
    last30 = values[-30:]
    change_pct = round((last30[-1] - last30[0]) / last30[0] * 100, 1)
    if change_pct > 2:
        trend = "상승"
    elif change_pct < -2:
        trend = "하락"
    else:
        trend = "보합"

    return {
        "product": product_id,
        "date": series[-1]["date"],
        "current_price_krw": current,
        "percentile_180d": percentile,
        "min_krw": min(values),
        "max_krw": max(values),
        "median_krw": round(median(values)),
        "trend_30d": trend,
        "trend_30d_change_pct": change_pct,
        "sample_days": len(values),
    }


def text_output(result):
    return "\n".join(
        [
            f"상품: {result['product']}",
            f"기준일: {result['date']}",
            f"현재가: {krw(result['current_price_krw'])}",
            f"180일 백분위: {result['percentile_180d']}백분위",
            f"180일 최저/중앙/최고: {krw(result['min_krw'])} / {krw(result['median_krw'])} / {krw(result['max_krw'])}",
            f"최근 30일 추세: {result['trend_30d']} ({result['trend_30d_change_pct']}%)",
            "해석: 과거 샘플 안에서 현재 가격의 위치만 보여줍니다. 구매 권유나 예측은 포함하지 않습니다.",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description="180일 가격 시계열에서 현재가의 맥락을 계산합니다.")
    parser.add_argument("--product", required=True, help="data/products.json의 상품 ID")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = parser.parse_args()

    try:
        result = analyze(args.product)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(text_output(result))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
