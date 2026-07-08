import argparse
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_catalog():
    with (DATA_DIR / "trip_catalog.json").open(encoding="utf-8") as f:
        return json.load(f)


def krw(value):
    return f"{round(value):,}원"


def parse_budget(value):
    budget = int(value)
    return budget * 10000 if budget < 10000 else budget


def cheapest_transport(items, destination):
    transports = [
        item for item in items
        if item["destination"] == destination and item["kind"] == "transport"
    ]
    return min(transports, key=lambda item: item["price_krw"]) if transports else None


def build_combinations(catalog, budget, leave_days, destination=None):
    combos = []
    for template in catalog["templates"]:
        if destination and template["destination"] != destination:
            continue
        if template["leave_days_required"] > leave_days:
            continue

        transport = cheapest_transport(catalog["items"], template["destination"])
        activities = [
            item for item in catalog["items"]
            if item["destination"] == template["destination"] and item["kind"] != "transport"
        ]

        for activity in activities:
            lodging = template["lodging_per_night_krw"] * template["nights"]
            parts = {
                "항공": template["flight_krw"],
                "숙박": lodging,
                "교통패스": transport["price_krw"] if transport else 0,
                "투어/티켓": activity["price_krw"],
            }
            subtotal = sum(parts.values())
            buffer = round(subtotal * 0.1)
            total = subtotal + buffer
            combos.append({
                "destination": template["destination"],
                "template_id": template["id"],
                "nights": template["nights"],
                "days": template["days"],
                "leave_days_required": template["leave_days_required"],
                "activity": activity["title"],
                "transport": transport["title"] if transport else "없음",
                "parts": parts,
                "buffer_krw": buffer,
                "total_krw": total,
                "margin_krw": budget - total,
                "source": activity["source_url"],
            })

    return sorted(combos, key=lambda combo: (combo["total_krw"] > budget, combo["total_krw"]))


def text_output(combos, budget, limit):
    lines = [
        f"입력: 예산 {krw(budget)}",
        "항공/숙박은 공식 DB 연결 전 데모 입력값이고, 투어/티켓은 마이리얼트립 공개 홈 상품가 seed입니다.",
        "",
    ]
    if not combos:
        return "\n".join(lines + ["조건에 맞는 조합을 만들 수 없어요."])

    shown = combos[:limit]
    if not any(combo["margin_krw"] >= 0 for combo in shown):
        lines.append("예산 안 조합은 없어서 가장 가까운 초과 조합을 보여줄게요.")
    else:
        lines.append(f"예산 안 후보 {sum(1 for combo in combos if combo['margin_krw'] >= 0)}개를 찾았어요.")

    for index, combo in enumerate(shown, 1):
        status = f"여유 {krw(combo['margin_krw'])}" if combo["margin_krw"] >= 0 else f"초과 {krw(-combo['margin_krw'])}"
        lines += [
            "",
            f"{index}. {combo['destination']} {combo['nights']}박 {combo['days']}일 + {combo['activity']}",
            f"   총액 {krw(combo['total_krw'])} ({status})",
            f"   항공 {krw(combo['parts']['항공'])} / 숙박 {krw(combo['parts']['숙박'])} / 교통 {krw(combo['parts']['교통패스'])} / 투어·티켓 {krw(combo['parts']['투어/티켓'])} / 예비비 {krw(combo['buffer_krw'])}",
        ]

    lines += ["", "다음: 1 이 조합으로 Go  2 조건 저장  3 후보 더 보기"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="예산/연차 기준 여행 조합 후보를 만듭니다.")
    parser.add_argument("--budget", required=True, help="예산. 30처럼 입력하면 30만원으로 해석")
    parser.add_argument("--leave-days", type=int, default=1, help="사용 가능한 연차 수")
    parser.add_argument("--destination", help="목적지 필터")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    budget = parse_budget(args.budget)
    combos = build_combinations(load_catalog(), budget, args.leave_days, args.destination)
    if args.json:
        print(json.dumps({"budget_krw": budget, "combinations": combos[:args.limit]}, ensure_ascii=False, indent=2))
    else:
        print(text_output(combos, budget, args.limit))


if __name__ == "__main__":
    main()
