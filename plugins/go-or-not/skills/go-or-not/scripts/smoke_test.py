from argparse import Namespace

from companion_card import build_card
from cost_calculator import calculate
from funnel_simulator import simulate
from leave_simulator import simulate as simulate_leave
from price_context import analyze
from trip_combo_model import build_combinations, load_catalog, parse_budget


def main():
    cost = calculate("오사카", 3, 240000)
    assert cost["total_krw"] == 1166000

    leave = simulate_leave("2026-09", 3)
    assert leave[0]["depart_date"] == "2026-09-24"
    assert leave[0]["leave_days"] == 0

    price = analyze("paris-6n")
    assert price["current_price_krw"] == 828000
    assert price["trend_30d"] == "하락"

    combos = build_combinations(load_catalog(), parse_budget("30"), 1)
    assert combos
    assert combos[0]["total_krw"] <= 300000

    card = build_card("osaka-3n", "오늘 밤까지 같이 갈지 답줘.")
    assert card["total_krw"] == 1166000
    assert card["price_trend_30d"] == "하락"

    funnel = simulate(Namespace(
        visitors=10000,
        shown_rate=0.35,
        start_rate=0.35,
        go_rate=0.30,
        not_yet_rate=0.40,
        go_booking_rate=0.14,
        recall_met_rate=0.15,
        recall_booking_rate=0.07,
    ))
    assert round(funnel["baseline_rate"], 4) == 0.0309
    assert funnel["treatment_rate"] > funnel["baseline_rate"]

    print("smoke-test ok")


if __name__ == "__main__":
    main()
