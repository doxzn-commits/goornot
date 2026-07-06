# Go or Not

여행 상품 추천 이후, 예약 직전의 망설임 하나를 숫자로 확인하는 Codex 플러그인입니다.

## 해결하는 문제

마이리얼트립 인터뷰에서 드러난 문제는 추천과 예약 결정이 다르다는 점입니다. AI가 일정을 만들어도 사용자는 비용, 연차, 동행, 가격 타이밍을 다시 확인한 뒤 예약합니다.

Go or Not은 이 결심 단계를 Codex 안으로 가져옵니다. 여행 상품 정보를 입력하면 사용자의 가장 큰 브레이크 하나만 고르고, 동봉된 Python 스크립트가 계산한 숫자로 판단 재료를 보여줍니다.

LLM은 숫자를 만들지 않습니다. 질문, 스크립트 실행, 해석, 결심 기록만 담당합니다.

## 설치

이 저장소는 Codex repo marketplace 형식입니다. 현재 구조는 공식 Codex 문서의 repo marketplace 예시에 맞춰 `plugins/go-or-not`에 플러그인 본체를 두고 `.agents/plugins/marketplace.json`이 그 경로를 가리킵니다.

1. 이 폴더를 Codex 작업 폴더로 엽니다.
2. Codex 앱을 재시작합니다.
3. Plugins 화면에서 `Personal` marketplace의 `go-or-not`을 설치합니다.

## 사용 예시

아래 명령은 플러그인 스킬이 내부에서 실행하는 스크립트 예시입니다.

### 돈 브레이크

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/cost_calculator.py --product osaka-3n --budget 900000
```

```text
상품: osaka-3n
여정: 오사카 3박 4일
항목별 예상 비용:
- 항공: 240,000원
- 숙박: 420,000원
- 식비: 220,000원
- 교통: 60,000원
- 입장료: 120,000원
- 예비비(10%): 106,000원
총액: 1,166,000원
1일 환산: 291,500원
예산 900,000원 대비 초과: 266,000원
1박 줄이면 예상 총액: 902,000원 (절감 264,000원)
```

### 연차 브레이크

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/leave_simulator.py --start 2026-09 --nights 3
```

```text
연차 최적 조합 상위 3개:
- 출발일 2026-09-24, 귀국일 2026-09-27, 필요 연차 0개, 총 휴일 4일, 공휴일: 추석 연휴, 추석, 추석 연휴
- 출발일 2026-09-23, 귀국일 2026-09-26, 필요 연차 1개, 총 휴일 4일, 공휴일: 추석 연휴, 추석, 추석 연휴
- 출발일 2026-09-25, 귀국일 2026-09-28, 필요 연차 1개, 총 휴일 4일, 공휴일: 추석, 추석 연휴
```

### 타이밍 브레이크

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/price_context.py --product paris-6n
```

```text
상품: paris-6n
기준일: 2026-07-06
현재가: 828,000원
180일 백분위: 23.3백분위
180일 최저/중앙/최고: 754,000원 / 931,500원 / 1,047,000원
최근 30일 추세: 하락 (-15.3%)
해석: 과거 샘플 안에서 현재 가격의 위치만 보여줍니다. 구매 권유나 예측은 포함하지 않습니다.
```

### 결심 기록

```powershell
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py add --product osaka-3n --decision not_yet --reason "항공권 예산 초과" --recall_condition "항공권 19만원 이하"
python plugins/go-or-not/skills/go-or-not/scripts/decision_log.py list
```

```text
결심 데이터를 저장했습니다.
created_at | product | decision | reason | recall_condition
-----------------------------------------------------------
2026-07-06T08:33:22.620803+00:00 | osaka-3n | not_yet | 항공권 예산 초과 | 항공권 19만원 이하
```

## 아키텍처

- Codex Skill: 브레이크 진단, 질문, 실행 순서, 금지 규칙 담당
- Python scripts: 비용, 연차, 가격 백분위, 결심 로그 계산 담당
- Data files: 샘플 상품, 도시 비용, 공휴일, 합성 가격 시계열

## 한계와 확장

샘플 데이터는 제출용 추정치입니다. 실서비스에서는 마이리얼트립 상품 DB, 실제 항공/숙박/현지 비용, 럭키글라이드 가격 시계열로 교체해야 합니다. `kr_holidays_2026.json`은 임의 대체공휴일을 넣지 않은 샘플이므로 최종 제출 전 공식 공휴일 데이터를 교차 확인해야 합니다.
