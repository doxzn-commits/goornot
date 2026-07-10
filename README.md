# Go or Not

떠나고 싶은 마음이 예약까지 가도록, 마지막 현실 브레이크 하나만 치우는 마이리얼트립 Last-Mile Booking Assistant입니다.

## 제품 관점

여행은 처음부터 이성적인 구매가 아닙니다. 사용자는 이미 가고 싶고, 보고 싶고, 떠나고 싶습니다. 문제는 추천이 부족해서가 아니라 예약 버튼 앞에서 현실 조건이 끼어드는 순간입니다.

```text
가고 싶다
→ 근데 총비용 얼마지?
→ 근데 연차 되나?
→ 근데 친구가 갈까?
→ 근데 지금 사도 되나?
→ 검색 탭 열림
→ 이탈
```

Go or Not은 여행지를 새로 추천하지 않습니다. 상품 상세, 찜, 장바구니처럼 이미 마음이 생긴 지점에서 돈, 연차, 동행, 타이밍 중 하나만 확인합니다.

```text
떠나고 싶은 마음은 충분해 보여요.
예약을 막는 게 하나 있다면 뭐예요?

1 돈  2 연차  3 동행  4 타이밍

답장 예시: 1 90
```

Codex 플러그인은 대화 안에서 쓰이므로 사용자가 길게 말하게 만들면 바로 약해집니다. 그래서 Go or Not의 기본 UX는 숫자 입력입니다.

```text
$go-or-not osaka-3n
→ 1 돈  2 연차  3 동행  4 타이밍

1 90
→ 예산 90만원 기준 총비용 확인

2 항공권 19만원 이하
→ Not-yet 조건 저장
```

상품을 고르기 전이라면 예산/연차로 가능한 조합을 먼저 보여줍니다.

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/trip_combo_model.py --budget 30 --leave-days 1
```

이 모델은 크롤러가 아닙니다. 마이리얼트립 공개 홈에서 확인한 투어·티켓 가격 일부를 seed로 쓰고, 항공/숙박은 공식 DB/API가 연결되기 전 데모 입력값으로 둡니다.

## KPI 가설

핵심 KPI는 예약률 증대입니다.

```text
상품 상세 이탈 감소
→ 예약 직전 불안 해소
→ Go 선택률 증가
→ 예약 버튼 클릭률 증가
→ 예약률 증가
```

Not-yet도 이탈이 아니라 전환 자산입니다.

```text
그냥 이탈: 왜 안 샀는지 모름
Go or Not의 Not-yet: 안 산 이유와 다시 부를 조건 확보
```

예를 들어 "항공권 19만원 이하", "연차 1개 이하", "친구 2명 동의", "쿠폰 적용 후 100만원 이하" 같은 조건을 저장하면, 실서비스에서는 가격/쿠폰/재고/찜 이벤트에 맞춰 다시 부를 수 있습니다.

## KPI 시뮬레이션

실데이터가 없을 때는 합성 퍼널로 예약률 uplift 가설을 흔들어볼 수 있습니다.

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/funnel_simulator.py
```

기본 가정에서는 10,000명 기준 기존 예약 309건에서 Go or Not 적용 후 505건으로 나옵니다. 보수적으로 보면 숫자는 훨씬 작아집니다.

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/funnel_simulator.py --shown-rate 0.35 --start-rate 0.35 --go-rate 0.30 --not-yet-rate 0.40 --go-booking-rate 0.14 --recall-met-rate 0.15 --recall-booking-rate 0.07
```

이 보수 시나리오는 기존 예약 309건에서 328건입니다. 즉 심사에서 말할 숫자는 "예약률이 무조건 크게 오른다"가 아니라 "상품 상세/찜/공유 링크 같은 하단 퍼널에서 최소 uplift가 나는지 A/B 테스트로 검증한다"가 맞습니다.

## 데모 목업

상품 상세에 붙는 장면은 여기서 바로 볼 수 있습니다.

[상품 상세 Decision Layer 목업](demo/product_detail_layer.html)

Codex 플러그인의 텍스트 응답이 클릭형 여행 경로처럼 진행되는 참고 화면입니다.

[플러그인 텍스트 시뮬레이터](demo/plugin_text_simulator.html)

제품 기획서는 여기서 볼 수 있습니다.

[Go or Not 제품 기획서](docs/product_plan.md)

발표용 케이스는 여기서 볼 수 있습니다.

[Go or Not 데모 케이스](docs/demo_cases.md)

이 목업은 실제 마이리얼트립 화면 구현이 아니라 심사용 제품 장면입니다. 핵심은 "챗봇이 질문에 답한다"가 아니라 "예약 버튼 직전의 마지막 브레이크를 처리한다"는 흐름입니다.

## 설치

이 저장소는 Codex repo marketplace 형식입니다. `plugins/go-or-not`에 플러그인 본체가 있고 `.agents/plugins/marketplace.json`이 그 경로를 가리킵니다.

1. 이 폴더를 Codex 작업 폴더로 엽니다.
2. Codex 앱을 재시작합니다.
3. Plugins 화면에서 `Personal` marketplace의 `go-or-not`을 설치합니다.

## 검증

공개 전에는 루트 폴더에서 smoke test를 한 번 돌립니다.

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/smoke_test.py
```

