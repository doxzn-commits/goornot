import argparse
import calendar
import json
from datetime import date, timedelta
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_holidays():
    with (DATA_DIR / "kr_holidays_2026.json").open(encoding="utf-8") as f:
        return {h["date"]: h["name"] for h in json.load(f)["holidays"]}


def parse_start(value):
    try:
        if len(value) == 7:
            year, month = map(int, value.split("-"))
            last = calendar.monthrange(year, month)[1]
            return [date(year, month, day) for day in range(1, last + 1)]
        if len(value) == 10:
            start = date.fromisoformat(value)
            return [start + timedelta(days=i) for i in range(31)]
    except ValueError as exc:
        raise ValueError("--start는 YYYY-MM 또는 YYYY-MM-DD 형식이어야 합니다.") from exc
    raise ValueError("--start는 YYYY-MM 또는 YYYY-MM-DD 형식이어야 합니다.")


def is_leave_day(day, holidays):
    return day.weekday() < 5 and day.isoformat() not in holidays


def simulate(start_value, nights):
    if nights < 1:
        raise ValueError("--nights는 1 이상이어야 합니다.")
    holidays = load_holidays()
    options = []
    for depart in parse_start(start_value):
        return_date = depart + timedelta(days=nights)
        if depart.year != 2026 or return_date.year != 2026:
            continue
        days = [depart + timedelta(days=i) for i in range(nights + 1)]
        leave_days = sum(1 for day in days if is_leave_day(day, holidays))
        holiday_names = [holidays[day.isoformat()] for day in days if day.isoformat() in holidays]
        options.append(
            {
                "depart_date": depart.isoformat(),
                "return_date": return_date.isoformat(),
                "leave_days": leave_days,
                "total_days": nights + 1,
                "matched_holidays": holiday_names,
            }
        )
    if not options:
        raise ValueError("2026년 안에서 계산 가능한 출발일이 없습니다.")
    return sorted(options, key=lambda x: (x["leave_days"], x["depart_date"]))[:3]


def text_output(options):
    lines = ["연차 최적 조합 상위 3개:"]
    for item in options:
        holidays = ", ".join(item["matched_holidays"]) or "해당 없음"
        lines.append(
            f"- 출발일 {item['depart_date']}, 귀국일 {item['return_date']}, "
            f"필요 연차 {item['leave_days']}개, 총 휴일 {item['total_days']}일, 공휴일: {holidays}"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="공휴일과 주말을 반영해 필요한 연차 수를 계산합니다.")
    parser.add_argument("--start", required=True, help="기준월 YYYY-MM 또는 기준일 YYYY-MM-DD")
    parser.add_argument("--nights", required=True, type=int, help="박수")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = parser.parse_args()

    try:
        options = simulate(args.start, args.nights)
        if args.json:
            print(json.dumps(options, ensure_ascii=False, indent=2))
        else:
            print(text_output(options))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
