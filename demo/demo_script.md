# Go or Not 3분 데모 시나리오

## 데모 한 문장

Go or Not은 여행지를 추천하는 AI가 아니라, 이미 떠나고 싶은 사용자가 예약 직전 현실 조건 때문에 이탈하지 않도록 마지막 브레이크 하나를 치우는 전환 플러그인이다.

## 0:00 - 여행은 이미 시작됐다

심사위원에게 이렇게 시작한다.

```text
사용자는 이미 오사카 3박4일 상품 상세까지 왔습니다.
떠나고 싶은 마음은 생겼습니다.
문제는 추천이 아니라 예약 버튼 앞의 현실 브레이크입니다.
```

목업을 연다.

```text
demo/product_detail_layer.html
```

## 0:30 - Last-Mile Booking Assistant

화면의 Decision Layer를 보여준다.

```text
떠나고 싶은 마음은 충분해 보여요.
예약을 막는 게 하나 있다면 뭐예요?

1 돈  2 연차  3 동행  4 타이밍

답장 예시: 1 90
```

강조할 말:

```text
체크리스트 10개를 펼치지 않습니다.
브레이크 하나만 치웁니다.
Codex 안에서는 타이핑을 줄여야 하므로 숫자로 답하게 합니다.
```

## 1:00 - 돈 브레이크 해체

사용자:

```text
1 90
```

실행:

```text
python plugins/go-or-not/skills/go-or-not/scripts/cost_calculator.py --product osaka-3n --budget 900000
```

보여줄 메시지:

```text
총액은 1,166,000원이고 예산보다 266,000원 높습니다.
1박 줄이면 902,000원까지 내려갑니다.
Go를 권하지 않고, 예약 판단을 막는 현실 조건만 보여줍니다.
```

## 1:35 - 동행 카드

사용자:

```text
3 오늘 밤까지 같이 갈지 답줘.
```

실행:

```text
python plugins/go-or-not/skills/go-or-not/scripts/companion_card.py --product osaka-3n --ask "오늘 밤까지 같이 갈지 답줘."
```

보여줄 메시지:

```text
[동행 결정 카드]
오사카 3박 4일 같이 갈지 봐줘.
- 출발일: 2026-09-24
- 예상 총비용: 1,166,000원 / 1일 291,500원
- 현재 가격 위치: 180일 기준 19.4백분위, 최근 30일 하락
- 답해줄 것: 오늘 밤까지 같이 갈지 답줘.
```

## 2:05 - Not-yet을 전환 자산으로 저장

사용자:

```text
2 항공권 19만원 이하
```

실행:

```text
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py add --product osaka-3n --decision not_yet --reason "항공권 예산 초과" --recall_condition "항공권 19만원 이하"
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py list
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py stats
```

보여줄 메시지:

```text
그냥 이탈하면 이유를 모릅니다.
Go or Not은 Not-yet 이유와 재소환 조건을 남깁니다.
조건 충족 시 재노출: 항공권 19만원 이하
```

## 2:45 - KPI 연결

마무리:

```text
Go or Not의 KPI는 추천 만족도가 아니라 예약률입니다.
상품 상세 이탈 감소, Go 선택률, 예약 버튼 클릭률, Not-yet 조건 충족 후 재방문 예약률을 봅니다.

여행 욕구를 더 이성적으로 만들지 않습니다.
이미 생긴 여행 욕구가 현실 브레이크 때문에 죽지 않게 합니다.
```