## 데모 명령

## 대화형 숫자 UX

심사용으로 보여줄 기본 대화는 아래처럼 짧게 가져갑니다.

```text
사용자: $go-or-not osaka-3n
Go or Not: 1 돈  2 연차  3 동행  4 타이밍
사용자: 1 90
Go or Not: 총액 1,166,000원. 예산보다 266,000원 높고, 1박 줄이면 902,000원입니다.
Go or Not: 1 Go  2 Not-yet 조건 저장
사용자: 2 항공권 19만원 이하
Go or Not: 조건 저장. 조건 충족 시 재노출: 항공권 19만원 이하
```

### 돈: 예약 전 진짜 총비용

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/cost_calculator.py --product osaka-3n --budget 900000
```

```text
총액: 1,166,000원
예산 900,000원 대비 초과: 266,000원
1박 줄이면 예상 총액: 902,000원 (절감 264,000원)
```

### 연차: 갈 수 있는 날짜

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/leave_simulator.py --start 2026-09 --nights 3
```

```text
출발일 2026-09-24, 귀국일 2026-09-27, 필요 연차 0개, 총 휴일 4일
```

### 동행: 친구에게 보내는 결정 카드

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/companion_card.py --product osaka-3n --ask "오늘 밤까지 같이 갈지 답줘."
```

```text
[동행 결정 카드]
오사카 3박 4일 같이 갈지 봐줘.
- 출발일: 2026-09-24
- 예상 총비용: 1,166,000원 / 1일 291,500원
- 현재 가격 위치: 180일 기준 19.4백분위, 최근 30일 하락
- 답해줄 것: 오늘 밤까지 같이 갈지 답줘.
```

### 타이밍: 지금 가격의 위치

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/price_context.py --product paris-6n
```

```text
현재가: 828,000원
180일 백분위: 23.3백분위
최근 30일 추세: 하락 (-15.3%)
```

### Not-yet: 다음 전환 조건 저장

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py add --product osaka-3n --decision not_yet --reason "항공권 예산 초과" --recall_condition "항공권 19만원 이하"
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py list
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py stats
```

```text
Not-yet은 이탈 로그가 아니라 다시 부를 조건입니다.
항공권 19만원 이하 | 조건 충족 시 재노출: 항공권 19만원 이하
```

## 실서비스 확장

- 상품/옵션/쿠폰/포인트: 마이리얼트립 상품 DB와 결제 조건으로 교체
- 가격 히스토리: 럭키글라이드 또는 실제 가격 이벤트 데이터로 교체
- Not-yet 재소환: 가격 조건, 연차 조건, 동행 응답 조건에 맞춰 푸시/이메일/찜 목록 재노출
- 성과 지표: 상품 상세에서 Go/Not-yet 이후 예약 전환율, 재방문율, 조건 충족 후 전환율 측정

## 현재 한계

현재는 Codex 플러그인 MVP입니다. 실제 예약률 KPI를 검증하려면 마이리얼트립 상품 상세/찜/장바구니 이벤트와 연결하고, 실제 상품 가격/쿠폰/포인트/가격 히스토리를 써야 합니다.

## 공개 저장소 주의

이 저장소에는 API 키나 개인정보가 필요 없습니다. 공개 시에도 `.go-or-not/`, `.env*`, `__pycache__/`, `*.pyc`, 실행 로그는 커밋하지 않습니다.
