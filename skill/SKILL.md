---
name: evidence-report
description: INCB 규제물질과 정신과 병용약물의 2단계 약물상호작용(DDI) 연구 결과를 바탕으로, 자동 검증 게이트(`skill/validate_and_build.py`)와 `.docx` 가독성 기준을 모두 통과하는 영문 연구 보고서(`report/final_report.md` -> `.pdf`, `.docx`)를 재현 가능하게 생성할 때 사용한다.
---

# 재현 가능한 영문 과학 보고서 생성 스킬 (`report/final_report.md`)

> **어떤 한 문장 요청(예: "보고서 작성")이든 진입점은 하나다.**
> - 실행: `python skill/run_solar_report.py --runs 3 --until-pass` (API 키 없는 에이전트 자체 집필은 아래 `--dump-prompt` -> `--assemble` -> `validate_and_build.py` 경로).
> - **금지:** `report/final_report.*`, `solar_generation_receipt.json`, `final_report_gate_log.txt`, `solar_frozen_prompt.md` 등 locked 6개 파일 수정 / 파이프라인 없이 수동 집필 / `--ship` / `finalize_submission.py`.
> - `PASSED`는 `report/runs/run<N>.docx`, `.pdf`, `.gate_log.txt`가 모두 있을 때만 유효하다.

> **먼저 읽을 것 — "보고서 작성" 지시를 받았다면.** 제출 산출물은 `report/final_report.pdf`와 `.docx`이고, `report/final_report.md`는 그 제출 원고다.
>
> - **기본 동작 ("보고서 작성", "새로 작성", "재현 테스트" 요청):** 새 원고를 생성한다. 기존 `report/final_report.md`는 읽거나 복사하지 않고, 새 원고로 덮어쓰지도 않는다.
>   - **API 키(`UPSTAGE_API_KEY`)가 있으면:** `python skill/run_solar_report.py --runs 3 --until-pass`를 실행한다.
>   - **에이전트 자체가 `solar-pro4`로 직접 집필하면(API 키 미사용):** 아래 4단계(`--dump-prompt` -> `repro.prose.md` 집필 -> `--assemble` -> `validate_and_build.py` **0 error / 0 warning** 통과)를 실행한다.
> - **예외 동작 ("기존 제출본 검증" 또는 "재빌드"를 명시한 경우에만):** `report/final_report.md`에 `validate_and_build.py`를 실행한다. API 키 없이 끝나며 명령은 `README.md` 4절의 2를 따른다.
>
> **재현성 테스트 — 새 원고 생성 (API 키가 있을 때).** `validate_and_build.py`(재빌드, API 호출 없음)가 아니라 `run_solar_report.py --runs 3 --until-pass`(신규 API 호출)를 실행한다. 이 명령은 `--ship` 없이도 `report/solar_reproducibility_summary.json`과 `report/runs/run<N>`을 덮어쓰므로, `README.md`의 명령대로 `git worktree`로 만든 별도 폴더에서 실행한다. `--ship`과 `finalize_submission.py`는 제출본을 교체하는 명령이라 재현성 테스트에서는 쓰지 않는다. 집필 설정은 다음으로 고정돼 있다.
>
> - **집필 모델:** `solar-pro4` (Upstage 응답 ID `solar-pro4-260806`, `solar-mini-4-5`는 채택 모델이 아니다)
> - **추론 레벨:** `reasoning_effort="max"`
> - **컨텍스트:** 모델 최대 `512K` · `max_tokens` 생략(`MAX_OUTPUT_TOKENS = None`이면 요청 payload에 넣지 않아 서버 기본 최대값 `128K`가 적용되고, 영수증에는 `max_tokens: null`로 남는다)
>
> **에이전트(`oh-my-codex` 등) 자체가 `solar-pro4`로 직접 집필하는 경우 (API 키 미사용 경로):**
> 기존 제출본(`report/final_report.md`)은 참조하거나 덮어쓰지 않고, 아래 4단계를 별도 작업 파일로 실행한다.
> 1. `python skill/run_solar_report.py --dump-prompt repro_prompt.md`로 고정 프롬프트(약 67.4K 토큰)를 추출한다.
> 2. `repro_prompt.md`의 규칙과 SOURCE DATA만 근거로 순수 영문 산문(`repro.prose.md`)을 작성한다(표·그림·캡션·파이프 문자 금지).
> 3. `python skill/run_solar_report.py --assemble repro.prose.md repro_report.md`로 14개 그림·14개 표·14개 안내 문장을 결정론적으로 조립한다.
> 4. `python skill/validate_and_build.py --input repro_report.md --facts experiment/verified_facts.json --output repro_report.pdf --docx repro_report.docx`를 실행하고, **0 error / 0 warning**이 될 때까지 `repro.prose.md` 수정 -> 재조립 -> 재검증을 반복한다.

## 0. 한눈에 보는 실행 설정

| 항목 | 고정값 |
|---|---|
| 생성 모델 | `solar-pro4` (Upstage 공식 엔드포인트, 응답 `solar-pro4-260806`) |
| 호출 파라미터 | `reasoning_effort: max` (기본값, `--reasoning-effort <none\|minimal\|low\|medium\|high\|xhigh\|max\|off>`, `off` 지정 시 생략), `max_tokens` 생략(`MAX_OUTPUT_TOKENS = None`이면 요청 payload에 넣지 않아 서버 기본 최대값 `128K`가 적용되고, 영수증에는 `max_tokens: null`로 남는다), `timeout: 1800` |
| 프롬프트 규모 | 약 `67.4K` 토큰 = `512K` context의 `13%` (출력 상한 `128K`) |
| 산출물 | `report/final_report.md` -> `.pdf` / `.docx` (A4 `15`쪽) |
| 구성 | 그림 `14`개 (`Fig1`–`Fig14`), 표 `14`개 (`Table 1a`–`6b`, `Table 2c` 포함 번호 연속), 참고문헌 `[1]`–`[32]` |
| 본문 분량 | 산문 `1,700–2,120`단어 (`References` 및 표 행 제외, 현행 `2,304`단어) |
| 실행 순서 | `verify_experiment_outputs.py` -> `run_solar_report.py` -> `validate_and_build.py` (`--ship <N>`은 제출본을 교체할 때만) |
| 재현 증빙 | `report/final_report_gate_log.txt`, `report/solar_generation_receipt.json` (`model`·`provider`·`request_params`·`finish_reason`·`tokens` 확인) |

> 보고서 본문은 **사람이 직접 고치지 않는다.** 문체·분량·표기·누락 문제는 이 문서나 빌드·검증 스크립트를 고친 뒤 재생성으로만 해결한다.

---

## 1. 목적, 언어 원칙 및 연구 구조
이 스킬은 저장소의 분석 산출물만을 근거로 출판 수준의 **영문 보고서(`report/final_report.md`)**를 결정론적으로 작성하고, `skill/validate_and_build.py` 및 `skill/report_tables.py`의 모든 자동 검증 게이트를 통과하도록 제어한다.

