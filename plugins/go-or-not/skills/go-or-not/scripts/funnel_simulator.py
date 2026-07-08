import argparse
import json


CHANNELS = [
    ("상품상세", 0.45, 0.032),
    ("찜목록", 0.23, 0.026),
    ("장바구니", 0.12, 0.055),
    ("특가푸시", 0.12, 0.021),
    ("공유링크", 0.08, 0.018),
]

BRAKES = [
    ("돈", 0.42),
    ("동행", 0.25),
    ("타이밍", 0.20),
    ("연차", 0.13),
]


def pct(value):
    return f"{value * 100:.2f}%"


def count(value):
    return int(round(value))


def signed_count(value):
    rounded = count(value)
    return f"+{rounded:,}" if rounded >= 0 else f"{rounded:,}"


def simulate(args):
    rows = []
    totals = {
        "visitors": 0,
        "baseline_bookings": 0.0,
        "shown": 0.0,
        "started": 0.0,
        "go": 0.0,
        "not_yet": 0.0,
        "direct_bookings": 0.0,
        "recall_met": 0.0,
        "recall_bookings": 0.0,
        "treatment_bookings": 0.0,
    }
    for name, share, baseline_rate in CHANNELS:
        visitors = args.visitors * share
        baseline_bookings = visitors * baseline_rate
        shown = visitors * args.shown_rate
        started = shown * args.start_rate
        go = started * args.go_rate
        not_yet = started * args.not_yet_rate
        direct_bookings = go * args.go_booking_rate
        recall_met = not_yet * args.recall_met_rate
        recall_bookings = recall_met * args.recall_booking_rate
        untouched_bookings = (visitors - started) * baseline_rate
        treatment_bookings = untouched_bookings + direct_bookings + recall_bookings
        row = {
            "channel": name,
            "visitors": visitors,
            "baseline_bookings": baseline_bookings,
            "shown": shown,
            "started": started,
            "go": go,
            "not_yet": not_yet,
            "treatment_bookings": treatment_bookings,
        }
        rows.append(row)
        for key in totals:
            if key == "visitors":
                totals[key] += visitors
            elif key in row:
                totals[key] += row[key]
        totals["direct_bookings"] += direct_bookings
        totals["recall_met"] += recall_met
        totals["recall_bookings"] += recall_bookings

    baseline_rate = totals["baseline_bookings"] / totals["visitors"]
    treatment_rate = totals["treatment_bookings"] / totals["visitors"]
    brake_counts = {name: totals["started"] * share for name, share in BRAKES}
    return {
        "assumptions": vars(args),
        "baseline_rate": baseline_rate,
        "treatment_rate": treatment_rate,
        "uplift_point": treatment_rate - baseline_rate,
        "uplift_percent": (treatment_rate / baseline_rate - 1) if baseline_rate else 0,
        "totals": totals,
        "channels": rows,
        "brakes": brake_counts,
        "events": {
            "decision_layer_shown": totals["shown"],
            "decision_started": totals["started"],
            "go_selected": totals["go"],
            "not_yet_saved": totals["not_yet"],
            "booking_completed_control": totals["baseline_bookings"],
            "booking_completed_treatment": totals["treatment_bookings"],
            "recall_condition_met": totals["recall_met"],
            "recall_booking_completed": totals["recall_bookings"],
            "companion_card_created": brake_counts["동행"],
        },
    }


def text_output(result):
    totals = result["totals"]
    lines = [
        "Go or Not 예약 전환 퍼널 시뮬레이션",
        "",
        f"대상 방문자: {count(totals['visitors']):,}명",
        f"기존 예상 예약: {count(totals['baseline_bookings']):,}건 ({pct(result['baseline_rate'])})",
        f"Go or Not 적용 예상 예약: {count(totals['treatment_bookings']):,}건 ({pct(result['treatment_rate'])})",
        f"예약률 uplift: +{result['uplift_point'] * 100:.2f}pp / +{result['uplift_percent'] * 100:.1f}%",
        "",
        "핵심 이벤트:",
    ]
    for name, value in result["events"].items():
        lines.append(f"- {name}: {count(value):,}")
    lines += ["", "브레이크 선택 예상:"]
    for name, value in result["brakes"].items():
        lines.append(f"- {name}: {count(value):,}")
    lines += ["", "채널별 예약 변화:"]
    for row in result["channels"]:
        before = row["baseline_bookings"]
        after = row["treatment_bookings"]
        lines.append(
            f"- {row['channel']}: {count(before):,}건 -> {count(after):,}건 "
            f"({signed_count(after - before)})"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Go or Not의 예약률 uplift를 합성 퍼널로 시뮬레이션합니다.")
    parser.add_argument("--visitors", type=int, default=10000)
    parser.add_argument("--shown-rate", type=float, default=0.60)
    parser.add_argument("--start-rate", type=float, default=0.50)
    parser.add_argument("--go-rate", type=float, default=0.38)
    parser.add_argument("--not-yet-rate", type=float, default=0.42)
    parser.add_argument("--go-booking-rate", type=float, default=0.22)
    parser.add_argument("--recall-met-rate", type=float, default=0.25)
    parser.add_argument("--recall-booking-rate", type=float, default=0.12)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = simulate(args)
    if args.self_test:
        assert result["totals"]["visitors"] == args.visitors
        assert result["treatment_rate"] > result["baseline_rate"]
        print("self-test ok")
        return
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else text_output(result))


if __name__ == "__main__":
    main()
