import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


LOG_PATH = Path.home() / ".go-or-not" / "decisions.jsonl"


def read_entries():
    if not LOG_PATH.exists():
        return []
    with LOG_PATH.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def add_entry(args):
    if args.decision == "not_yet" and not args.recall_condition:
        raise ValueError("not_yet 결정에는 --recall_condition이 필요합니다.")
    entry = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "product": args.product,
        "decision": args.decision,
        "reason": args.reason,
        "recall_condition": args.recall_condition or "",
    }
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def table(entries):
    if not entries:
        return "저장된 결심 데이터가 없습니다."
    header = "created_at | product | decision | reason | recall_condition | next_action"
    lines = [
        "Not-yet은 이탈 로그가 아니라 다시 부를 조건입니다.",
        header,
    ]
    lines.append("-" * len(header))
    for entry in entries:
        condition = entry.get("recall_condition", "")
        lines.append(
            " | ".join(
                [
                    entry["created_at"],
                    entry["product"],
                    entry["decision"],
                    entry["reason"],
                    condition,
                    f"조건 충족 시 재노출: {condition}" if condition else "",
                ]
            )
        )
    return "\n".join(lines)


def stats(entries):
    not_yet = [entry for entry in entries if entry["decision"] == "not_yet"]
    reasons = Counter(entry["reason"] for entry in not_yet)
    return {
        "total_decisions": len(entries),
        "not_yet_count": len(not_yet),
        "reason_counts": [{"reason": reason, "count": count} for reason, count in reasons.most_common()],
    }


def main():
    parser = argparse.ArgumentParser(description="Go/Not-yet 결심 데이터를 저장하고 조회합니다.")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="결심 데이터 저장")
    add.add_argument("--product", required=True)
    add.add_argument("--decision", choices=["go", "not_yet"], required=True)
    add.add_argument("--reason", required=True)
    add.add_argument("--recall_condition")
    add.add_argument("--json", action="store_true")

    listing = sub.add_parser("list", help="결심 데이터 조회")
    listing.add_argument("--json", action="store_true")

    stat = sub.add_parser("stats", help="포기 이유별 집계")
    stat.add_argument("--json", action="store_true")

    args = parser.parse_args()
    try:
        if args.command == "add":
            entry = add_entry(args)
            print(json.dumps(entry, ensure_ascii=False, indent=2) if args.json else "결심 데이터를 저장했습니다.")
        elif args.command == "list":
            entries = read_entries()
            print(json.dumps(entries, ensure_ascii=False, indent=2) if args.json else table(entries))
        elif args.command == "stats":
            result = stats(read_entries())
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            elif result["not_yet_count"]:
                lines = [
                    f"전체 결심: {result['total_decisions']}건",
                    f"재소환 가능한 Not-yet: {result['not_yet_count']}건",
                    "Not-yet 이유:",
                ]
                lines += [f"- {item['reason']}: {item['count']}건" for item in result["reason_counts"]]
                print("\n".join(lines))
            else:
                print("집계할 Not-yet 데이터가 없습니다.")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