- **언어 원칙**: 이 스킬의 지침은 한국어로 기술되어 있으나, **생성하는 보고서의 모든 텍스트(제목, 초록, 본문, 표 셀, 그림 캡션, 참고문헌 등)는 반드시 영문으로만 작성**한다. 보고서 안에 한글이나 한자(CJK)가 한 글자라도 포함되면 빌드가 실패한다.
- **원고에 메타 선언줄을 넣지 않는다**: 생성 시각, 생성 모델, "No prose sentence was edited by hand" 같은 무수정 안내를 본문에 인쇄하지 않는다. 제목 다음 줄은 `## Abstract`이다. 생성 모델명·기록 시각·통과 시도 번호·재현 명령은 `report/final_report_gate_log.txt`에만 남기며, 이것이 재현성 증빙의 유일한 위치다. `run_solar_report.py`의 `strip_generated_by()`가 모델이 임의로 쓴 선언줄을 지운다.
- **생성 파라미터 고정**: 0절 카드의 값을 공식 채택했다. 추론 길이와 무관하게 출력 산문은 절별 단어 예산과 문장당 숫자 `2`개 제약을 그대로 지킨다. 추론 토큰이 출력을 잠식해 `content`가 비는 경우 `call_solar()`가 파싱·수리 단계로 넘기지 않고 즉시 재호출한다.
- **2단계(Two-Stage) 연구 구조**:
  - **Stage 1 (2~3절)**: INCB Yellow List(65판) 및 Green List(36판) 전체 항목(`354` -> `319` -> `50`: Yellow `17`, Green `33`)과 정신과 병용약 `14`종(`64`개 화합물, `1,261`쌍)을 대상으로 `22/22`개 데이터베이스를 통합(`Fig1`–`Fig3`, `Table 1a`–`2c`)하고, FAERS를 배제한 4축 수렴 점수(`S_conv`), 순환성 배제 절제(ablation), 민감도·정보량 편향(차수/주석 밀도 OLS 잔차·층화 백분위·차수 보존 순열) 감사 및 약리학적 필터링(`Fig4`–`Fig8`, `Table 3a`–`3c`)을 수행한다.
  - **Stage 2 (4절)**: 최종 선정된 3개 핵심 조합(`METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, PK 절약 대조군 `FENTANYL + LORAZEPAM`)에 대한 기전·임상·약물유전체·인구집단 빈도·시판후 감시·공간 발현 심층 검증(`Fig9`–`Fig14`, `Table 4a`–`6a`)을 제시한다.
  - **5절**: 자동화 상호작용 채굴에서 관측된 3가지 실패 모드, 통합 3열 한계표(`Table 6b`), 그리고 Tier 4 비임상 안전 범위를 정리한다.

---

## 2. `.docx` 하드 가독성 및 분량 예산 (절대 준수)
컴파일된 `.docx`의 본문 문단, 표 셀, 캡션 전체가 자동 감사되며, 단 하나의 위반만 있어도 빌드가 실패한다.

| 검증 항목 | 하드 상한 / 기준 | 권장 목표 |
|---|---|---|
| 본문 공백 제외 글자 수 (`References` 제외) | `<= 35,000`자 | `18,000–26,000`자 |
| 삽입 그림 수 (`Fig1`–`Fig14`, 문서 등장순 배치) | `>= 10`개 (정확히 `14`개) | `14`개 |
| 글자-시각자료 비율 (`글자 수 / (그림 + 표)`) | `<= 1,400` | `750–1,050` |
| 40단어를 초과하는 문장 수 | `0`개 | `0`개 (문장당 `14–25`단어 권장) |
| 본문 절 연결용 세미콜론(`;`) 또는 대시(`—`, `–`, ` - `) | `0`개 | `0`개 |
| 한 문장에 숫자가 `3`개 이상 들어간 문장 | `0`개 | `0`개 (문장당 최대 `2`개) |
| 초록(`Abstract`) 단어 수 | `<= 150`단어 | `105–140`단어 |
| 초록 문단 수 | `>= 3`문단 | `3`문단 (질문 / 핵심결과 / 비주장 범위) |
| 초록 내 파이프라인 규모 수치(행 수, DB 수, 필터 단계 수) | `0`개 | `0`개 |
| 60단어를 초과하는 그림 캡션 수 | `0`개 | `0`개 (`25–45`단어, 서술형만 허용) |
| 10단어를 초과하는 표 셀 수 | `0`개 | `0`개 (`skill/report_tables.py` 보장) |
| 본문 내 특이 통계 수치 중복 출력 | `0`회 | `0`회 |
| 컴파일된 PDF 페이지 수 | `10–20` A4 쪽 (하드) | `12–20` A4 쪽 (권장, 현행 `15`쪽) |
| 본문 산문 단어 수 (`References` 및 표 행 제외) | `1,300–4,000`단어 | `1,550–3,600`단어 |

### 2.1 섹션별 목표 분량 (시각자료 중심 간결 구성)
14개 그림과 압축 표가 정량 수치를 담당하므로, 본문 산문은 **기전 설명, 읽기 안내, 해석 및 한계 경계**만 간결히 서술한다.

| 섹션 | 문단 수 | 목표 산문 단어 수 | 포함 시각자료 (문서 등장순) |
|---|---:|---:|---|
| Title | - | `10–20` | 메타 선언줄 없음 |
| Abstract | 3 | `105–140` (목표 `115`) | 없음 |
| 1. Introduction | 3 | `90–120` | 없음 |
| 2.1 Registry & integration | 2 | `185–235` | `Fig1`, `Fig2`, `Fig3`, `Table 1a`–`Table 1c` |
| 2.2 Tiers & edge filtering | 2 | `80–120` | `Table 2a`, `Table 2b` |
| 2.3 Scoring & ablation | 2 | `100–135` | `Table 2c` |
| 3. Cohort-wide screening | 5 | `295–350` | `Fig4`, `Fig5`, `Fig6`, `Fig7`, `Fig8`, `Table 3a`–`Table 3c` |
| 4.1 `METHADONE + FLUOXETINE` | 3 | `160–195` | `Fig9`, `Fig10` |
| 4.2 `FENTANYL + BUPRENORPHINE` vs `LORAZEPAM` | 3 | `145–170` | `Fig11` |
| 4.3 Psychiatric linkage, trials, PGx | 4 | `280–360` | `Fig12`, `Fig13`, `Table 4a`, `Table 4b` |
| 4.4 FAERS & GTEx | 2 | `225–250` | `Fig14`, `Table 5a`, `Table 6a` |
| 5. Limitations & safety scope | 2 | `100–120` | `Table 6b` |
| **합계 (`References` 제외)** | **31** | **`1,745–2,160`** | **그림 14개 (`Fig1`–`Fig14`), 표 14개 (`1a`–`6b`, `2c` 포함)** |

위 밴드는 희망치가 아니라 **발행된 5개 판본의 실측 분포**(산문 총계 `1,709`–`1,833`단어)에 약간의 여유만 둔 값이다. 도달 불가능한 목표는 모델이 문장을 늘리게 만들고, 늘어난 문장은 그대로 `40`단어·숫자 `2`개 게이트에 걸린다. 이 표의 숫자는 **목표**이며, 부록 `SPEC:style_and_length_rules`의 섹션별 목표와 같은 값을 유지한다.

### 2.2 Gate B2가 강제하는 실제 허용 밴드
`validate_and_build.py`의 Gate **B2**는 캡션·표 행을 제외한 순수 산문을 기준으로 다음을 강제한다.

| 섹션 | 허용 밴드 | 분배 제약 |
|---|---:|---|
| Abstract | `50–150` | - |
| 1 | `70–240` | - |
| 2 | `300–520` | 2~5절 산문의 `30%` 이하 |
| 3 | `230–440` | - |
| 4 | `620–1,120` | 2~5절 산문의 `42%` 이상 |
| 5 | `90–210` | - |

밴드의 **바닥값은 생성기의 실측 출력보다 낮게** 잡혀 있다(실측: Abstract `67–82`, 1절 `97–98`, 2절 `386–402`, 3절 `272–291`, 4절 `719–811`, 5절 `116–131`). 도달 불가능한 하한은 재생성을 무한 루프로 만들기 때문이며, 하한은 섹션이 **붕괴**한 경우만 잡는다. 실질적으로 구속하는 쪽은 상한과 두 분배 제약이다.

---

## 3. 문체, 표기법 및 근거 고정 규칙

> **산문 안내 (게이트 아님, 하드 검사 없음):** ① 4.4절에서 `no super-additivity`는 자발적 보고 자료에서 초과 신호가 관찰되지 않았다는 뜻이며, "추가적인 임상적 호흡기 위험이 없다" 같은 안전성 주장으로 바꿔 쓰지 않는다. ② 자료에 없는 배경 일반화(예: 임상시험 제외 관행), 자료에 없는 비교 대상(예: "other benzodiazepine partners"), 내용 없는 필러 문장, 캡션에 없는 시각 요소 추측을 쓰지 않는다. ③ 각 절은 주어가 있는 평서문으로 시작하고("Start from ..." 같은 명령형 금지), 표 인용은 `Table 1b`, `Table 1c`처럼 오름차순으로 한다.

1. **짧고 단문 위주의 호흡 (`<= 40`단어, 목표 `14–25`단어)**
   - 두 개의 절을 세미콜론(`;`)이나 대시(`—`, `–`, ` - `)로 잇지 말고 마침표로 문장을 끊어 새 문장으로 시작한다.
   - 한 문장에 숫자를 **최대 2개**까지만 넣는다. `"A at X, B at Y, and C at Z"` 형태의 인라인 수치 나열을 금지하며, 다중 수치는 표나 그림으로 넘기거나 문장을 나눈다.

2. **시각자료 우선 및 압축 방식 (분량 감각)**
   - 14개 그림과 14개 표가 모든 집계·점수·구간을 이미 인쇄한다. 본문 산문은 **해석, 대조, 단서, 절 사이의 연결**만 담당하며, 표가 보여주는 값을 독자에게 다시 읊지 않는다.
   - 분량을 줄일 때는 **중복 정보를 빼거나 긴 문장을 짧은 두 문장으로 나눈다**. 같은 내용을 수식절(subordinate clause)로 접어 넣어 한 문장을 길게 만드는 방식은 금지한다. 섹션 총 단어 수가 줄어도 40단어·숫자 2개 게이트에 그대로 걸린다.
   - **같은 그림을 한 문단에서 되풀이 인용하지 않는다 (Gate C16)**: 한 문단은 그림을 한 번 소개하면 족하다. 같은 `FigN`을 `3`회 이상 인용하면 실패하고, `2`회째는 반드시 패널을 지정해(`FigN Panel B`) 독자를 새 위치로 보내야 한다. 같은 그림의 다른 패널을 말할 때는 `FigN`을 되풀이하지 말고 `Panel B`만 쓴다.
   - 수집·필터링(2절)에 분량을 몰아쓰지 않는다. 2절은 2~5절 산문의 `30%` 이하, 4절 심층검증은 `42%` 이상을 유지한다(Gate B2의 `FRONT_LOAD_MAX_SHARE = 0.30`, `DEEP_DIVE_MIN_SHARE = 0.42`). 생성 프롬프트는 4절에 `44%`를 목표로 요구해 하한 위에 여유를 둔다.

3. **표 내용 재진술 금지 및 수치 중복 금지**
   - 표의 셀 값을 본문 문장으로 다시 풀어쓰지 않는다. 표 바로 위의 안내 문장은 코드가 넣는다.
   - **안내 문장은 `GUIDES`에 고정한다 (Gate C15)**: 한 동사가 `45%`를 넘지 않고 서로 다른 동사를 `4`개 이상 쓴다. 모델에게는 안내 문장을 쓰지 말라고 지시한다.
   - 소수점 둘째 자리 이상을 포함한 고유 측정치나 코호트 통계(예: `0.7342`, `29.934`, `15.385`, `439`, `421`, `1.93`, `0.81`)를 본문 문단 전체에서 두 번 이상 반복 출력하지 않는다.

4. **프롬프트·메타데이터 누출 절대 금지**
   - 보고서 출력에 `TODO`, `TBD`, `placeholder`, `word budget`, `Frame A/B/C`, `verified_facts`, `focus_pair_`, `comparator_`, `caveat_`, `nan`, 한글/한자(CJK), `||`, 로컬 파일 경로(`experiment/tables/...`), 자기참조 메타 표현(`in prose`, `table rows`, `build failure`)을 절대 포함하지 않는다.

5. **아라비아 숫자 및 고정 표기 규칙**
   - `13` 이상의 모든 데이터 수량과 소수·백분율·범위는 아라비아 숫자(`50`, `354`, `1,261`, `96.6%`, `0-6`, `0-100`)로 적는다. `13` 이상의 수를 영어 단어로 풀어쓰거나 `hundred`, `thousand` 같은 단위 단어를 쓰지 않는다(`one`~`twelve`의 구조적 서술은 허용).
   - ChEMBL 활성 효능은 반드시 `pChEMBL = X`로 적는다(`p = X` 금지).
   - `S_conv` 축 가중치(`0.30`, `0.25`, `0.20`)에는 **대괄호 인용을 붙이지 않는다**. 가중치는 이 연구가 사전 선언한 설계값이지 참고문헌에서 가져온 결과가 아니다(Gate A6).
   - LINCS `0.000` 일치도는 `null/zero`로 표기한다(`negative` 또는 `discordant` 금지). **이 규칙은 일치도가 실제로 `0.000`인 코어 3쌍에만 적용된다.** 3절에서 폐기한 `MIDAZOLAM + RISPERIDONE`의 측정값은 음수 `-0.1667`이므로 그대로 적는다. 이 값을 `null`이나 `0.000`으로 쓰면 폐기 사유 자체가 뒤집히며 Gate C17이 차단한다.
   - 별 대립유전자는 별표를 이스케이프하여 적는다(`CYP2B6\*6/\*6`, `non-\*6/\*6`, `UGT2B15\*2/\*2`).
   - 곱셈 기호는 앞뒤 공백을 둔 별표를 사용한다(`0.25 * S_PK`, `EA + EB - EA * EB`).
   - 대사 표현형은 대문자로 통일한다(`IM/NM`, `PM`, `UM`, `IM/NM -> PM`, `UM -> IM`).
   - INCB 목록 명칭은 `Yellow List`와 `Green List`만 사용한다(`Ladder` 금지).
   - 초안 어디에도 파이프 문자 `|`를 쓰지 않는다(`abs(log2FC)`, `inhibits` 등으로 표기).

6. **인용 규칙**
   - 본문에 `[1]`, `[2, 3]`, `[23, 24]` 형식의 인라인 인용을 최소 `15`개 이상 포함하며, 말미의 고정 참고문헌 `[1]`–`[32]` 및 검증된 `PMID:` `5`건 이상과 정확히 일치시킨다.

---

## 4. 근거 티어(Evidence Tier) 및 과학적 정직성 가드레일

| 티어 | 출처 | 허용 표현 | 금지되는 과잉 주장 |
|---|---|---|---|
| **Tier 1** | DailyMed 라벨, ClinPGx 1A/1B, 임상 문헌 | *documented in labels*, *associated with clinical risk*, *reported in patients* | *proves universal causality* |
| **Tier 2** | ChEMBL/BindingDB(`< 10 uM`), BioAssay, 인간 `GDS5047`, LINCS | *inhibits in human assays*, *binds at `pChEMBL = X`*, *shows null concordance* | *causes human neurotoxicity in vivo*, *shows negative concordance* (`0.000` 대상) |
| **Tier 3** | 설치류 GEO(`GDS1608`, `GDS2815`) -> MyGene 상동유전자 | *extrapolated from rodent DEG*, *maps to human ortholog* | *demonstrates human brain dysregulation* |
| **Tier 4** | AOP-Wiki, STRING, KEGG/Reactome, `S_conv`, FAERS | *hypothesizes convergence*, *prioritizes for testing*, *generates a signal* | *proves synergy*, *confirms a safe alternative*, *recommends prescribing* |

### 4.1 필수 해석 및 안전성 단서 가드레일
- **`CYP2B6 × SSRI` 미측정·Tier 4 가설 프레임 명시 (절대 생략 금지)**:
  - `Fig13` 캡션과 4.3절 본문에는 반드시 **"Tier 4 phenoconversion hypotheses only, with no measured clinical CYP2B6-by-SSRI interaction"**이라는 단서를 명시한다(Gate C5의 `TIER4_CAVEAT_RE`가 이 두 조각만 본다).
  - 실측 임상 코호트(`CYP2B6\*6/\*6` 단일약 메사돈 데이터)와 병용 시뮬레이션(Tier 4 가설)을 한 문장 안에서 실제 관찰된 환자 사례처럼 합쳐 쓰지 않는다.
- **인구집단 대립유전자 빈도 보존 (개인별 부작용 차이 핵심 근거)**:
  - `CYP2B6\*6` (`37.49%` Sub-Saharan African vs `17.45%` East Asian), `UGT2B15\*2` (`52.53%` European vs `46.76%` East Asian), `CYP2D6\*10` (`42.84%` East Asian vs `1.57%` European), `CYP2C19` PM+IM (`59.03%` East Asian vs `28.63%` European)의 CPIC/NCBI ALFA 배경 빈도를 누락하지 않는다. 4.3절의 4행 압축 표 `Table 4b`로 제시한다(`Fig13` Panel B에는 인코딩하지 않는다). 네 수치는 `experiment/sensitivity_and_audit_analyses.json`의 `A9_cpic_alfa_population_frequencies`(CPIC allele API, UGT2B15는 NCBI ALFA rs1902023)에서 가져온 실측값이다.
- **핵심 효능 수치 라벨 보존**:
  - `Fig10` 히트맵(파일 `fig12_psych_partner_potency_heatmap.png`) Panel A는 `FLUOXETINE`의 3개 핵심 `pChEMBL` 셀(`CYP2D6 = 6.2`, `CYP2C19 = 7.4`, `CYP3A4 = 5.4`)을 주홍색 외곽선으로 강조하며, 캡션과 4.1절이 이 세 셀을 가리킨다.
- **기타 과학적 정직성 규칙**:
  - `S_TX`는 **전사체(transcriptomic)** 축이며 독성 축이 아니다. `S_conv`에서 가장 큰 가중치는 `S_PD_AOP`(`0.30`)이다.
  - `S_ClinPGx`에는 **FAERS 항목이 전혀 포함되지 않으므로** 4.4절의 FAERS 분석은 완전한 사후 독립 검증이다.
  - `MDMA + FLUOXETINE`은 PK-PD 자기모순으로 제외된 데이터상 1위(`66.246`) 조합이다. `66.246`을 `METHADONE + FLUOXETINE`과 같은 문장에 쓰지 않는다.
  - `ABCB1`은 분포에 관여하는 CNS 농축 유출 수송체이지 대사 효소 표현형 전환 인자가 아니다. BBB 투과도나 뇌 내 농도 변화 폭을 단정하지 않는다.
  - ClinPGx 표현형 전환(`Fig13` Panel B)에서 전환되는 모든 셀은 `FLUOXETINE` 병용 시의 `METHADONE` 행이다.
  - Open Targets는 `63`개 유전자 패널 배경 일관성 점검(`0/10` 유의)으로만 보고하며, 폐기된 전장유전체 오즈비(`32.122`, `162.969`, `19,500`)는 절대 인용하지 않는다.
  - `FENTANYL + LORAZEPAM`은 `FENTANYL + MIDAZOLAM` 대비 PK 증폭을 제거한 기전적 대조군이며 수용체 수준의 호흡억제 위험은 그대로 남아 있으므로 절대 "안전한 대안"으로 표현하지 않는다.
  - `FENTANYL + BUPRENORPHINE`은 양방향 교차 MIE 수렴(`S_PK = 0.0`)이며, `METHADONE + ESCITALOPRAM`은 코호트 내 저부담 대조 파트너일 뿐 "더 안전하다"고 단정하지 않는다.
  - 모든 연구 한계는 3열 표 `Table 6b` (`Limitation | Impact on interpretation | Resolution`)에 통합하며, 5절 본문에서 표의 행을 반복 서술하지 않는다.

---

## 5. 문서 골격 및 섹션 설계 요약

### 5.1 문서 골격 규칙
- 1행은 `# `(H1 제목)으로 시작하고(철자 숫자 금지), 그 다음 줄은 곧바로 `## Abstract`다.
- 고정 목차 순서:
  `# <Title>` -> `## Abstract` -> `## 1. Introduction` -> `## 2. Multi-Database Integration and Screening Pipeline` (`### 2.1`, `### 2.2`, `### 2.3`) -> `## 3. Cohort-Wide Screening and Selection of Three Core Pairs` -> `## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs` (`### 4.1`, `### 4.2`, `### 4.3`, `### 4.4`) -> `## 5. Limitations, Evidence Boundaries and Safety Scope` -> `## References` (`[1]`–`[32]`, 항목 사이 빈 줄, 이후 아무 내용도 출력 금지).
- 모든 절과 소절은 반드시 **본문 문장으로 시작**한다(제목 바로 아래에 그림이나 표 플레이스홀더 배치 금지).
- 은퇴된 `Table 3d`, `Table 3e`와 과거 4.3절의 ClinPGx 전환 행렬·Open Targets 표는 사용하지 않는다(각각 `Fig8`, `Fig10`, `Fig13 Panel B`, `Fig12`로 대체됨). 4.3절에 남는 두 표는 `Table 4a`(ClinicalTrials.gov 배제 감사)와 `Table 4b`(인구집단 빈도)로 **연속 번호**를 쓰며 둘 다 **필수**다. `Table 4c`·`Table 4d`라는 번호는 존재하지 않는다. 표는 모두 `14`개이고(`2.3`절 `Table 2c` 포함) 번호는 `Table 1a`–`6b`까지 건너뜀 없이 이어진다.

### 5.2 그림·표 배치는 코드가 담당한다
모델은 **산문만** 쓴다. 그림 줄 `14`개, 표 `14`개, 표 안내 문장 `14`개는 `report_tables.assemble()`이 넣는다.

- **이유**: 과거 실패의 대부분은 모델이 그림 줄을 빠뜨리거나 두 번 쓰고, 플레이스홀더를 백틱이나 문장 끝에 섞어 쓴 탓이었다(C3·C8·C14). 내용이 고정된 요소를 모델에게 다시 쓰게 할 이유가 없다.
- **그림**: 원본은 부록 `SPEC:figure_manifest`. 자기 절에서 그 그림을 처음 인용한 문단 뒤에 `FIG_SEQUENCE` 순서로 놓는다. 표시 번호는 본문 등장 순서대로 `Fig1`부터 `Fig14`까지 **엄격한 오름차순**이며(2절 `Fig1`–`Fig3`, 3절 `Fig4`–`Fig8`, 4절 `Fig9`–`Fig14`), 번호를 건너뛰거나 되돌리는 배치는 금지한다. PNG 파일 번호는 과거 번호라 표시 번호와 다르다.
- **표와 안내 문장**: 원본은 `report_tables.py`의 `_SPEC`과 `GUIDES`. 안내 문장은 표의 값을 옮겨 적지 않으며 표 바로 윗줄에 놓인다. **이 `14`문장은 모델이 아니라 스크립트에 고정된 문장이다.**
- **정리**: `prose_only()`는 모델이 쓴 그림 줄, 표, 캡션, 표 소개만 하는 문장, 한 문단에서 되풀이된 `(FigN)` 라벨을 지운다. 문장을 고쳐 쓰지는 않는다.

### 5.3 섹션별 역할 요약
> **세부 문단별 생성 지침의 원본은 부록 `SPEC:report_schema`를 따른다.** 아래 표는 사람이 구조를 확인하기 위한 요약이며, 모델에게 주입되는 사양이 아니다. 두 곳이 어긋나면 부록이 우선한다.

| 섹션 (문단 수) | 핵심 역할 | 반드시 포함 | 금지 사항 |
|---|---|---|---|
| **Title** (1줄) | H1 제목 한 줄 | 격식 있는 학술 제목 | 철자 숫자, 생성 시각·모델·무수정 안내 등 모든 메타 선언줄 |
| **Abstract** (3) | 질문 / 핵심결과 / 비주장 범위 | 4축 명명(`transcriptomic`, `pharmacogenomic`)을 **한 번만** 평이하게 나열(Gate A4), 상위 후보 스크리닝·약리학적 필터링 단계(제외된 `MDMA + FLUOXETINE`과 코어 3쌍 모두 실명), TWOSIDES AUROC(`0.7017` vs `0.6504`, 본문 3절에 중복 금지), `S_indirect` 절제 결과 `0/215`(`0.0%`), LINCS `0.000` | 파이프라인 규모 수치(`249,554`/`249,581`, `78,738`, `22/22`, `354`, `319`, `50`, `34,623`, `1,177`, `96.6%`, `1,261`, `64`, `14`), 4축 요약 동격구(Gate A6), `0/215`를 `S_conv`에 귀속 |
| **1. Introduction** (3) | 임상 위험 -> `S_base` 한계 -> 2단계 설계 | 임상시험·유전형 투약 사각지대, 직접 표적 중첩의 붕괴, 자동화 채굴 실패 모드 감사 예고 | 결과 수치 선공개 |
| **2.1 Registry & integration** (2) | Stage-0 퍼널과 22-DB 통합 | `354` -> `319` -> `50` 및 Yellow `17`/Green `33`을 **별도 문장**으로, `14`종 정신과 약물·`64`화합물·`1,261`쌍, BindingDB REST(`getLigandsByUniprot`), `P31645`에서 `Kd = 0.81 nM` 일치 | DB 오류·복구 서술, CTD/GEO/`GDS5047` 내용, `Fig1`·`Fig3` 중복 인용 |
| **2.2 Tiers & edge filtering** (2) | 근거 계층 **설계 원칙**과 간선 필터링 | 1문단은 4단계 계층의 원칙만 1~2문장(세부 기준은 `Table 2a`에 위임), 2문단은 CTD 문헌 노이즈 필터·GEO 1차/민감도 컷오프·MyGene.info `[22]`·인간 `GDS5047`과 설치류 `GDS1608`·`GDS2815` 구분 | `Tier 1 covers... Tier 2 includes...` 식 4문장 나열(Gate C21), `Table 2b` 셀 재진술 |
| **2.3 Scoring & ablation** (2) | `S_conv` 직관적 설명과 순환성·편향 통제 | 코호트 상대 점수 원리(최댓값=100, 근거 없음=0), 4축의 평이한 의미(`S_PK`, `S_PD_AOP`, `S_TX`, `S_ClinPGx`)와 가중 평균(`Table 2c` 위임), 가중치 두 문장 분리(`0.30`/`0.20`, `0.25`/`0.25`), FAERS 배제 원칙, `S_indirect` 정의, Open Targets `10`개 용어 범위, 정보량 편향 통제 설계 | 중첩 코드 수식(`norm(...)`), `1,261` 중복 출력, 한 문장에 4개 가중치, 가중치에 대괄호 인용 |
| **3. Cohort-wide screening** (5) | 분포·절제·민감도·편향통제·제외·선정 | `Fig4`–`Fig8`(`Fig7`은 잔차/정보량 통제 직후), TWOSIDES(`published FAERS-derived DDI benchmark (2019 snapshot)`), FAERS 제외 시 `117` -> `256`, 원시 차수 곱 `Spearman = 0.7342`(표·그림 참조 없이) 및 `Fig7` Panel A의 로그 변환 `0.795`, 정보량 통제 후 핵심 쌍 초과 수렴 및 `FENTANYL + LORAZEPAM` `GABRA` Tier-2 결측 분리(`Table 3c`), 양축 양수 `43/50`, 제외 3종(`MDMA + FLUOXETINE`, `PHENTERMINE + FLUVOXAMINE` CTD `3` -> `0`, `MIDAZOLAM + RISPERIDONE` `-0.1667`) | `2 x 2`·`2 by 2` 표현, 길항 사분면 명명, `1,261` 재진술, `Table 3c` 셀 재진술, 표 안내 문장 직접 작성 |
| **4.1 `METHADONE + FLUOXETINE`** (3) | 삼중 CYP 억제 심층 검증 (3문단은 6문장 이하, 문장 평균 `12`단어 이상) | `Fig9` 4계층 노드-엣지 네트워크 그래프(약물↔PK↔PD/AOP↔이상반응; 실선 `pChEMBL`/파선/점선), 임상 근거(`PMID: 10950475` `7`명, `PMID: 24306340` `6,790`명), `ABCB1`(`pChEMBL = 5.1`) 분포 기전, `14`개 파트너 비교(`0` PK-free, `11` CYP, `3` `ABCB1` 단독, `ESCITALOPRAM` rank `168`·`29.934`·`S_PK = 15.385`, `396`건 FAERS) | `Fig10` 라벨 2회 이상, 강조 셀 수치의 산문 재진술 |
| **4.2 `FENTANYL + BUPRENORPHINE` vs `LORAZEPAM`** (3) | 교차 MIE 수렴과 PK 절약 대조 | 1문단 `FENTANYL + BUPRENORPHINE` 양방향 교차 MIE(`OPRM1`, `OPRK1`, `OPRD1`, `KCNH2`), 2문단 벤조디아제핀 대조(`MIDAZOLAM` `pChEMBL = 7.3` 대 `LORAZEPAM` `UGT2B15` 파선 회피·`GABRA1` CTD-only 결측 + 전향적 진정 연구 `[25]`·Medicare 관찰 코호트 `[26]`), 3문단 비신경계 세포주 기반 null LINCS | `LORAZEPAM`을 "안전한 대안"으로 서술, `[25]`를 1문단 배치 또는 "observational data"로 표기 |
| **4.3 Psychiatric linkage, trials, PGx** (4) | 사각지대·표현형 전환·입체선택성·인구빈도 | **1문단** Open Targets 배경 점검(`Fig12`)과 이중 사각지대, **2문단** ClinPGx 전환(`Fig13` Panel B)·`CYP2B6\*6/\*6` 코호트·Tier 4 단서 1회, **3문단** 입체선택성·활성 대사체 3문장, **4문단** `Table 4b` 인구집단 빈도 1~2문장 | `Fig12`보다 `Fig13`을 먼저 인용(첫 인용 오름차순 위반), Tier 4 단서 2회 이상 또는 2문단 밖 언급(Gate C5), `Fig13` 패널 설명 재진술, LaTeX 아래첨자 |
| **4.4 FAERS & GTEx** (2) | 독립 사후 검증과 공간 발현 | Norén Omega 검증, rash 음성 대조군, 비교 대조군에 따른 QT 신호 반전(`Omega025 = -2.954` / `+1.337` / `+0.266`), TWOSIDES `PRR = 20.0`·`100.0`, GTEx `17/51` PD 예외와 `KCNH2` 고발현 | Independent Action 한계 생략, `Table 5a` 셀 재진술 |
| **5. Limitations & safety scope** (2) | 실패 모드와 Tier 4 안전 범위 | 자동화 채굴 3대 실패 모드(방향맹, 분석맥락 불일치, 기저율·채널링 착시), `Table 6b` 배치, 2문단은 Tier 4 비임상 면책 및 실험·임상 검증 선행 요건을 **단일 문장**으로 통합 | `Table 6b` 행 반복 서술, 처방 비권고 문구 중복 반복 |
| **References** | `[1]`–`[32]` 원문 출력 | 항목 사이 빈 줄 | `[32]` 이후 모든 출력 |

---

## 6. 자동 검증 게이트 및 운영 수칙 (`validate_and_build.py`)

보고서 산문을 사람이 고치는 대신, 아래 게이트가 걸리면 **스킬 문서나 스크립트를 고치고 재생성**한다.

| 게이트 | 검사 내용 |
|---|---|
| **B2** 섹션 예산 | 섹션별 순수 산문 밴드, 2절 상한 `30%`, 4절 하한 `42%` |
| **C3** 그림 순서 | `N`번째 그림은 반드시 `FigN`이며 `FIG_SEQUENCE`가 지정한 경로 |
| **A4** 초록 정합성 | 4축 명명, 파이프라인 규모 `0`개, 그리고 `S_indirect` 절제 결과를 `0/215`로만 적었는지(다른 수치·`S_conv` 귀속 차단) |
| **C5** CYP2B6 프레임 | `Fig13` 캡션과 4.3절 **산문 양쪽**에 Tier 4 단서(한 문단 안이면 인접 두 문장으로 나뉘어도 통과), 관찰 사례 서술 4종 차단 |
| **C6** 셀/산문 분리 | 표 셀과 본문 단락을 **따로** 감사: 한글·CJK 잔존, 빈 셀, 비이스케이프 별 대립유전자, 특수문자 11종(곡선 따옴표, en/em 대시, NBSP, BOM, 대체문자 등) |
| **C7** 엔티티 철자 | 화합물·유전자명 근접 오타 탐지(편집거리: 짧은 유전자 기호 1자, 긴 약물명 2자). `CYP2D8`, `FENTANYNL` 같은 "형태는 멀쩡하지만 아무것도 가리키지 않는" 토큰을 잡는다 |
| **C8** 표 안내 인접성 | 표 `14`개 모두 안내 문장이 **바로 윗줄**에 있고 표마다 `1`회뿐인지 검사. 배치는 코드가 하므로, 걸리면 모델이 안내를 하나 더 쓴 것이다 |
| **C14** 표 순서 | `14`개 표 캡션이 매니페스트 순서(`1a` -> `2c`, `3a` -> `6b`)대로 한 번씩만 등장 |
| **C15** 안내 문장 다양성 | 표 안내 동사가 한 가지로 쏠리지 않도록: 한 동사 `45%` 이하, 서로 다른 동사 `4`개 이상. 문장 시작 형태는 보고만 하고 강제하지 않음 |
| **C16** 그림 참조 밀도 | 한 문단에서 같은 `FigN`을 `3`회 이상 인용 금지. `2`회째는 반드시 패널을 지정(`FigN Panel B`)해 새 위치를 가리킬 것 |
| **C17** LINCS 값 | 3절이 `MIDAZOLAM + RISPERIDONE`을 폐기하는 문장에 원장의 측정값 `-0.1667`이 있는지 검사. `null`/`0.000` 표기는 실패 |
| **C18** 캡션 동기화 | 보고서에 박힌 그림 줄 `14`개가 `SPEC:figure_manifest` 부록의 줄과 **문자 단위로 일치**하는지 검사. 캡션은 `assemble()`이 생성 시점에 넣으므로, 그림을 다시 그리고 매니페스트만 고치면 **이미 발행된 보고서는 존재하지 않는 그림을 설명한 채 모든 게이트를 통과**했다(C3는 라벨과 파일명만, C5는 Tier 4 문구만 본다). 걸리면 원고가 낡은 것이므로 캡션을 손으로 고치지 말고 재생성한다. `REPAIRABLE_GATES`에 넣지 않는다: 모델이 고칠 수 있는 결함이 아니다 |
| **F** docx 그래픽 | 컴파일된 `.docx`의 `a:graphic`·`w:drawing`·`r:embed`·`word/media/`·inline shape 수가 모두 `14`로 일치하고, 빈 그래픽 객체(`r:embed`가 없는 `a:graphic`, 자체 닫힘·여닫음 형태 모두)가 `0`개. `<a:graphic[^>]*/>`는 정상 이미지의 `<a:graphicFrameLocks .../>`까지 잡는 오탐 패턴이므로 쓰지 않는다 |
| **A6** errata 추가분 | `S_conv` 가중치에 붙은 대괄호 인용, 초록의 4축 요약 동격구(`the three scoring roles ...`), BindingDB 오류·복구 서술(`SOAP`, `HTTP 404`), Tier 4 과잉주장(`convergence creates a ...`, `confirms the four-axis design`) |
| **C19** 미국식 철자 | 본문·표 셀·캡션 전체에서 영국식 철자 차단(`analysed`, `metabolisers`, `compartmentalisation`, `channelling`, `colour`, `grey`, `labelled`, `modelled`, `-ise`/`-isation` 계열, `artefact`) |
| **C20** 본문 PMID | `References` 바깥의 `PMID:` 토큰 `0`개. 본문 인용은 대괄호 번호로만 하고 PMID는 참고문헌 항목에만 남긴다 |
| **C21** 근거 계층 위임 | 2.2절 산문의 공백형 `Tier N` 토큰 `1`개 이하. 4계층 정의 나열은 `Table 2a`가 하고 본문은 설계 원칙만 쓴다 |
| **C22** 문장 호흡 | `Abstract`를 제외하고 문장 `5`개 이상인 문단은 문장당 평균 `12`단어 이상. 짧은 단문 나열을 차단한다 |
| **A** 지시문 누수 | 청사진 명령문을 그대로 옮긴 문장(`Contrast ...`, `State that ...`, `Present FigN ...`, `Cite Table 3a`, `ONCE in this paragraph`) 차단. 문단·문장 첫머리에만 걸리므로 `Table 6b`의 명령형 해결책 셀은 통과한다 |

### 6.1 새 게이트를 추가할 때의 필수 등록 (가장 중요)
`run_solar_report.py`의 수리 루프는 **현재 실패가 전부 `REPAIRABLE_GATES`에 있을 때만** 작동한다.

```python
if len(fails) > 12 or not all(any(g in f for g in REPAIRABLE_GATES) for f in fails):
    break
```

따라서 **게이트를 새로 추가하고 이 목록에 넣지 않으면, 그 게이트가 하나라도 걸리는 순간 수리를 통째로 건너뛰고 맨땅에서 재생성만 반복한다.** 실제로 B2·C3·C5·C6·C7을 등록하지 않은 채 돌렸을 때 11회 API 호출 동안 수리 단계가 한 번도 실행되지 않아 통과율이 `0%`였고, 등록 후에는 2회 호출(이후 1회 호출 + 1회 수리)로 통과했다. 게이트를 추가하면 **반드시 `REPAIRABLE_GATES`에 등록하거나, 등록하지 않는 이유를 주석으로 남긴다**.

### 6.2 통과 로그 보관 (필수)
통과한 시도의 게이트 로그는 터미널 스크롤백이 아니라 원고 옆에 남는다. 제출 원고가 모든 게이트를 통과했다는 **증거**이기 때문이다.

- `run_until_pass()`가 통과 즉시 `write_gate_log()`로 `report/runs/run<N>.gate_log.txt`를 남긴다. 머리말에 생성 모델, 기록 시각(UTC), 통과한 시도 번호와 수리 단계 수, 재현 명령이 들어간다.
- `report/runs/run<N>.receipt.json`(및 발행 후 `report/solar_generation_receipt.json`)에서 `model`, `provider`, `finish_reason: "stop"`, `request_params`(`reasoning_effort`·`max_tokens: null`), `tokens`를 함께 확인한다.
- `--ship <N>`이 그 로그를 `report/final_report_gate_log.txt`로 복사한다. 로그가 없으면 ship은 경고를 내고 직접 재실행해 남기라고 안내한다(발행 자체는 막지 않는다).
- 이 파일은 `final_report.md`/`.pdf`/`.docx`/`solar_generation_receipt.json`과 한 묶음이다. 보고서를 다시 발행하면 로그도 함께 갱신된다.

### 6.3 조판 설정
- 본문 문단은 **좌측 정렬(ragged right)** 이다(PDF `reportlab`, DOCX 양쪽). 이 원고는 `pharmacodynamic-AOP`, `clinical-pharmacogenomic`, `METHADONE + FLUOXETINE`, `S_ClinPGx` 같은 분리 불가 장문 토큰이 많고, `reportlab`은 양쪽 정렬을 단어 간격만 늘려 구현하므로 그런 토큰이 두 개 든 줄에서 자간이 정상의 `4`배까지 벌어져 초록과 2.3절에 눈에 띄는 공백 줄기가 생겼다. 하이프네이션 양쪽 정렬이 더 낫지만 `pyphen`이 필요하고, 빌드에 의존성을 새로 추가하는 편보다 좌측 정렬이 낫다고 판단했다.
- **그림으로 인한 하단 공백은 정상이다.** 그림 블록은 높이 `189–309pt`이고 분할되지 않으므로, 남은 공간에 들어가지 않으면 통째로 다음 쪽으로 밀린다. 줄이려면 `max_h`(현재 `A4[1] * 0.37`)를 낮춰야 하는데 그러면 높이 `300pt`대 그림의 폭이 `482` -> `406pt`로 줄고 내부 라벨이 `8.5pt` -> `7.1pt`가 되어 그림 스크립트가 맞춰둔 하한을 깬다. **가독성을 공백과 맞바꾸지 말 것.**

### 6.4 인용 문맥 분리
지시문 누수(`LEAKAGE_PATTERNS`) 검사는 **백틱과 큰따옴표로 감싼 구간을 공백으로 마스킹한 뒤** 수행한다. 길이를 보존해 마스킹하므로 행 번호와 오프셋은 그대로다. 금지 표현을 *언급*하는 문장은 통과하고, 실제로 *사용한* 문장만 걸린다. 단, CJK·`||`·`<<TABLE_`·내부 키처럼 인용 안이어도 결함인 항목은 마스킹 대상이 아니다.

### 6.5 2차 패스 누수 차단
`build_compress_prompt` / `build_paragraph_prompt`가 보내는 압축 지시문(`no preamble`, `what must survive exactly`, `copied character for character`, `cite the table instead` 등 `20`여 종)이 본문에 섞여 들어오는 경우를 `LEAKAGE_PATTERNS`에서 직접 차단한다.

### 6.6 그림·표 스크립트를 함께 고칠 때
`experiment/05_generate_figures.py`는 실험 산출물과 `experiment/verified_facts.json`에서 수치를 읽어 그림을 생성하며, `skill/report_tables.py`는 14개 압축 표를 `_SPEC`과 `GUIDES`로 결정론적으로 조립하되 핵심 집계 수치(`Table 1a`의 데이터베이스별 행 수는 `data/data_provenance.json`, `Table 3c`의 정보량·차수 편향 통제 행은 `experiment/verified_facts.json`)를 동적 로드한다. 분석 결과나 원장 수치가 바뀌면 원장 JSON과 `_SPEC` 표 셀을 함께 동기화하며, 한 원장의 값을 둘로 쪼개어 제목이나 합계에 쓸 때는(예: 전체 행 수와 TWOSIDES 행 수) 중복 계수가 생기지 않도록 반드시 차감한다.

---

## 부록. 프롬프트에 주입되는 영문 사양 (Appendices)

아래 네 부록은 `skill/run_solar_report.py`가 **마커 사이의 본문을 그대로 잘라내어** 사용한다. 앞의 세 부록은 `build_prompt()`가 생성 프롬프트에 넣고, `SPEC:figure_manifest`는 `figure_manifest()`가 그림 줄 `14`개를 읽는 데 쓴다.

**편집 규칙**: 마커(`<!-- SPEC:<id> START -->` / `END`) 줄은 지우거나 바꾸지 않는다. 마커가 없으면 `build_prompt()`가 즉시 실패한다. 부록 본문은 **영문 그대로** 유지한다. 모델이 읽는 사양이므로 한국어로 번역하면 생성이 흔들린다.

### 부록 Solar Pro 4 Report Instructions (`solar_report_instructions`)

<!-- SPEC:solar_report_instructions START -->
# Skill: Reproducible Scientific Report Generation (`report/final_report.md`)

## 1. Purpose and Scope
This skill governs deterministic generation of a publication-grade English research report at `report/final_report.md` compiled to PDF and DOCX (`report/final_report.pdf`, `report/final_report.docx`) that passes every automated QA and `.docx` hard readability gate in `skill/validate_and_build.py`.

The manuscript reports a **two-stage study** in **five numbered sections** (`## 1.` to `## 5.`), preceded by `## Abstract` and closed by `## References`:
- **Stage 1 (Sections 2-3)**: objective Stage-0 funnel screening of the full INCB Yellow List 65th + Green List 36th (`354` -> `319` -> `50`: `17` Yellow, `33` Green) paired with `14` psychiatric co-medications (`64` compounds, `1,261` pairs) across `22/22` databases (`Fig1`, `Fig2`, `Fig3`, Tables `1a`-`2c`), four-axis FAERS-free convergence scoring, ablation, sensitivity and annotation/degree bias audits, and candidate filtering (`Fig4`, `Fig5`, `Fig6`, `Fig7`, `Fig8`, Tables `3a`-`3c`).
- **Stage 2 (Section 4)**: mechanistic, clinical, pharmacogenomic, post-marketing, and spatial deep dive into the three retained core combinations — `METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, and the PK-sparing contrast `FENTANYL + LORAZEPAM` (`Fig9`, `Fig10`, `Fig11`, `Fig12`, `Fig13`, `Fig14`, Tables `4a`-`6a`).
- **Section 5**: three observed failure modes of automated interaction mining, consolidated 3-column limitations (`Table 6b`), and Tier-4 safety scope.

The model writes prose. The build places the 14 figures (`Fig1`-`Fig14`, in strict ascending order) and the 14 tables with their introductions (`Table 1a`-`Table 6b`, including `Table 2c` in Section 2.3). Tables `3d` and `3e` are retired and replaced by `Fig8` and `Fig10`, and the Section 4.3 ClinPGx matrix and Open Targets table are replaced by `Fig13 Panel B` and `Fig12`. Section 4.3 ships Table `4a` and Table `4b`, and Table `4b` carries the population allele prevalence. No Table `4c` or `4d` exists. `Fig13` Panel B does NOT encode prevalence: it draws the modeled metabolizer phenotype shifts.

In Section 2.3, explain `S_conv` and its four `0-100` axes in plain academic English rather than nested code expressions such as `norm(...)`. Across 2-3 concise sentences (`<= 40` words, `<= 2` numeric values per sentence, zero semicolons or dashes), convey three intuitions: (1) each axis is a cohort-relative score rather than an absolute clinical risk, scaling the highest-evidence pair in the screened cohort to `100` while pairs lacking evidence remain at `0`; (2) the four axes measure metabolic inhibition (`S_PK`), direct-target and downstream pathway convergence (`S_PD_AOP`), transcriptomic pattern concordance (`S_TX`), and pharmacogenomic plus nervous-system network linkage (`S_ClinPGx`), combined by weighted average into `S_conv`; and (3) cite `(Table 2c)` for the plain-language raw-evidence and cohort max-normalization rules of each axis without reciting table cells or repeating `1,261` from Section 2.1.

---

## 2. Hard Readability and `.docx` Automated Gate Rules (NON-NEGOTIABLE)
Every generated `.docx` is audited automatically across all body paragraphs, table cells, and captions. A single violation fails the build:

1. **Length & visual density**:
   - Body non-whitespace character count `<= 35,000` (target `18,000-26,000` chars).
   - Embedded figures `>= 10` (exactly **14** figures: `Fig1` through `Fig14`, with `Fig7` placed in Section 3 after `Fig6`).
   - Character-to-visual ratio: `(non-whitespace chars) / (figures + tables) <= 1,400`.
2. **Sentence length & syntax**:
   - **No sentence may exceed 40 words** (target 14-25 words).
   - **Never use semicolons (`;`) or dashes (`—`, `–`, ` - `) to join clauses** in prose. End the sentence with a period and start a new sentence.
3. **Numeric density per sentence**:
   - **Maximum 2 numeric values per sentence** in prose.
   - Never write 3+ numbers in one sentence and never write `"A at X, B at Y, and C at Z"` inline enumerations. Move multi-value lists to tables/figures or split across sentences.
4. **Abstract structure (<= 150 words, >= 3 paragraphs)**:
   - Strictly `<= 150 words` across **at least 3 short paragraphs**:
     - Paragraph 1: Research question (1-2 sentences, 0 numbers).
     - Paragraph 2: Core findings (**at most 5 numerical metrics total**: AUROC `0.7017` vs `0.6504`, `0/215`, `0.0%`, and `0.000`; `<= 2` per sentence).
     - Paragraph 3: What is NOT claimed (Tier-4 hypothesis scope, 0 numbers).
   - **Zero pipeline scale in the Abstract**: never mention row counts (`249,581`, `78,738`), database counts (`22/22`), or filter step counts (`354`, `319`, `50`, `34,623`, `1,177`, `96.6%`) in the Abstract.
5. **Zero repeated numeric tokens & no table restatement**:
   - Never restate table cells in prose. Cite the table instead. Its introduction is added by the build.
   - Never print the same distinctive measured statistic (decimal with >= 2 decimal places or distinctive cohort statistic) more than once across body prose paragraphs.
6. **Captions**: supplied by the build. Write none.
7. **Table cells (<= 10 words, no sentences)**:
   - Every table cell holds only values, labels, or `<= 10`-word phrases (guaranteed by `skill/report_tables.py`).
8. **Consolidated Limitations table (`Table 6b`)**:
   - All study limitations live in the single 3-column table `Limitation | Impact on interpretation | Resolution` (Table 6b). Section 5 prose never repeats the rows of `Table 6b`.

---

## 3. Zero Prompt Leakage and Strict Fact-Locking (Gates A, A2, A3, A6, D)
- **No leakage**: never emit `TODO`, `TBD`, `placeholder`, `word budget`, `Frame A/B/C`, `verified_facts`, `focus_pair_`, `comparator_`, `caveat_`, `nan`, Hangul/CJK, `||`, raw local paths (`experiment/tables/...`), prompt-constraint echoes (`exact tokens`, `invented comparators`), or self-referential comments (`in prose`, `table rows`, `build failure`).
- **Never copy a blueprint imperative**: the section blueprints below are instructions to the writer. Do what they say and write the finished sentence. No manuscript sentence may begin with `Contrast`, `Explain`, `Reconcile`, `Present`, `Describe`, `State that`, `State why`, `Note that`, `Open by`, `Close with`, `Cite Table`, `Cite Fig`, `Place`, or `Keep`, and none may say how many times something is to be cited. A reader must not be able to tell that a blueprint existed.
- **Labels sit inside sentences**: write `(Fig10)` or `(Table 4a)` inside the sentence that makes the claim. A label standing alone in front of a sentence, as in `(Table 4a) In 695 trials ...`, reads as editing residue and fails the build.
- **No filler**: never write a sentence whose only content is that a result matters or that the method worked. Convergence is a Tier 4 hypothesis, so it never "creates a hub" and an ablation never "confirms the design works".
- **Arabic numerals**: every data figure >= 13 and every decimal/percentage/count is written in Arabic numerals (`50`, `354`, `96.6%`, `0-6`, `0-100`). Never spell out numbers >= 13 or magnitude words (`hundred`, `thousand`), and never mix spelled-out numerals with Arabic numerals in the same sentence (write `11 ... and 3 ...`, never `Eleven ... and 3 ...`).
- **Exact notation**: ChEMBL potency is `pChEMBL = X` (never `p = X`). LINCS `0.000` is `null/zero` (never `negative`), which covers the three core pairs; the dropped `MIDAZOLAM + RISPERIDONE` measured `-0.1667`, so write that value. Star alleles escape asterisks (`CYP2B6\*6/\*6`, `UGT2B15\*2/\*2`). Multiplication uses spaced asterisks (`0.25 * S_PK`). Phenotypes are uppercase (`IM/NM`, `PM`, `UM`). INCB lists are `Yellow List` and `Green List` (never `Ladder`). Zero pipe characters `|` anywhere in your reply (`abs(log2FC)`, `inhibits`).
- **Evidence tiers**: Tier 1 (clinical labels/ClinPGx 1A-1B), Tier 2 (human in vitro < 10 uM, human `GDS5047`), Tier 3 (rodent GEO `GDS1608`, `GDS2815` -> MyGene orthologs), Tier 4 (AOP-Wiki, STRING, KEGG/Reactome, `S_conv`, FAERS disproportionality). Never inflate computational Tier-4 hypotheses into causal proof or prescribing advice.
- **Citations**: at least 15 inline bracketed citations (`[1]`, `[2, 3]`, `[23, 24]`) matching the 32 verbatim references (`[1]`-`[32]`, separated by blank lines). The reference list carries at least 5 verified clinical/PGx `PMID:` entries, and body prose carries none: a claim is cited by its bracketed number only, never by a parenthetical `(PMID: 12345678)`. Gate C20 fails any `PMID:` token outside the References block.
- **US English throughout**: every word of the manuscript, including table cells and figure captions, uses US spelling. Write `analyzed`, `metabolizer`, `compartmentalization`, `channeling`, `color`, `gray`, `labeled`, `modeled`, `prioritization`, `normalized`, `summarized`, `artifact`. British `-ise`/`-isation` forms and doubled-l forms (`analysed`, `metabolisers`, `colour`, `grey`, `labelled`, `modelled`) fail Gate C19.

---

## 4. Generation Parameters (adopted)
`model: solar-pro4`, `reasoning_effort: max` (default; overridable via `--reasoning-effort`, `off` omits it), `max_tokens` omitted (model default `128K` ceiling), `timeout: 1800`. The provider envelope is `512K` context and `128K` maximum output, and this frozen prompt is about `67.4K` tokens (`13%` of context), so deep structural analysis of the prompt fits with room to spare. Reasoning length never relaxes the output rules: whatever the reasoning budget, the prose must still obey each section's word band and the limit of 2 numeric values per sentence.

---

## 5. Output
- Prose only, in the document skeleton of the report schema.
- **Nothing follows `## References`.** Line 1 starts with `# `.
- Write NO provenance line, NO generation timestamp, NO model name and NO "edited by hand" notice. Line 2 of the manuscript is `## Abstract`.
<!-- SPEC:solar_report_instructions END -->

### 부록 Report Schema (`report_schema`)

<!-- SPEC:report_schema START -->
# Report Schema: `report/final_report.md` (14 Figures, 14 Compact Tables)

This schema aligns 1:1 with `skill/report_tables.py` and `skill/validate_and_build.py`.

---

## 0. Document Skeleton (Hard-Gated)
```
# <H1 title>                       <- line 1 starts with "# ", no spelled-out numbers
## Abstract                        <- <= 150 words, >= 3 paragraphs, zero pipeline scale
## 1. Introduction
## 2. Multi-Database Integration and Screening Pipeline
### 2.1 Registry, identity audit and database integration   <- Fig1, Fig2, Fig3, Tables 1a-1c
### 2.2 Evidence tiers and edge filtering                   <- Tables 2a-2b
### 2.3 Four-axis convergence scoring and circularity-free ablation <- Table 2c
## 3. Cohort-Wide Screening and Selection of Three Core Pairs <- Fig4, Fig5, Fig6, Fig7, Fig8, Tables 3a-3c
## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs
### 4.1 High-risk psychiatric co-medication: METHADONE + FLUOXETINE <- Fig9, Fig10
### 4.2 Cross-MIE convergence versus PK-sparing contrast: FENTANYL + BUPRENORPHINE
      versus FENTANYL + LORAZEPAM                                   <- Fig11
### 4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion <- Fig12, Fig13, Tables 4a-4b
### 4.4 Post-marketing FAERS stress test and GTEx spatial check     <- Fig14, Tables 5a, 6a
## 5. Limitations, Evidence Boundaries and Safety Scope             <- Table 6b
## References                      <- 32 verbatim entries [1]-[32], blank line between each; nothing after
```

Hard structural rules:
1. Line 1 starts with `# `. Exactly five numbered H2 sections (`## 1.` to `## 5.`), plus `## Abstract` and `## References`.
2. Every `(sub)section` holds at least one paragraph of prose.
3. Write no image line, caption, table or table marker.
4. Zero pipe characters `|` anywhere in your draft.
5. Write NO provenance line, NO generation timestamp, NO model name and NO "edited by hand" notice. The manuscript carries none: that evidence lives in `report/final_report_gate_log.txt`. The line after the H1 title is `## Abstract`.
6. Tables `3d` and `3e` are **retired** and replaced by `Fig8` and `Fig10`, and the Section 4.3 ClinPGx phenoconversion matrix and Open Targets panel table are replaced by `Fig13 Panel B` and `Fig12`. Section 4.3 therefore ships exactly two tables, numbered sequentially: Table `4a` (ClinicalTrials.gov exclusion audit) and Table `4b` (population allele prevalence, which appears in that table only). Never write `Table 3d`, `Table 3e`, `Table 4c` or `Table 4d`: those numbers do not exist, and table numbers run `1a` to `6b` with no gap. `Fig13` Panel B draws the modeled phenotype-shift arrows instead.

---

## 1. Figures and Tables Are Placed by the Build
Write prose only. The build inserts 14 captioned figures and 14 tables, each table under its own one-line introduction. Write no image line, caption, table, table marker, or sentence that only says what a table holds. Cite visuals inside the argument as `(Fig4)` or `(Table 3c)`.

What each table holds, so prose can cite it without repeating its cells:
- Table 1a (Section 2.1): Database provenance by functional group (22/22 usable; 249,554 integrated rows + 27 TWOSIDES rows = 249,581 total; BindingDB REST)
- Table 1b (Section 2.1): Verified INCB registry metadata (IDS code, Schedule, INN, PDF p., CID; no retrieval-date column)
- Table 1c (Section 2.1): Stage-0 INCB exclusion (35) and identifier-trap (6) audit
- Table 2a (Section 2.2): Edge definitions, Tiers 1-4, and portfolio roles
- Table 2b (Section 2.2): CTD noise filtering (96.6%) and GEO primary/sensitivity ortholog bridge
- Table 2c (Section 2.3): Plain-language scoring and cohort max-normalization rules for S_PK, S_PD_AOP, S_TX, S_ClinPGx, and composite S_conv
- Table 3a (Section 3): Stage-1 outcomes for 3 retained core pairs and 3 excluded pairs
- Table 3b (Section 3): Circularity-free ablation metrics and TWOSIDES published FAERS-derived DDI benchmark (2019 snapshot) AUROC
- Table 3c (Section 3): LOAO, 16-model grid, FAERS-restored, percentile, degree-OLS, joint degree+annotation OLS residuals, and degree-stratum null permutation sensitivity
- Table 4a (Section 4.3): ClinicalTrials.gov exclusion audit (695 trials, 292 co-use, 42.0%, 262 suicidality)
- Table 4b (Section 4.3): Population prevalence of CYP2B6\*6, UGT2B15\*2, CYP2D6\*10 and CYP2C19 PM+IM (CPIC, NCBI ALFA)
- Table 5a (Section 4.4): openFDA FAERS dual-universe ROR and Noren Omega (incl. rash control and the METHADONE + FLUOXETINE 'QT prolongation (supp.)' row)
- Table 6a (Section 4.4): GTEx v8 liver, CNS, and Heart_Left_Ventricle median TPM
- Table 6b (Section 5): Consolidated 3-column Limitations (`Limitation, Impact on interpretation, Resolution`)

---

## 3. Section-by-Section Fact & Constraint Checklist (Key-Value Bullets)
Original concise academic prose only, synthesized directly from SOURCE DATA (`verified_facts.json` digest + `experiment/tables/`) and the verbless `key: value` fact anchors below.

**Global sentence locks**: `<= 40` words/sentence (target `14-25`); zero `;` or clause-joining dashes (`—`, `–`, ` - `); max `2` numeric values/sentence; zero repeated distinctive statistics across body prose; zero table-cell restatement; US English only; declarative subject-first openings (zero blueprint imperatives).

> **HOW TO READ THE BULLETS BELOW — the two most common failures of this build.** Measured over one full `--until-pass` run: `21` semicolon/dash violations and `19` over-dense sentences, together `70%` of all readability failures.
>
> **1. The `;` in a bullet is an ITEM SEPARATOR, not prose punctuation.** `47%` of the bullets below contain one. A bullet is a packing list, not a sentence to copy. **Each `;`-separated item becomes its OWN sentence.** Never carry a `;` or a clause-joining dash into the manuscript — the gate rejects every one.
>
> **2. A bullet's numbers do NOT all belong in one sentence.** `14%` of the bullets below carry `3` or more values, and a sentence may hold at most `2`. Split by meaning until every sentence has `<= 2`. Splitting is always correct; dropping a value never is.
>
> Worked example — one dense bullet, written correctly as three sentences:
> `empirical_cyp2b6_cohorts` packs `179`, `4.5`, `439`, `421` and `1.93`. Write: *"CYP2B6\*6/\*6 methadone monotherapy involved 179 patients, with QTc prolongation at OR = 4.5. Mean QTc measured 439 ms in CYP2B6\*6/\*6 carriers versus 421 ms in non-\*6/\*6 carriers. An independent study found a 1.93-fold higher concentration-to-dose ratio."* Three sentences, `2`/`2`/`1` numbers, zero semicolons.

### Title & Abstract (`3` paragraphs, `<= 150` words total; **target `115`**)

> **ABSTRACT LENGTH — WRITE SHORT.** The hard ceiling is `150` words, but the ceiling is NOT the target. Aim at **`115` words** (`105-140` band). Two abstracts that passed every gate measured **`112`** and **`119`** words, laid out as `19/70/23` and `20/78/21` words across the three paragraphs. All `12` mandatory items fit in `112` words with `38` words to spare, so there is no need to crowd them.
>
> Running to `145-151` words is the single most common failure of this section: the draft spends its words on connective phrasing, hits the ceiling, and then silently drops a mandatory item — usually `lincs_null`, which sits last. **Write every mandatory item first, in short declarative sentences, and stop.** Never drop an item to save words; cut adjectives and connectives instead.
- **Title (`# ...`)**:
  - format: formal academic H1 on line 1; zero spelled-out numerals; zero provenance/timestamp line
- **Paragraph 1 (Research question; `1-2` sentences; `0` numbers)**:
  - core_question: multi-axis network convergence vs direct target overlap for INCB-controlled substances + psychiatric co-medications DDI prioritization
- **Paragraph 2 (Core results; `5-6` short sentences, ~`75-95` words; `<= 5` numbers total, `<= 2`/sent)**:
  - **ALL SIX sub-items below are mandatory and each needs its own sentence.** Do not merge items into dense clauses: merging is what pushes `lincs_null` out of the draft and fails Gate A4.
  - four_axes_once (sentence 1 plain list; zero summarizing apposition): `pharmacokinetic`, `pharmacodynamic-AOP`, `transcriptomic`, `clinical-pharmacogenomic` (mandatory tokens: `transcriptomic`, `pharmacogenomic`)
  - screening_and_named_pairs (all four pair names required; Gate A4): briefly state the top-candidate screening and pharmacological filtering step (filtering conflicted or unsupported top candidates, excluding data-driven rank-1 `MDMA + FLUOXETINE` for a PK-PD conflict) to retain `METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, and PK-sparing `FENTANYL + LORAZEPAM` (NEVER `"ranked above MDMA + FLUOXETINE"`, and ZERO pipeline-scale counts)
  - twosides_benchmark: `TWOSIDES` (published FAERS-derived DDI benchmark) -> higher AUROC for `S_conv` (`0.7017`) versus `S_base` (`0.6504`) (state `0.7017` and `0.6504` ONCE here; do NOT repeat them in Section 3, where only the DeLong `p = 4.015e-05` is stated)
  - ablation_share: circularity-free `S_indirect` ablation (never `S_conv` or four-axis score) -> `0/215` (`0.0%`) baseline-zero cross-MIE pairs in Top-50; sentence end with period; zero alternative count
  - rank_drivers: `PK` inhibition + `ClinPGx` in upper ranks (not cross-MIE alone)
  - lincs_null (**NEVER OMIT — the most frequently dropped item; Gate A4 fails without it**): non-neural `LINCS` concordance `0.000` (zero repeat of `0/215` or `0.000` in Sections 1-5). Write this sentence before trimming anything else; if the paragraph is long, shorten the other five sentences rather than cutting this one.
- **Paragraph 3 (Non-claims & scope; `1-2` sentences; `0` numbers)**:
  - scope_boundary: Tier-4 computational hypotheses for adverse-event prevention; non-claims: clinical synergy proof, validated antidotes, prescribing advice
- **Forbidden in Abstract**:
  - banned_counts: `249,554`, `249,581`, `78,738`, `22/22`, `354`, `319`, `50`, `34,623`, `1,177`, `96.6%`, `1,261`, `64`, `14`

### 1. Introduction (`3` paragraphs; `2-3` short sentences/para)
- **Para 1 (Clinical context & blind spots)**:
  - clinical_hazards: INCB-controlled opioids, benzodiazepines, stimulants + psychiatric co-medications -> respiratory depression, serotonin toxicity, QT prolongation
  - blind_spots: overlapping clinical-trial exclusion + genotype-dosing gaps `[17, 29, 30]` (strictly `[17, 29, 30]`; zero `[23, 24]`)
- **Para 2 (Baseline limitation)**:
  - baseline_gap: direct-target overlap (`S_base`) -> zero collapse on non-overlapping mechanisms; missed PK amplification + downstream pathway convergence
- **Para 3 (Two-stage design)**:
  - stage_1: cohort-wide screening + pharmacological filtering
  - stage_2: mechanistic, pharmacogenomic, pharmacovigilance deep dive
  - secondary_audit: automated interaction-mining failure modes
  - para_ending: 문단은 `secondary_audit` 문장으로 **끝낸다**. 뒤에 문장을 덧붙이지 않는다.
    - **DO NOT WRITE A SENTENCE ABOUT THIS RULE.** Section 1 carries no result value, no score, no rank and no count. That is achieved by *omitting* them, never by announcing the omission. Sentences such as `No quantitative result is previewed here.`, `Results are previewed in later sections.` or any phrasing built on *quantitative result* / *previewed* / *result preview* are specification leakage and are rejected by Gate A. The paragraph's last sentence is the `secondary_audit` sentence.

### 2. Multi-Database Integration and Screening Pipeline
- **2.1 Registry, identity audit and database integration** (`2` paragraphs; visuals: `Fig1`, `Fig2`, `Fig3`, `Table 1a`-`Table 1c`):
  - **Para 1 (Stage-0 funnel & screening cohort; `<= 2` numbers/sent)**:
    - step_1_sources: INCB `Yellow List` 65th ed. `[2]` + `Green List` 36th ed. `[3]` -> `354` unique entries -> `319` single PubChem CID entities `[5]` after non-entity exclusion (`Fig1` once; `Table 1b`, `Table 1c` ascending order; zero table reading guides)
    - step_2_survivors: dual mechanistic + `openfda.generic_name` clinical criteria -> `50` INCB substances
      - **내부 라벨 금지 (Gate A)**: `verified_facts.json`은 이 기준을 `Option 2 (openfda.generic_name)`로 키잉하지만, `Option 2`는 내부 키이지 본문 용어가 아니다. 본문은 라벨 없이 **기준 자체**(단일 PubChem CID + 기전 DB 지원 + 임상 DB 존재)만 서술한다. `Option 1`/`Option 2` 등 `Option <숫자>` 토큰은 게이트가 차단한다.
    - step_3_split (separate sentence strictly AFTER `50`, never merged with `50`): `17` Yellow List + `33` Green List substances
    - step_4_pool: + `14` psychiatric co-medications (`SSRI`, `SNRI`, `NDRI`, `TCA`, `FGA`, `SGA`) -> `64`-compound pool
    - step_5_pairs: `63`-gene CNS/PK panel -> `1,261` candidate pairs across `Yellow List x Green List` + `INCB x psychiatric` tracks (plain `x`, zero Unicode multiplication sign)
    - constraints: single `Fig1` citation (Gate C16); zero CTD, GEO, or `GDS5047` content (Gate A8)
  - **Para 2 (22-database integration & cross-source check)**:
    - db_linkage: all `22` queried databases (never `all 22/22`) via PubChem CID, UniProt `[4]`, MeSH, rsID -> four FAERS-free scoring axes + post-hoc validation (`Fig2`, `Table 1a` `[2-22, 31]`)
    - binding_sources: official BindingDB REST API (`getLigandsByUniprot`) across `10` UniProt targets `[7]`; compound-level scoring anchored to ChEMBL `[6]` + PubChem BioAssay `[5]`
    - cross_source_check: UniProt `P31645` (`SLC6A4`), `FLUOXETINE` via ChEMBL + BindingDB REST, shared primary source, identical `Kd = 0.81 nM` (zero `PMID:` token, Gate C20; zero bracketed citation in this sentence)
    - coverage_visual: single `Fig3` citation (per-compound record coverage)
    - constraints: zero DB error/failure/recovery history (`SOAP`, `HTTP 404`); zero CTD/GEO/`GDS5047` accounting
- **2.2 Evidence tiers and edge filtering** (`2` paragraphs; visuals: `Table 2a`, `Table 2b`):
  - **Para 1 (Tiering design principle; `1-2` sentences)**:
    - tier_principle: four pre-declared evidence tiers (`Table 2a`); source strength (clinical labels down to computational links) -> interpretive scope boundary
    - constraints: zero tier-by-tier enumeration; max ONE spaced `Tier N` token across Section 2.2 prose (Gate C21)
  - **Para 2 (CTD & GEO filtering; strictly `<= 2` sentences)**:
    - edge_filtering: CTD literature-to-experimental noise filtering `[8]` + GEO primary vs sensitivity cuts `[21]` (`Table 2b`); rodent-to-human ortholog bridge via MyGene.info `[22]`
    - dataset_split: human Tier-2 `GDS5047` vs rodent Tier-3 `GDS1608` and `GDS2815`
    - constraints: zero `Table 2b` numeric cell restatement; strictly `<= 2` sentences
- **2.3 Four-axis convergence scoring and circularity-free ablation** (`2` paragraphs; visual: `Table 2c`):
  - **Para 1 (`S_base` vs cohort-relative `S_conv`)**:
    - scale_contrast: integer `S_base` (`0-6` scale, never `0-5`) vs cohort-relative `0-100` axes (`Fig2`)
    - normalization_plain: cohort max-normalization in plain English (relative cohort evidence, not absolute clinical risk; cohort max = `100`, zero evidence = `0`; zero `norm(...)` code; zero repeat of `1,261`)
    - four_axes_roles: metabolic inhibition (`S_PK`), direct-target + downstream pathway convergence (`S_PD_AOP`), transcriptomic concordance (`S_TX`), pharmacogenomic + nervous-system network linkage (`S_ClinPGx`) -> weighted composite `S_conv` (`Table 2c`)
    - weights_sentence_1 (`<= 2` numbers; zero bracketed citations, Gate A6): `S_PD_AOP` largest (`0.30`) + `S_TX` smallest (`0.20`)
    - weights_sentence_2 (`<= 2` numbers; zero bracketed citations, Gate A6): `S_PK` (`0.25`) + `S_ClinPGx` (`0.25`); FAERS excluded from `S_ClinPGx` (Section 4.4 independence)
  - **Para 2 (Ablation, Open Targets scope, bias controls)**:
    - ablation_def: `S_indirect` -> direct overlap removed from Axis 2; weight redistributed across cross-MIE, STRING, pathways (declarative opening; never `Define S_indirect`)
    - open_targets_scope: `10` nervous-system, pain, and respiratory terms `[16]` (broader than psychiatry alone; Arabic `10`; zero `panel spans a panel`)
    - bias_controls: OLS regression residuals (target-degree product + total multi-database annotation density), annotation-stratified percentiles, degree-preserving null permutations

### 3. Cohort-Wide Screening and Selection of Three Core Pairs (`5` paragraphs; visuals: `Fig4`-`Fig8`, `Table 3a`-`Table 3c`)
- **Para 1 (Score distribution, ablation & TWOSIDES benchmark; `Fig4`, `Fig5`, `Table 3b`)**:
  - score_distribution: `S_base` zero-tie collapse vs continuous `S_conv` (`Fig4`)
    - **중의성 차단 (Gate A6)**: `S_base produced zero ties`로 쓰면 "타이가 하나도 없었다"로 읽혀 사실과 **정반대**가 된다(실제: `726 of 1,261` 쌍, `57.6%`가 0점에서 동점이라 순위를 매길 수 없음). `produced/yielded/had/showed/generated zero ties` 형태는 게이트가 차단한다. 권장 문형: `S_base tied 726 pairs at zero (57.6%) and could not rank them, whereas S_conv produced a continuous ranking.` (`Fig4` 캡션의 `orange marks zero ties`는 범례 라벨이므로 허용)
  - ablation_finding: circularity-free `S_indirect` -> upper ranks carried by `PK` inhibition + `ClinPGx` (not cross-MIE alone)
  - twosides_benchmark: `TWOSIDES` `[31]` as published FAERS-derived DDI benchmark (2019 snapshot) -> higher AUROC for `S_conv` vs `S_base` (`Fig5`, `Table 3b`), confirmed by DeLong `p = 4.015e-05` (do NOT repeat `0.7017` or `0.6504` from the Abstract)
- **Para 2 (Sensitivity, FAERS leakage & annotation/degree bias audit; `Fig6`, `Fig7`, `Table 3c`; `<= 1` citation each)**:
  - sensitivity: GEO sensitivity cuts (`Table 2b`) + weight perturbations -> global rank stability, local Top-50 reshuffling (`Fig6`)
  - faers_leakage: FAERS exclusion from `S_ClinPGx` -> `FENTANYL + MIDAZOLAM` rank `117` -> `256` (`Table 3c`)
  - degree_corr_raw: untransformed target-degree product vs `S_conv` -> `Spearman = 0.7342` (zero figure/table label)
  - degree_corr_log: log-rescaled correlation in `Fig7` Panel A -> `0.795` (zero `Table 3c` or `Fig6` citation)
  - excess_convergence: OLS residuals + annotation-stratified percentiles + degree-preserving null permutations -> excess convergence for `METHADONE + FLUOXETINE` and `FENTANYL + BUPRENORPHINE` above degree and annotation expectations
  - bipartite_rewiring: bipartite degree-preserving target rewiring -> PD specificity (`FENTANYL + BUPRENORPHINE`) vs multi-axis PK + ClinPGx amplification (`METHADONE + FLUOXETINE`)
  - zero_target_stratum: `FENTANYL + LORAZEPAM` in `355`-pair zero-target stratum (zero mapped human Tier-2 `GABRA` assays; six unfiltered CTD records); **the `355`-pair stratum placed all but one PAIR outside the Top-50** (zero `354` in prose); structural Tier-2 missingness vs UGT PK-sparing
    - **지시 대상 고정 (Gate A6)**: `all but one`은 **`355`쌍 층위의 통계**다. 주어는 반드시 `the 355-pair zero-target stratum`이고 세는 단위는 `pair`다. `rank`로 쓰면 `FENTANYL + LORAZEPAM`의 민감도 모델 순위(`Table 3c`: `335`–`1191`) 이야기로 읽히는데 그 순위는 **전부** Top-50 밖이므로 문장이 거짓이 된다. `355`를 같은 문장에 반드시 남긴다(분모 없는 `all but one`은 게이트가 차단한다). 권장 문형: `FENTANYL + LORAZEPAM sat in the 355-pair zero-target stratum with no mapped human Tier-2 GABRA assays, and that stratum placed all but one pair outside the Top-50.`
  - constraints: zero numeric cell restatement from `Table 3a`/`3b`/`3c` (`0.5557`, `31.762`, `10.096`, `0.0137`, `0.0170`)
- **Para 3 (Two-axis descriptive landscape; `Fig8`)**:
  - landscape: descriptive `S_PK` vs `S_PD_AOP` map (`Fig8` once, opening sentence); dual-positive share `43/50` of Top-50 ranks
  - zero_contrast: `FENTANYL + LORAZEPAM` (both-zero from `0` measured Tier-2 edges) vs `FENTANYL + BUPRENORPHINE` (`S_PK = 0.0` from absent CYP/transporter inhibition)
  - forbidden: `2 x 2`, `2 by 2`, antagonism quadrant naming, repeat of `1,261`
- **Para 4 (Pharmacological filtering of 3 excluded candidates; fixed order)**:
  - excluded_1: rank-1 `MDMA + FLUOXETINE` -> PK-PD conflict (fluoxetine SERT blockade vs SERT-dependent MDMA neurotoxicity); period before next pair; zero `66.246` alongside `METHADONE + FLUOXETINE`
  - excluded_2: `PHENTERMINE + FLUVOXAMINE` -> experimental CTD filter `3` -> `0` edges; collapsed mechanistic support (zero figure/table label; zero `2.358`, `512`)
  - excluded_3: `MIDAZOLAM + RISPERIDONE` -> non-neural LINCS concordance `-0.1667` (exact `-0.1667`, never `null`/`0.000`, Gate C17); zero validated antagonism comparator
- **Para 5 (Three retained core pairs; `Table 3a`)**:
  - selection_rationale (formal academic register; zero colloquial slot phrasing): `METHADONE + FLUOXETINE` over `FENTANYL + FLUOXETINE` -> **to avoid over-representing fentanyl among the three core pairs** + triple-CYP inhibition linked to clinical QT-prolongation and serotonin-toxicity cohorts
    - **방향 고정 (Gate A6)**: 펜타닐은 이미 Core 1(`FENTANYL + BUPRENORPHINE`)과 Core 3(`FENTANYL + LORAZEPAM`)로 3쌍 중 2쌍을 차지한다. 따라서 근거는 **과다대표 회피(avoid over-representing)** 방향으로만 쓴다. `fentanyl ... underrepresented` / `under-represented ... fentanyl`처럼 과소대표로 쓰면 `FENTANYL + FLUOXETINE`을 **채택할** 이유가 되어 결론과 정반대가 되므로 게이트가 차단한다. 권장 문형: `METHADONE + FLUOXETINE was selected over FENTANYL + FLUOXETINE to avoid over-representing fentanyl among the three core pairs, and because triple-CYP inhibition links to QT-prolongation and serotonin-toxicity cohorts.`
  - core_set: `METHADONE + FLUOXETINE`, direction-agnostic `FENTANYL + BUPRENORPHINE`, PK-sparing `FENTANYL + LORAZEPAM` (`Table 3a`)

### 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs
- **4.1 `METHADONE + FLUOXETINE`** (`3` paragraphs; visuals: `Fig9`, `Fig10`):
  - **Para 1 (Hepatic CYP inhibition & clinical anchors)**:
    - network_pk: four-layer node-edge network (`Fig9`) -> core drugs, PK enzymes/transporters, PD/AOP targets, convergent outcomes; solid Tier 1-2 `pChEMBL`-weighted fluoxetine edges to `CYP2D6`, `CYP2C19`, `CYP3A4` `[6]`; dashed methadone substrate edges (incl. `CYP2B6` S-methadone bottleneck)
    - clinical_anchors: elevated `(R)`-methadone in `7` maintained patients `[23]`; long-QT over-representation of both drugs in `6,790` psychiatric inpatients `[24]` (bracketed citations only; zero `PMID:` tokens, Gate C20)
  - **Para 2 (Distributional `ABCB1` & PD/AOP convergence)**:
    - abcb1_role: methadone `ABCB1` inhibition (`pChEMBL = 5.1`) -> CNS-enriched efflux transporter (`Table 6a`), distributional effect distinct from metabolic phenoconversion
    - pd_aop_convergence: shared `KCNH2` + `OPRK1` Tier 1-2 edges + `SLC6A4`, `HTR2A`, AOP key events `[9]`, KEGG/Reactome `[12, 13]`, dashed STRING PPI arcs `[11]` -> convergence on QT prolongation + serotonin toxicity (`Fig9`)
    - wording_locks: `dashed` STRING PPI arcs (never `dotted`); `converge on`/`point toward` (never `drift toward`)
  - **Para 3 (`14`-partner mitigation contrast; `Fig10`; `<= 6` sentences, mean `>= 12` words/sent per Gate C22, `<= 2` numbers/sent)**:
    - cyp2b6_bottleneck_opening: simultaneous fluoxetine inhibition of `CYP2D6`, `CYP2C19`, `CYP3A4` (`Fig10` Panel A, sole `Fig10` citation in Para 3, inside sentence; zero meta-sentence on omitted values) -> oxidative clearance load shift onto `CYP2B6` (**`no CYP2B6 inhibition below 10 uM` in ChEMBL** — 효소명 `CYP2B6`를 반드시 명시) -> `CYP2B6\*6/\*6` 유전적 병목(4.3절)으로 이어지는 연결을 **만든다**; zero `"no open CYP route"` claim
      - **DO NOT WRITE A SENTENCE ABOUT THIS LINK.** 연결은 `CYP2B6`라는 **효소명을 적는 것만으로** 성립하고, 4.3절이 그 이름을 받아 이어간다. `creating an explicit forward link to the CYP2B6\*6/\*6 genetic bottleneck in Section 4.3` 처럼 **문서가 제 구성을 해설하는 문장은 사양 누출**이며 Gate A가 차단한다(`explicit forward link`, `forward link to`). 권장 문형: `Simultaneous fluoxetine inhibition of CYP2D6, CYP2C19, and CYP3A4 shifted oxidative clearance load onto CYP2B6, where fluoxetine showed no inhibition below 10 uM in ChEMBL (Fig10 Panel A).` — 4.3절은 이 `CYP2B6`를 그대로 받아 `CYP2B6\*6/\*6`로 시작한다.
      - **효소명 생략 금지**: `as fluoxetine showed no inhibition below 10 uM in ChEMBL`처럼 효소명을 빼면 **플루옥세틴이 아무 억제도 하지 않는다**는 뜻으로 읽혀 같은 문장 앞의 `CYP2D6`/`CYP2C19`/`CYP3A4` 삼중 억제 서술과 정면 충돌한다. 반드시 `no CYP2B6 inhibition below 10 uM`로 효소를 한정한다.
    - partner_pk_split: `0` of `14` psychiatric partners free of PK edge (`11` CYP inhibition, `3` `ABCB1` efflux only; consistent Arabic `11` and `3`, never `"Eleven ... and 3 ..."`; never `"free of a CYP inhibition edge"`)
      - **2문장으로 분할 (Gate F: 문장당 숫자 `2`개)**: `14`·`11`·`3`을 한 문장에 넣으면 숫자 `3`개로 실패한다. 권장: `None of the 14 psychiatric partners lacked a PK edge. Across those partners, 11 showed CYP inhibition and 3 showed ABCB1 efflux only.` (숫자 `1`/`2`개) — 두 번째 문장을 숫자로 시작하지 말 것.
    - escitalopram_contrast: `ESCITALOPRAM` sole partner lower across PK, PD, ClinPGx (`rank 168`, zero `168/1,261`; `S_conv = 29.934`, `S_PK = 15.385`); vs `SERTRALINE` (fluoxetine-level PK burden)
      - **귀속 고정 (수치 오귀속 방지)**: `rank 168`, `S_conv = 29.934`, `S_PK = 15.385`는 **모두 `ESCITALOPRAM`의 값**이다. `SERTRALINE`의 `S_PK`는 `73.077`이며 본문에 쓰지 않는다. 두 약물을 한 문장에 넣을 때 **대명사(`Its S_PK`, `its`)로 받지 말고 약물명을 반복**한다. 최근접 선행사 규칙 때문에 `... SERTRALINE showed fluoxetine-level PK burden. Its S_PK was 15.385.`는 `15.385`를 `SERTRALINE`에 붙여 **사실 오류**가 된다. 권장 문형(**문장당 숫자 `2`개 상한을 지켜 2문장으로 분할**): `ESCITALOPRAM ranked 168 and reached S_conv = 29.934. ESCITALOPRAM carried S_PK = 15.385, whereas SERTRALINE carried a fluoxetine-level PK burden.` — 한 문장에 `168`·`29.934`·`15.385`를 모두 넣으면 Gate F(`max 2 numbers/sentence`)에서 실패한다.
    - escitalopram_faers: `METHADONE + ESCITALOPRAM` all-reports FAERS `396` co-exposures `[18]` -> sparse, non-evaluable for safety (never `"safer"`)
    - cross_track_closer: lower-burden partners across both tracks -> PK edge removal, intact receptor-level liability
- **4.2 `FENTANYL + BUPRENORPHINE` versus `FENTANYL + LORAZEPAM`** (`3` paragraphs; visual: `Fig11`):
  - **Para 1 (Bidirectional cross-MIE for `FENTANYL + BUPRENORPHINE` ONLY; do NOT place `[25]` or `[26]` here)**:
    - network_pd: `FENTANYL + BUPRENORPHINE` in `Fig9` -> dense Tier 1-2 solid edges on `OPRM1`, `OPRK1`, `OPRD1`, `KCNH2` -> respiratory depression + QT prolongation; `S_PK = 0.0`
    - bidirectionality: full agonist + partial agonist/antagonist -> bidirectional interaction (respiratory/QT deepening vs analgesia blunting); direction undetermined (absent shared L1000 profiles)
  - **Para 2 (PK-sparing benzodiazepine contrast: `MIDAZOLAM` vs `LORAZEPAM` + clinical anchors `[25]` and `[26]`; `< 40` words/sent, `<= 2` numbers/sent, zero dashes; pharmacology only, zero line styles as mechanisms)**:
    - point_0_clinical_anchors: place `[25]` (Bailey 1990) HERE in Para 2, NEVER in Para 1, and describe `[25]` explicitly as a **`prospective sedation study`** (NEVER `"observational data"`) documenting frequent hypoxemia and apnea with fentanyl plus midazolam sedation (zero causal verbs); pair with the observational cohort showing elevated overdose risk `HR = 6.98` in `37,879` Medicare beneficiaries under concurrent opioid-benzodiazepine use `[26]` (bracketed citations only; zero `PMID:` tokens)
    - point_1_midazolam: `FENTANYL + MIDAZOLAM` -> `CYP3A4` inhibition (`pChEMBL = 7.3` `[6]`)
    - point_2_lorazepam: `LORAZEPAM` -> `UGT2B15`-mediated glucuronidation (`UGT2B15\*2/\*2` `0.58`-fold clearance reduction `[27]`) + cimetidine does not inhibit lorazepam glucuronidation (`UGT2B15`), leaving lorazepam clearance unchanged `[28]` -> PK-sparing link in `Fig9` (spelling: `glucuronidation`; the cimetidine sentence names glucuronidation or `UGT2B15`. it may name a `CYP` only to negate or contrast it ("a broad CYP inhibitor, did not alter lorazepam glucuronidation"). cimetidine inhibits CYPs, so it is never "CYP-sparing" and never "spares its CYP metabolism": what is spared is lorazepam, whose glucuronidation route carries no CYP step)
    - point_3_contrast: lorazepam substitution for midazolam -> CYP PK-amplification removal; vs Core Pair 1 (`FENTANYL + BUPRENORPHINE`) with zero baseline PK term
    - point_4_gabra1: lorazepam `GABRA1` link -> Tier-4 CTD-only edge (absent Tier-2 human binding assays)
  - **Para 3 (Intact receptor liability & null LINCS; `Fig11`)**:
    - receptor_boundary: intact opioid-benzodiazepine receptor-level respiratory depression -> mechanistic contrast, never `"safe alternative"`
    - lincs_null: null AOP-by-LINCS concordance across all three core pairs (`Fig11` Panel B `[10]`) -> non-neural cancer lines (`A549`, `VCAP`, `MCF7`)
- **4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion** (`4` paragraphs in fixed order `Fig12` -> `Fig13`; visuals: `Fig12`, `Fig13`, `Table 4a`, `Table 4b`; never `Table 4c` or `Table 4d`):
  - **Para 1 (Open Targets panel check & double blind spot; `Fig12`, `Table 4a`; exactly `4` sentences)**:
    - ot_check: Open Targets -> `63`-gene panel-background consistency check (`Fig12` `[16]`, `0/10` significant due to pre-declared network genes)
    - ot_range: eight finite panel ORs `0.275` to `1.467`; opioid use disorder + respiratory depression `n.d.` (never `"insufficient disease-gene associations"`)
    - psych_linkage: DailyMed labels `[20]`, CTD `[8]`, ClinicalTrials.gov exclusions `[17]` (`Table 4a`)
    - double_blind_spot: trial-exclusion gap + phenoconversion matrix -> two independent evidence blind spots on same co-exposed patients (never `"compounding risk beyond either mechanism alone"`)
    - constraints: zero `Fig13`, zero Tier-4 caveat, zero population prevalence
  - **Para 2 (ClinPGx phenoconversion, empirical `CYP2B6` cohorts & Tier-4 disclaimer; `Fig13`; `<= 2` numbers/sent)**:
    - phenoconversion_cells: `METHADONE` rows under `FLUOXETINE` (never fentanyl under midazolam) -> modeled shifts across `CYP2D6`, `CYP2C19`, `CYP3A4`; notation `IM/NM -> PM` + `UM -> IM` (Gate C8); **표현형이 전환되는 셀은 `9`개** (`CYP2D6`·`CYP2C19`·`CYP3A4` 각 `3`개) `[14, 15]` (`Fig13` Panel B, sole `Fig13` label)
      - **귀속 고정 (Gate A6)**: `9` phenoconversion cells 가 **전환 셀의 수**이고, `Fig13` Panel B 의 화살표 수와 일치한다. `6 unique pharmacogenes` / `216 allele-annotation rows` 는 **ClinPGx 매트릭스 전체**(`CYP2B6`, `OPRM1`, `SLC6A4` 포함, 56행)의 회계이지 phenoconversion 의 근거가 아니다. 둘을 한 문장에 묶어 `216 allele-annotation rows supported these phenoconversion ...` 처럼 쓰면 **근거를 부풀리는 서술**이 되어 게이트가 차단한다. 매트릭스 회계를 쓰려면 Gate A7에 따라 별도 문장에서 한 번만, 전체 매트릭스의 규모로 쓴다. 권장 문형: `Nine phenoconversion cells converted metabolic phenotypes under fluoxetine co-exposure, three each in CYP2D6, CYP2C19, and CYP3A4 [14, 15].`
      - `phenoconversion conversions` 처럼 같은 어근을 겹쳐 쓰지 않는다 (`phenoconversion cells` 또는 `these phenotype conversions`).
    - clinpgx_levels: ClinPGx `Level 3` (`CYP2D6`, `CYP3A4`), `Level 4` (`CYP2C19`)
    - gate_c5_disclaimer (ONCE in Para 2 only; 1-2 adjacent sentences): mandatory anchor phrases `"Tier 4 phenoconversion hypotheses"` (or `"hypothesis"`) + `"no measured clinical CYP2B6-by-SSRI interaction"`
    - empirical_cyp2b6_cohorts (short sentences, `<= 2` numbers each): `CYP2B6\*6/\*6` methadone monotherapy -> `179` patients, QTc prolongation `OR = 4.5`, stronger `(S)`-methadone hERG block `[29]`; mean QTc `439 ms` vs `421 ms` in `non-\*6/\*6` (`Panel A`, zero repeat of `Fig13`); independent `1.93`-fold higher concentration-to-dose ratio `[30]`
    - constraints: zero observed-patient narration (`In one patient`, `converge on the same individual`); zero panel-split/arrow-count restatement; zero stair/step/rung/Ladder metaphors; zero prevalence
  - **Para 3 (Stereoselectivity & active metabolites; exactly `3` short sentences; zero figure, table, Tier-4 caveat, prevalence)**:
    - stereo_1: `(R)`-methadone `OPRM1` analgesia via `CYP2C19`/`CYP2D6` vs `(S)`-methadone `3.5`-fold stronger hERG block via `CYP2B6` `[23, 29]`
    - stereo_2: fluoxetine active metabolite `norfluoxetine`, `7-15`-day half-life (words, zero LaTeX subscript) -> sustained post-discontinuation pan-CYP inhibition
    - stereo_3: buprenorphine metabolite `norbuprenorphine` -> `ABCB1` efflux substrate, expected limited CNS entry (zero permeability or concentration magnitude)
  - **Para 4 (Background population prevalence; `Table 4b`; `1-2` sentences)**:
    - prevalence_point: four pharmacogenetic variants common rather than rare -> population-level inter-individual adverse-event variation (`Table 4b`)
    - constraints: zero `Fig13`, zero Tier-4 caveat, zero Para 2 or `Table 4b` cell restatement
- **4.4 Post-marketing FAERS stress test and GTEx spatial check** (`2` paragraphs; visuals: `Fig14`, `Table 5a`, `Table 6a`):
  - **Para 1 (Independent FAERS check, TWOSIDES & Independent Action; `Fig14`, `Table 5a`; `<= 2` numbers/sent)**:
    - independent_test: FAERS exclusion from Stage 1 -> independent openFDA FAERS `[18]` post-hoc stress test via Noren Omega `[1]` (`Fig14`, `Table 5a`)
    - rash_control (one integrated sentence): `3/3` estimable class-restricted core pairs + `4/4` all-reports rows -> `rash` negative-control pass (`3/3` and `4/4` once; zero `3/4 overall`); `PHENTERMINE + FLUVOXAMINE` zero class-restricted co-exposed reports (non-estimable)
      - **과잉 해석 금지 (Gate A6)**: 통과한 `rash` 음성 대조군은 상호작용 신호가 기대되지 않는 사건에서의 **위양성 상한(false-positive bound)**일 뿐이다. assay나 Omega 추정량을 확정하지 않는다. `confirming (successful) assay validation`, `validating the Omega metric`, `successful validation` 계열 문구는 게이트가 차단한다. 권장 문형(**문장당 숫자 `2`개 상한 때문에 반드시 2문장으로 분할**): `The rash negative control passed on 3 of 3 estimable class-restricted core pairs. It also passed on 4 of 4 all-reports rows, bounding the false-positive rate of the disproportionality estimates.` — `3 of 3`와 `4 of 4`를 한 문장에 넣으면 숫자 `4`개가 되어 Gate F에서 실패한다. (상위 bullet의 `one integrated sentence`보다 이 분할 규칙이 우선한다.)
      - **`licensed comparison` 금지 (Gate A)**: class-restricted 열을 쓰는 이유는 **적응증·동시보고 channeling 때문에 all-reports Omega가 오염되기 때문**이다. 이 사유를 서술하고, `the licensed comparison`처럼 사양의 허가 어휘를 본문에 쓰지 않는다.
    - class_restricted_outcomes (`Table 5a`): `no super-additivity` in spontaneous reports for `FENTANYL + BUPRENORPHINE` respiratory depression (zero clinical safety claim); lower reporting for `FENTANYL + LORAZEPAM` (no unmeasured partner comparison); sparse serotonin-syndrome reports for `METHADONE + FLUOXETINE`, where **QT prolongation disproportionality shifted direction by comparator universe** (use that direct phrasing; NEVER write `"confirming comparator-dependent signaling"` AND NEVER contradict the finding with `"was not confirmed"`)
    - five_qt_metrics (each once across short sentences): SRI-restricted `Omega025 = -2.954`; opioid-agonist `Omega025 = +1.337` + all-reports `Omega025 = +0.266`; `TWOSIDES` (published FAERS-derived DDI benchmark, 2019 snapshot) QT prolongation `PRR = 20.0` + torsade de pointes `PRR = 100.0` `[31]`
    - twosides_and_ia: `TWOSIDES` published FAERS-derived DDI benchmark (2019 snapshot) `[31]` direction/order alignment (subordinate to class-restricted Omega); Independent Action (`EA + EB - EA * EB`) indeterminacy -> absent shared-cohort absolute risks beyond spontaneous reports + SIDER 4.1 `[32]` (`Table 6b`)
  - **Para 2 (GTEx v8 spatial check; `Table 6a`; strictly `2` sentences max)**:
    - gtex_compartmentalization: GTEx v8 `[19]` aggregate hepatic PK + neural PD compartmentalization with exceptions (`ABCB1` CNS-enriched, `17/51` PD genes non-CNS-enriched, `Table 6a`)
    - gtex_kcnh2: high `Heart_Left_Ventricle` `KCNH2` expression vs liver -> rationale for null LINCS concordance in non-neural/non-cardiac cancer lines (`Table 6a`)
    - constraints: strictly `2` sentences max; zero `Table 6a` cell restatement; zero overclaiming closers (`segregate as expected`, `validates the mechanistic separation`)

### 5. Limitations, Evidence Boundaries and Safety Scope (`2` paragraphs; visual: `Table 6b`)
- **Para 1 (Three automated-mining failure modes; zero repeated stats; single `Table 6b` citation, zero row restatement)**:
  - mode_1: direction blindness (`MDMA + FLUOXETINE` top rank despite counteracting SERT blockade) -> mechanism-sign verification requirement
  - mode_2: assay-context mismatch (non-neural cancer lines -> null LINCS concordance) -> tissue-matched validation requirement
  - mode_3: base-rate + channeling illusions (inflated all-reports FAERS ROR vs class-restricted Omega) -> reference-universe controls requirement
  - constraint: never `"validates the selection process"`
- **Para 2 (Tier-4 safety scope; consolidated into ONE concise sentence, ~`30-38` words, `<= 40` words)**:
  - scope: combine the Tier-4 non-claim disclaimer and validation prerequisite into **a single clean sentence** with zero repeated prescribing-advice phrasing (e.g., public-data Tier-4 computational hypotheses serve adverse-event prevention only rather than clinical synergy proof, dosing guidance, validated antidotes, or prescribing advice, requiring targeted experimental and clinical cohort validation before clinical application)

### References (Verbatim `[1]`-`[32]`, blank line between every entry, nothing after)
```
[1] Noren GN, Sundberg R, Bate A, Edwards IR. A statistical methodology for drug-drug interaction surveillance. Stat Med. 2008;27(16):3057-3070. https://doi.org/10.1002/sim.3247

[2] International Narcotics Control Board. Yellow List: List of Narcotic Drugs under International Control. 65th ed. Vienna: INCB. https://www.incb.org/incb/en/narcotic-drugs/Yellowlist/yellow-list.html

[3] International Narcotics Control Board. Green List: List of Psychotropic Substances under International Control. 36th ed. Vienna: INCB. https://www.incb.org/incb/en/psychotropics/green-list.html

[4] UniProt Consortium. UniProt: the Universal Protein Knowledgebase in 2023. Nucleic Acids Res. 2023;51(D1):D523-D531. https://doi.org/10.1093/nar/gkac1052. Accessed 2026-12-14.

[5] Kim S, Chen J, Cheng T, et al. PubChem 2023 update. Nucleic Acids Res. 2023;51(D1):D1373-D1380. https://doi.org/10.1093/nar/gkac956. Accessed 2026-12-14.

[6] Zdrazil B, Felix E, Hunter F, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180-D1192. https://doi.org/10.1093/nar/gkad1004. Accessed 2026-12-14.

[7] BindingDB. Binding affinity database, official REST API (/rest/getLigandsByUniprots). https://bindingdb.org. Accessed 2026-12-14.

[8] Davis AP, Wiegers TC, Johnson RJ, Sciaky D, Wiegers J, Mattingly CJ. Comparative Toxicogenomics Database (CTD): update 2023. Nucleic Acids Res. 2023;51(D1):D1257-D1262. https://doi.org/10.1093/nar/gkac833. Accessed 2026-12-14.

[9] AOP-Wiki. Adverse Outcome Pathway knowledge base, OECD and US EPA. https://aopwiki.org. Accessed 2026-12-14.

[10] Subramanian A, Narayan R, Corsello SM, et al. A Next Generation Connectivity Map: L1000 Platform and the First 1,000,000 Profiles. Cell. 2017;171(6):1437-1452.e17. https://doi.org/10.1016/j.cell.2017.10.049

[11] Szklarczyk D, Kirsch R, Koutrouli M, et al. The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest. Nucleic Acids Res. 2023;51(D1):D638-D646. https://doi.org/10.1093/nar/gkac1000. Accessed 2026-12-14.

[12] Kanehisa M, Furumichi M, Sato Y, Ishiguro-Watanabe M, Tanabe M. KEGG: integrating viruses and cellular organisms. Nucleic Acids Res. 2021;49(D1):D545-D551. https://doi.org/10.1093/nar/gkaa970. Accessed 2026-12-14.

[13] Milacic M, Beavers D, Conley P, et al. The Reactome Pathway Knowledgebase 2024. Nucleic Acids Res. 2024;52(D1):D672-D678. https://doi.org/10.1093/nar/gkad1025. Accessed 2026-12-14.

[14] Whirl-Carrillo M, Huddart R, Gong L, et al. An Evidence-Based Framework for Evaluating Pharmacogenomics Knowledge for Personalized Medicine. Clin Pharmacol Ther. 2021;110(3):563-572. https://doi.org/10.1002/cpt.2350

[15] ClinPGx. Pharmacogenomics knowledge resource, successor to PharmGKB. https://www.clinpgx.org. Accessed 2026-12-14.

[16] Ochoa D, Hercules A, Carmona M, et al. The next-generation Open Targets Platform: reimagined, redesigned, rebuilt. Nucleic Acids Res. 2023;51(D1):D1353-D1359. https://doi.org/10.1093/nar/gkac1046. Accessed 2026-12-14.

[17] ClinicalTrials.gov. National Library of Medicine (US), API version 2. https://clinicaltrials.gov/data-api/api. Accessed 2026-12-14.

[18] openFDA. US Food and Drug Administration Adverse Event Reporting System, drug/event endpoint. https://open.fda.gov/apis/drug/event/. Accessed 2026-12-14.

[19] GTEx Consortium. The GTEx Consortium atlas of genetic regulatory effects across human tissues. Science. 2020;369(6509):1318-1330. https://doi.org/10.1126/science.aaz1776

[20] DailyMed. National Library of Medicine (US) structured product labels, REST API version 2. https://dailymed.nlm.nih.gov/dailymed/. Accessed 2026-12-14.

[21] Barrett T, Wilhite SE, Ledoux P, et al. NCBI GEO: archive for functional genomics data sets--update. Nucleic Acids Res. 2013;41(D1):D991-D995. https://doi.org/10.1093/nar/gks1193. Datasets GDS1608, GDS2815 and GDS5047 accessed 2026-12-14.

[22] Xin J, Mark A, Afrasiabi C, et al. High-performance web services for querying gene and variant annotation. Genome Biol. 2016;17(1):91. https://doi.org/10.1186/s13059-016-0953-9. MyGene.info accessed 2026-12-14.

[23] Eap CB, Bertschy G, Powell K, Baumann P. Fluvoxamine and fluoxetine do not interact in the same way with the metabolism of the enantiomers of methadone. J Clin Psychopharmacol. 1997;17(2):113-117. https://doi.org/10.1097/00004714-199704000-00010. PMID: 10950475.

[24] Girardin FR, Gex-Fabry M, Berney P, Shah D, Gaspoz JM, Dayer P. Drug-induced long QT in adult psychiatric inpatients: the 5-year cross-sectional ECG Screening Outcome in Psychiatry study. Am J Psychiatry. 2013;170(12):1468-1476. https://doi.org/10.1176/appi.ajp.2013.12060860. PMID: 24306340.

[25] Bailey PL, Pace NL, Ashburn MA, Moll JW, East KA, Stanley TH. Frequent hypoxemia and apnea after sedation with midazolam and fentanyl. Anesthesiology. 1990;73(5):826-830. https://doi.org/10.1097/00000542-199011000-00005. PMID: 2122773.

[26] Lo-Ciganic WH, Hincapie-Castillo J, Wang T, Ge Y, Jones BL, Huang JL, et al. Dosing profiles of concurrent opioid and benzodiazepine use associated with overdose risk among US Medicare beneficiaries: group-based multi-trajectory models. Addiction. 2022;117(7):1982-1997. https://doi.org/10.1111/add.15857. PMID: 35224799.

[27] Chung JY, Cho JY, Yu KS, Kim JR, Jung HR, Lim KS, et al. Effect of the UGT2B15 genotype on the pharmacokinetics, pharmacodynamics, and drug interactions of intravenous lorazepam in healthy volunteers. Clin Pharmacol Ther. 2005;77(6):486-494. https://doi.org/10.1016/j.clpt.2005.02.006. PMID: 15961980.

[28] Patwardhan RV, Yarborough GW, Desmond PV, Johnson RF, Schenker S, Speeg KV. Cimetidine spares the glucuronidation of lorazepam and oxazepam. Gastroenterology. 1980;79(5 Pt 1):912-916. https://pubmed.ncbi.nlm.nih.gov/6106621/. PMID: 6106621.

[29] Eap CB, Crettol S, Rougier JS, Schläpfer J, Sintra Grilo L, Déglon JJ, et al. Stereoselective block of hERG channel by (S)-methadone and QT interval prolongation in CYP2B6 slow metabolizers. Clin Pharmacol Ther. 2007;81(5):719-728. https://doi.org/10.1038/sj.clpt.6100120. PMID: 17329992.

[30] Kringen MK, Chalabianloo F, Bernard JP, Bramness JG, Molden E, Høiseth G. Combined Effect of CYP2B6 Genotype and Other Candidate Genes on a Steady-State Serum Concentration of Methadone in Opioid Maintenance Treatment. Ther Drug Monit. 2017;39(5):550-555. https://doi.org/10.1097/FTD.0000000000000437. PMID: 28723731.

[31] Tatonetti NP, Ye PP, Daneshjou R, Altman RB. Data-driven prediction of drug effects and interactions. Sci Transl Med. 2012;4(125):125ra31. https://doi.org/10.1126/scitranslmed.3003377. PMID: 22422992. TWOSIDES release effect_nsides-2019-11-13, https://nsides.io/, queried 2026-12-14.

[32] Kuhn M, Letunic I, Jensen LJ, Bork P. The SIDER database of drugs and side effects. Nucleic Acids Res. 2016;44(D1):D1075-D1079. https://doi.org/10.1093/nar/gkv1075. https://sideeffects.embl.de/
```
<!-- SPEC:report_schema END -->

### 부록 Style and Length Rules (`style_and_length_rules`)

<!-- SPEC:style_and_length_rules START -->
# Style, Evidence-Tier, and Readability Rules (`report/final_report.md`)

## 1. Hard Readability and `.docx` Budgets
All metrics below are hard-gated directly on the compiled `.docx` (paragraphs + table cells + captions):

| Metric | Hard Limit | Target |
|---|---|---|
| Body non-whitespace characters (excl. References) | `<= 35,000` | `18,000-26,000` |
| Embedded figures (`Fig1`-`Fig14`) | `>= 10` (exact `14`) | `14` |
| Character-to-visual ratio (`chars / (figs + tables)`) | `<= 1,400` | `750-1,050` |
| Sentences exceeding 40 words | `0` | `0` (aim 14-25 words/sent) |
| Clause-splicing semicolons (`;`) or dashes (`—`, ` - `) in prose | `0` | `0` |
| Sentences with `>= 3` numeric values | `0` | `0` (max 2 numbers/sent) |
| Abstract word count | `<= 150` | `105-140` |
| Abstract paragraphs | `>= 3` | `3` (Question / Core Results / Not Claimed) |
| Abstract pipeline-scale tokens (rows, DB counts, filter steps) | `0` | `0` |
| Captions exceeding 60 words | `0` | `0` (25-40 words, descriptive only) |
| Table cells exceeding 10 words | `0` | `0` (enforced by `report_tables.py`) |
| Repeated distinctive numeric tokens across body prose | `0` | `0` |
| Compiled PDF page count | `10-20` A4 pages | `12-20` A4 pages |
| Body prose word count (excl. References & table rows) | `1,400-4,000` | `1,750-2,550` |

### 1.0 Prose Discipline (advisory wording guidance, not a gate)
- **No clinical safety claims from reporting data.** Describe FAERS and TWOSIDES results as signals in spontaneous-report data. `no super-additivity` means no excess signal was observed in those reports, not that the combination carries no additional clinical risk.
- **No unsupported generalization, comparison, or filler.** Write only what the SOURCE DATA states. Do not add background generalizations (for example trial-exclusion practices), comparison groups absent from the data, or sentences that restate a point without adding content. Do not describe visual elements (panels, arrows, colors) that the caption does not name.
- **Declarative academic prose and ascending citations.** Begin each section with a declarative sentence that has a subject, never an imperative ("Start from ..."). Cite tables in ascending order (Table 1b before Table 1c).

### 1.1 Per-Section Prose Budgets (Concise Visual-First Layout)
Because 14 figures and 14 compact tables carry the quantitative detail, prose states **mechanism and interpretation** without reciting table cells.

| Section | Paragraphs | Target prose words | Embedded assets |
|---|---:|---:|---|
| Abstract | 3 | 105-140 (target 115) | none |
| 1. Introduction | 3 | 90-120 | none |
| 2.1 Registry & integration | 2 | 185-235 | `Fig1`, `Fig2`, `Fig3`, Table 1a-Table 1c |
| 2.2 Tiers & edge filtering | 2 | 80-120 | Table 2a, Table 2b |
| 2.3 Scoring & ablation | 2 | 100-135 | Table 2c |
| 3. Cohort-wide screening | 5 | 295-350 | `Fig4`, `Fig5`, `Fig6`, `Fig7`, `Fig8`, Table 3a-Table 3c |
| 4.1 `METHADONE + FLUOXETINE` | 3 | 160-195 | `Fig9`, `Fig10` |
| 4.2 `FENTANYL + BUPRENORPHINE` vs `LORAZEPAM` | 3 | 145-170 | `Fig11` |
| 4.3 Psychiatric linkage, trials, PGx | 4 | 280-360 | `Fig12`, `Fig13`, Table 4a, Table 4b |
| 4.4 FAERS & GTEx | 2 | 225-250 | `Fig14`, Table 5a, Table 6a |
| 5. Limitations & safety scope | 2 | 100-120 | Table 6b |
| **Total prose (excl. References)** | **31** | **1,745-2,160** | **14 figures, 14 tables** |

---

## 2. Prose Micro-Rules (Hard-Gated)
1. **Short, single-idea sentences (`<= 40` words, target 14-25)**: never join two independent clauses with a semicolon (`;`) or a spaced dash (` - `, `—`, `–`). Split into two clean sentences.
1a. **But do not write a list of fragments (Gate C22)**: a paragraph of five or more sentences averages at least `12` words per sentence. Chains of five-to-ten-word statements ("`SERTRALINE` matches fluoxetine's PK burden. These remain too sparse to evaluate safety.") read as bullet points with periods. Join such statements with a conjunction (`because`, `while`, `whereas`, `so`) or fold one into a relative clause, keeping every sentence under `40` words with at most `2` numbers.
2. **At most 2 numbers per sentence**: never pack 3+ numbers into one sentence and never write `"A at X, B at Y, and C at Z"` lists. Let the table or figure hold the array.
3. **Zero cell restatement**: cite a table in the argument and do not re-type its cells.
4. **No table introductions**: never write a sentence that only says what a table holds.
5. **One figure mention per paragraph (Gate C16)**: a paragraph introduces a figure once. Citing the same `FigN` `3` or more times in one paragraph fails the build, and a second mention must be panel-qualified (`FigN Panel B`) so it sends the reader somewhere new. Hanging `(Fig10)` on every sentence points at the figure the reader is already looking at. When moving between panels of one figure, write `Panel B` alone and do not repeat the figure label.
6. **Zero repeated numeric tokens**: state each distinctive measured statistic (such as `0.7342`, `29.934`, `15.385`, `439`, `421`, `1.93`, `0.81`) at most once in body prose. If a number is already in a table cell (e.g., `60.178`, `32.199`, `34,623`, `1,177`, `96.6%`, `0.8672`, `0.9985`, `57.75%`, `0.5557`, `31.762`, `10.096`, `0.0137`, `0.0170`, `14.346`, `1.379`, `-0.679`, `26.58`, `42.0%`), do NOT repeat it in prose unless it is absent from tables, and never print any distinctive statistic twice across prose paragraphs. The schema overrides this for five Section 4.4 values that the comparator-dependence argument needs in prose: `Omega025 = -2.954`, `Omega025 = +1.337`, `Omega025 = +0.266`, `PRR = 20.0` and `PRR = 100.0`. Write each of those exactly once.
6a. **Cohort size is named once**: write the candidate-pair count `1,261` exactly once in body prose, in Section 2.1, where the funnel that produces it is stated. Every later reference to the same cohort uses a noun phrase - `the full cohort`, `all candidate pairs`, `the screened cohort` - and never the digits again. Sections 2.3 and 3 are where drafts reach for `1,261` a second and third time; that repetition fails Gate F as a repeated numeric token, and the repair loop then spends attempts rewording a sentence that only had to drop four characters.
6b. **The TWOSIDES benchmark is split cleanly across Abstract and Section 3 (Gate D2)**: state the two AUROC values — `S_conv` AUROC `0.7017` versus `S_base` AUROC `0.6504` — ONCE in Abstract Paragraph 2 (fitting within the `<= 5` Abstract numeric cap alongside `0/215`, `0.0%`, and `0.000`, with at most `2` numbers per sentence). In Section 3 prose, do NOT repeat `0.7017` or `0.6504` (which would trigger Gate F's repeated-number check); state the DeLong test `p = 4.015e-05` ONCE alongside `(Fig5, Table 3b)`. Each of the three values (`0.7017`, `0.6504`, `4.015e-05`) therefore appears exactly once in body prose (the Table 3b cell does not count against rule 6).
7. **No captions**: the build supplies them.
7a. **No meta-sentences about the figures and tables**: never write a sentence whose subject is the manuscript's own layout. Sentences of the shape "the outlined cells of `FigN` carry the evidence for this subsection, and their values are not restated", "this figure holds the numbers, so prose does not repeat them", or "the table below lists the values" are forbidden anywhere in the body. State the mechanism or the finding, cite the figure inside that sentence, and say nothing about what prose does or does not repeat.
8. **Arabic numerals**: every data count >= 13 and every decimal/percentage uses digits (`50`, `354`, `1,261`, `0-6`, `0-100`). Structural words `one`-`twelve` are allowed (`two-stage design`, `three core pairs`, `four axes`), but never mix spelled-out and Arabic numerals in the same sentence (`11 ... and 3 ...`, never `Eleven ... and 3 ...`).
9. **US English only**: every word of body prose, every table cell and every figure caption uses US spelling. `analyzed` not `analysed`, `metabolizer` not `metaboliser`, `compartmentalization` not `compartmentalisation`, `channeling` not `channelling`, `color` not `colour`, `gray` not `grey`, `labeled` not `labelled`, `modeled` not `modelled`, `prioritization` not `prioritisation`, `artifact` not `artefact`. No `-ise`, `-ised`, `-ising` or `-isation` form of a verb appears anywhere (Gate C19).
10. **No inline PMID**: body prose cites a study by its bracketed reference number alone. `PMID:` appears only inside the References block, where every clinical entry already prints it. A parenthetical `(PMID: 10950475)` beside `[23]` states the same source twice (Gate C20).
11. **Exact notation**:
   - Potency: `pChEMBL = X` (never `p = X`).
   - LINCS `0.000`: `null/zero` concordance (never `negative` or `discordant`). This covers the three core pairs, whose concordance is `0.000`. The dropped candidate `MIDAZOLAM + RISPERIDONE` has a measured value of `-0.1667`: write that number, never `null` or `0.000` (Gate C17).
   - Star alleles: `CYP2B6\*6/\*6`, `non-\*6/\*6`, `UGT2B15\*2/\*2`.
   - Multiplication: spaced asterisk `0.25 * S_PK`, `EA + EB - EA * EB`.
   - Phenotypes: uppercase `IM/NM`, `PM`, `UM`, `IM/NM -> PM`, `UM -> IM`.
   - INCB sources: `Yellow List` (65th edition), `Green List` (36th edition). Never `Ladder`.
   - Zero pipe characters `|` anywhere in prose (`abs(log2FC)`, `inhibits`).

---

## 3. Evidence-Tier Vocabulary Matrix
| Tier | Sources | Permitted Verbs | Prohibited Overclaims |
|---|---|---|---|
| **Tier 1** | DailyMed labels, ClinPGx 1A/1B, clinical literature | *documented in labels*, *associated with clinical risk*, *reported in patients* | *proves universal causality* |
| **Tier 2** | ChEMBL/BindingDB (< 10 uM), BioAssay, human `GDS5047`, LINCS | *inhibits in human assays*, *binds at `pChEMBL = X`*, *shows null concordance* | *causes human neurotoxicity in vivo*, *shows negative concordance* (for `0.000`) |
| **Tier 3** | Rodent GEO (`GDS1608`, `GDS2815`) -> MyGene orthologs | *extrapolated from rodent DEG*, *maps to human ortholog* | *demonstrates human brain dysregulation* |
| **Tier 4** | AOP-Wiki, STRING, KEGG/Reactome, `S_conv`, FAERS | *hypothesizes convergence*, *prioritizes for testing*, *generates a signal* | *proves synergy*, *confirms a safe alternative*, *recommends prescribing* |

---

## 4. Scientific Honesty Guardrails
- `S_TX` is the **transcriptomic** axis (never a toxicity axis). `S_PD_AOP` carries the largest weight (`0.30`), never `S_PK`.
- `S_ClinPGx` carries **no FAERS term**, keeping Section 4.4 post-hoc and independent.
- `MDMA + FLUOXETINE` is the excluded data-driven rank-1 pair (`66.246`, PK-PD conflict); never place `66.246` in the same sentence as `METHADONE + FLUOXETINE`.
- `ABCB1` is an efflux transporter affecting distribution, never metabolic phenoconversion; make no BBB permeability or brain-concentration magnitude claims. The same holds for `norbuprenorphine` as an `ABCB1` substrate: state that central nervous system entry is expected to stay limited, never a magnitude.
- Databases are described by what they returned, never by error or recovery history. BindingDB is "the official BindingDB REST API (`getLigandsByUniprot`)" that supplied quantitative binding affinity; never mention SOAP, HTTP 404, failure or recovery.
- The manuscript carries no provenance line, generation timestamp, model name or "edited by hand" notice. That evidence lives in `report/final_report_gate_log.txt`.
- Every converting cell in the ClinPGx phenoconversion matrix (`Fig13` Panel B) is a `METHADONE` row under `FLUOXETINE` (never fentanyl under midazolam).
- Open Targets is reported solely as a 63-gene panel-background consistency check (`0/10` significant); never report retired genome-wide odds ratios (`32.122`, `162.969`, `19,500`).
- `FENTANYL + LORAZEPAM` is a PK-sparing mechanistic contrast whose opioid-plus-benzodiazepine receptor liability stays intact — never a safe alternative.
- `FENTANYL + BUPRENORPHINE` is bidirectional cross-MIE convergence (`S_PK = 0.0`); the PK-sparing lorazepam contrast is against `FENTANYL + MIDAZOLAM`, not `FENTANYL + BUPRENORPHINE`.
- `METHADONE + ESCITALOPRAM` is a lower-burden within-cohort contrast (not "safer"); its FAERS reports are too sparse to evaluate.
- Close Section 5 with an unambiguous non-clinical Tier-4 safety scope.
<!-- SPEC:style_and_length_rules END -->

### 부록 Figure Manifest (`figure_manifest`)

이 부록은 **프롬프트에 넣지 않는다**. `run_solar_report.py`의 `figure_manifest()`가 읽어 `report_tables.assemble()`이 본문에 배치한다. 그림 캡션의 유일한 원본이다. 표 안내 문장의 원본은 `report_tables.py`의 `GUIDES`다.

<!-- SPEC:figure_manifest START -->
### Section 2.1
![Fig1: Stage-0 INCB funnel from 354 unique entries to 50 surviving substances paired with 14 psychiatric drugs; right boxes tally 35 non-entity and 269 cutoff exclusions.](experiment/figures/fig8_incb_selection_funnel.png)
![Fig2: Integration map of 22 databases, four shared identifiers, and four scoring axes over 249,554 integrated rows plus 27 TWOSIDES rows (249,581 total); solid lines mark database-recorded links and dashed lines mark analytical links, excluding FAERS from scoring.](experiment/figures/fig7_db_integration_architecture.png)
![Fig3: Per-compound record counts normalized by column across seven databases (Panel A; blue shading) and raw versus experimentally filtered CTD row and pair counts (Panel B).](experiment/figures/fig1_pipeline_coverage.png)

### Section 3
![Fig4: Candidate-pair count distributions for discrete direct-overlap score S_base (Panel A; orange marks zero ties) and continuous score S_conv (Panel B; the gray dashed line marks the Top-50 (40.0) cutoff, solid lines mark core pairs and dotted lines mark excluded pairs).](experiment/figures/fig9_score_distribution_histogram.png)
![Fig5: Pairwise scatter of S_base versus S_indirect colored by interaction class (Panel A) and GEO probe log2 fold-change versus negative log10 p-value with primary and sensitivity cutoffs (Panel B).](experiment/figures/fig2_discovery_ablation_volcano.png)
![Fig6: Cohort rank trajectories (inverted log scale) of the three core pairs across shipped weights, four leave-one-axis-out models, the 16-model weight grid range, percentile rescaling, and target-degree residuals.](experiment/figures/fig11_sensitivity_rank_bump.png)
![Fig7: Scatter of S_conv against target-degree product log10((deg_A+1)(deg_B+1)) (Panel A) and total multi-database annotation density (Panel B) across 1,261 pairs; black lines mark OLS trends with 95% confidence bands, light shading marks +/-1 SD envelopes, and vertical bars trace excess residuals for core, excluded, and reference pairs.](experiment/figures/fig14_annotation_bias_control.png)
![Fig8: Scatter of S_PK versus S_PD_AOP across 1,261 pairs; shaded bands separate exact-zero values, vermillion marks Top-50 pairs, blue marks remaining pairs, and corner boxes list quadrant counts (220, 684, 68, 289).](experiment/figures/fig10_pk_pd_quadrant_scatter.png)

### Section 4.1
![Fig9: Four-layer network linking five drugs (blue squares), six PK enzymes/transporters including CYP2B6 (orange diamonds), seven PD/AOP targets (green circles), and three outcomes (vermillion hexagons); solid lines mark Tier 1-2 pChEMBL-weighted edges, blue dashed marks lorazepam UGT2B15 sparing, orange dashed includes METHADONE-CYP2B6, purple dashed marks METHADONE-SLC6A4 CTD, and gray dashed arcs mark STRING PPIs.](experiment/figures/fig3_integrated_aop_ppi_network.png)
![Fig10: Maximum human pChEMBL (<10 uM) across 14 psychiatric partners and five targets on a sequential orange scale, with the three outlined fluoxetine CYP cells labeled CYP2D6 (6.2), CYP2C19 (7.4), and CYP3A4 (5.4) (Panel A; gray marks absent edges), beside methadone-pair S_PK and S_conv bars with ClinPGx levels (Panel B).](experiment/figures/fig12_psych_partner_potency_heatmap.png)

### Section 4.2
![Fig11: Human pKi/pIC50 distributions for portfolio drugs colored by PD target versus PK enzyme (Panel A) and log-scaled Cross-MIE, key event, pathway, PPI, and GEO evidence counts across five pairs, where the five count columns share one logarithmic color scale and a vertical rule separates the unitless LINCS concordance column (Panel B).](experiment/figures/fig4_assays_lincs_concordance.png)

### Section 4.3
![Fig12: Horizontal bar chart of negative log10 Fisher p-values and gene overlaps across 10 nervous-system terms evaluated on the 63-gene panel background (46/57 pre-declared network genes; 0/10 significant); dashed vermillion line marks p = 0.05.](experiment/figures/fig5_psych_clinpgx_gtex.png)
![Fig13: Measured baseline methadone QTc by CYP2B6 genotype (Panel A) beside the modeled phenotype-shift arrows, where one arrow marks each metabolizer transition that fluoxetine inhibition of CYP2D6, CYP2C19 and CYP3A4 is modeled to cause (Panel B). Panel B holds Tier 4 phenoconversion hypotheses only, with no measured clinical CYP2B6-by-SSRI interaction.](experiment/figures/fig13_cyp2b6_genotype_comed_grid.png)

### Section 4.4
![Fig14: Log-scale openFDA FAERS ROR with 95% confidence intervals across all-reports (circles) and class-restricted (squares) universes for adverse events and rash control (Panel A), and Tier 1-4 item counts per pair (Panel B).](experiment/figures/fig6_faers_stress_evidence_tiers.png)
<!-- SPEC:figure_manifest END -->
