# Go or Not 3분 데모 시나리오

## 1. 설치 확인

Codex 앱의 Plugins 화면에서 marketplace `Personal`의 `go-or-not`을 설치한다. 플러그인 본체는 `plugins/go-or-not`에 있다.

## 2. 돈 브레이크

사용자:

```text
$go-or-not osaka-3n 상품이 예산 90만원 안에 가능한지 봐줘.
```

Codex:

```text
python scripts/cost_calculator.py --product osaka-3n --budget 900000
```

결과에서 총액, 1일 환산, 예산 초과분, 1박 축소 시 절감액을 보여준다. 구매를 권하지 않고 Go/Not-yet 선택만 묻는다.

## 3. 연차 브레이크

사용자:

```text
2026년 9월에 3박 여행이면 연차를 얼마나 써야 해?
```

Codex:

```text
python scripts/leave_simulator.py --start 2026-09 --nights 3
```

연차가 가장 적게 드는 출발일 상위 3개를 보여준다.

## 4. 타이밍 브레이크

사용자:

```text
paris-6n 현재 가격이 과거 대비 어느 정도야?
```

Codex:

```text
python scripts/price_context.py --product paris-6n
```

180일 백분위, 최저/중앙/최고, 최근 30일 추세만 보여준다. 예측이나 구매 권유는 하지 않는다.

## 5. Not-yet 저장

사용자:

```text
Not-yet. 항공권이 19만원 이하가 되면 다시 볼래.
```

Codex:

```text
python scripts/decision_log.py add --product osaka-3n --decision not_yet --reason "항공권 예산 초과" --recall_condition "항공권 19만원 이하"
python scripts/decision_log.py list
```

결심 데이터가 저장되고 다시 조회된다.
