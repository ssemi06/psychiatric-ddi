# 22-Database Integration & Convergence Scoring for Controlled-Substance × Psychiatric Co-Medication Adverse-Event Prevention

> 공개 데이터베이스 **22종**과 임상 문헌을 통합해 **INCB 국제통제물질 전체(Yellow List 65th + Green List 36th)**와 **정신과 병용약물 14종**의 2-약물 조합 **1,261쌍**을 객관적으로 스크리닝하고, **핵심 3개 조합**의 기전·약물유전체(ClinPGx)·정신질환 임상시험 제외 공백·시판 후 이상사례(openFDA FAERS / TWOSIDES)·조직 발현(GTEx v8)을 검증한 데이터 마이닝 기말 프로젝트입니다.

> **어떤 한 문장 요청(예: "보고서 작성")이든 진입점은 하나다.**
> - 실행: `python skill/run_solar_report.py --run-id 1 --until-pass` (여러 번 독립 실행하려면 `--runs N`; API 키 없는 에이전트 자체 집필은 아래 `--dump-prompt` -> `--assemble` -> `validate_and_build.py` 경로).
> - **금지:** `report/final_report.*`, `solar_generation_receipt.json`, `final_report_gate_log.txt`, `solar_frozen_prompt.md` 등 locked 6개 파일 수정 / 파이프라인 없이 수동 집필 / `--ship` / `finalize_submission.py`.
> - `PASSED`는 `report/runs/run<N>.docx`, `.pdf`, `.gate_log.txt`가 모두 있을 때만 유효하다.
> - **권장:** 제출 증빙을 덮어쓰지 않도록 별도 클린 클론 또는 `git worktree`에서 실행한다(아래 4절 3).

## 이 저장소 주소만 받고 "보고서 작성"을 지시받은 AI 에이전트에게

제출 산출물은 `report/final_report.pdf`와 `.docx`이고, `report/final_report.md`는 그 제출 원고다. 저장소 주소는 `https://github.com/ssemi06/psychiatric-ddi`이며, 아래 동작은 `skill/SKILL.md` 최상단과 같다.

**기본 동작 ("보고서 작성", "새로 작성", "재현 테스트" 요청): 새 원고를 생성한다.** 기존 `report/final_report.md`는 읽거나 복사하지 않고, 새 원고로 덮어쓰지도 않는다.

- **API 키(`UPSTAGE_API_KEY`)가 있으면:** `python skill/run_solar_report.py --run-id 1 --until-pass`를 실행한다(여러 번 독립 실행하려면 `--runs N`). 제출 증빙을 덮어쓰지 않도록 아래 명령대로 `git worktree`로 만든 별도 폴더에서 실행한다.
- **에이전트 자체가 `solar-pro4`로 직접 집필하면(API 키 미사용):** 다음 4단계를 실행한다.
  1. `python skill/run_solar_report.py --dump-prompt repro_prompt.md`로 고정 프롬프트를 추출한다.
  2. `repro_prompt.md`의 규칙과 SOURCE DATA만 근거로 순수 영문 산문 `repro.prose.md`를 집필한다(표·그림·캡션·파이프 문자 금지).
  3. `python skill/run_solar_report.py --assemble repro.prose.md repro_report.md`로 그림 14개·표 14개·안내 문장 14개를 조립한다.
  4. 아래 명령으로 검증하고, **0 error / 0 warning**이 될 때까지 `repro.prose.md` 수정 -> 재조립 -> 재검증을 반복한다.

```powershell
python skill/validate_and_build.py `
  --input repro_report.md `
  --facts experiment/verified_facts.json `
  --output repro_report.pdf `
  --docx repro_report.docx
```

**예외 동작 ("기존 제출본 검증" 또는 "재빌드"를 명시한 경우에만):** `report/final_report.md`에 `validate_and_build.py`를 실행한다. API 키 없이 끝나며, 결과는 `report/runs/rebuild/`에 나오고 제출본은 덮어쓰지 않는다.

```powershell
python skill/validate_and_build.py `
  --input report/final_report.md `
  --facts experiment/verified_facts.json `
  --output report/runs/rebuild/final_report.pdf `
  --docx report/runs/rebuild/final_report.docx `
  --figures experiment/figures `
  --tables experiment/tables
```

파이프라인(`--dump-prompt` / `--assemble` / `validate_and_build.py`)을 건너뛰고 임의로 원고를 작성하거나 `report/final_report.md`를 덮어쓰지 않는다. 그렇게 만든 글은 자동 QA 게이트와 `.docx` 가독성 기준을 거치지 않아 제출본과 비교할 수 없다.

### 재현성 테스트로 새 원고를 생성할 때 — 집필 설정 고정값

**재현성 테스트는 기존 원고의 재빌드가 아니라, API 키가 있으면 아래 `run_solar_report.py`로, 없으면 위의 4단계로 한다.** 재빌드는 저장된 원고를 다시 조판할 뿐 새로 집필하지 않으므로 모델의 재현성을 확인하지 못한다.

| 항목 | 값 | 박혀 있는 자리 |
|---|---|---|
| 집필 모델 | **`solar-pro4`** (Upstage 응답 ID `solar-pro4-260806`) | `skill/run_solar_report.py`의 `MODEL` |
| `reasoning_effort` | **`max`** | 같은 파일의 `REASONING_EFFORT` |
| `max_tokens` | **생략** — `MAX_OUTPUT_TOKENS = None`이면 payload에 넣지 않아 서버 기본 최대값 `128K` 적용(영수증에는 `null`) | `skill/run_solar_report.py`의 `MAX_OUTPUT_TOKENS`, `call_solar()` |
| `timeout` | `1800` | 같은 파일 |
<!-- AUTOSYNC:context START (skill/finalize_submission.py) -->
| 컨텍스트 | 모델 최대 (`512K`) | 위 설정의 귀결 |

> **프롬프트 크기 각주.** 고정 프롬프트는 디스크상 `237,809`바이트(`report/solar_frozen_prompt.md`, SHA-256 `3a8e463adc74…`)이고, `call_solar()`는 이를 자르지 않고 그대로 전송한다. 그런데 같은 호출의 영수증 `tokens.prompt_tokens`는 `8,229`로 기록된다 — 바이트당 `28.9`자로, 일반적인 토크나이저 비율과 맞지 않는다. 이 값은 제공자(Upstage)가 반환한 집계를 그대로 옮긴 것이며, 이 저장소는 이를 재계산하지 않는다. 프롬프트의 실제 크기는 토큰 수가 아니라 위 바이트 수와 SHA-256으로 검증한다.
<!-- AUTOSYNC:context END -->

`solar-mini-4-5`는 이 보고서의 채택 모델이 **아니다.** 같은 스킬로 돌릴 수는 있으나 단어 예산과 게이트 통과를 보장하지 않으므로, 제출본과 나란히 두지 말고 별도 실행으로 구분해 보고한다. 추론 강도를 바꿔 볼 때는 `--reasoning-effort <none|minimal|low|medium|high|xhigh|max|off>`를 주되 그 실행 역시 제출 설정이 아니다.

```powershell
git worktree add --detach ../psychiatric-ddi-repro HEAD
Set-Location ../psychiatric-ddi-repro
$env:UPSTAGE_API_KEY = "<your-upstage-api-key>"
python skill/run_solar_report.py --run-id 1 --until-pass
```

여러 번 독립 실행하려면 `--run-id` 대신 `--runs N` 옵션을 쓸 수 있다.

제출본의 재현성 증빙은 독립 실행 1회(run 1)이며 1/1 통과했다(1번째 시도, 수리 3단계에서 전체 게이트 통과). 채택한 실행의 영수증이 `report/solar_generation_receipt.json`에 있다. 새 원고는 별도 작업 폴더의 `../psychiatric-ddi-repro/report/runs/run<N>.md`·`.pdf`·`.docx`에 생긴다. 작업 폴더를 나누는 이유는 `run_solar_report.py --until-pass`가 `--ship` 없이도 `report/solar_reproducibility_summary.json`(제출 증빙)과 기존 `report/runs/` 산출물을 덮어쓰기 때문이다. 원래 폴더에서 바로 실행하지 않는다.

**제출본과 새 원고를 비교하는 기준.** 표 14개와 그림 14개의 번호·구성, `experiment/verified_facts.json`에 잠긴 수치, 참고문헌 `[1]`–`[32]`, 그리고 `validate_and_build.py`의 전체 게이트 통과는 **같아야 한다 — 다르면 결함이다.** 반면 영문 문장 표현과 문단 안의 어순, 산문 단어 수(`1,700–2,120` 예산 안)는 같은 설정에서도 달라진다. 차이를 정리할 때 둘을 구분해 적는다.

### 주요 산출물 바로가기

| 구분 | 파일 | 핵심 요약 |
|---|---|---|
<!-- AUTOSYNC:artifacts START (skill/finalize_submission.py) -->
| **최종 영문 보고서** | [`report/final_report.pdf`](report/final_report.pdf) · [`final_report.docx`](report/final_report.docx) · [`final_report.md`](report/final_report.md) | **16쪽**(≤20쪽 준수), 영문, 표 14개(`Table 2c` 포함), 그림 14개, 참고문헌 32편 |
| **Solar Pro 4 증빙** | [`report/solar_generation_receipt.json`](report/solar_generation_receipt.json) · [`solar_reproducibility_summary.json`](report/solar_reproducibility_summary.json) · [`solar_frozen_prompt.md`](report/solar_frozen_prompt.md) | `solar-pro4-260806` (Upstage API), **1/1 독립 실행 통과 · 채택 실행(run 1)은 1번째 시도(수리 3단계)에서 전체 게이트 통과**([`final_report_gate_log.txt`](report/final_report_gate_log.txt)), 4종 SHA-256 검증 · 수동 편집 없음 |
<!-- AUTOSYNC:artifacts END -->

### 그림 번호 ↔ 파일명 매핑

보고서의 `Fig` 번호는 **서술 순서**이고, `experiment/figures/`의 파일명은 **생성 순서**라 둘이 일치하지 않는다. 단일 진실원천은 `skill/validate_and_build.py`의 `FIG_SEQUENCE`이고, 아래 표는 거기서 자동 생성된다.

<!-- AUTOSYNC:figmap START (skill/finalize_submission.py) -->
| 보고서 표기 | 파일 | 수록 절 |
|---|---|---|
| `Fig1` | `experiment/figures/fig8_incb_selection_funnel.png` | 2절 |
| `Fig2` | `experiment/figures/fig7_db_integration_architecture.png` | 2절 |
| `Fig3` | `experiment/figures/fig1_pipeline_coverage.png` | 2절 |
| `Fig4` | `experiment/figures/fig9_score_distribution_histogram.png` | 3절 |
| `Fig5` | `experiment/figures/fig2_discovery_ablation_volcano.png` | 3절 |
| `Fig6` | `experiment/figures/fig11_sensitivity_rank_bump.png` | 3절 |
| `Fig7` | `experiment/figures/fig14_annotation_bias_control.png` | 3절 |
| `Fig8` | `experiment/figures/fig10_pk_pd_quadrant_scatter.png` | 3절 |
| `Fig9` | `experiment/figures/fig3_integrated_aop_ppi_network.png` | 4절 |
| `Fig10` | `experiment/figures/fig12_psych_partner_potency_heatmap.png` | 4절 |
| `Fig11` | `experiment/figures/fig4_assays_lincs_concordance.png` | 4절 |
| `Fig12` | `experiment/figures/fig5_psych_clinpgx_gtex.png` | 4절 |
| `Fig13` | `experiment/figures/fig13_cyp2b6_genotype_comed_grid.png` | 4절 |
| `Fig14` | `experiment/figures/fig6_faers_stress_evidence_tiers.png` | 4절 |
<!-- AUTOSYNC:figmap END -->

> `report/final_report.md`의 그림 경로는 빌드 파이프라인용(레포 루트 기준)이라 GitHub 미리보기에서는 이미지가 표시되지 않습니다. 그림은 [`final_report.pdf`](report/final_report.pdf) 또는 [`final_report.docx`](report/final_report.docx)에서 확인하세요.

### 한눈에 보는 핵심 지표

| 단계 | 지표 | 수치 |
|---|---|---|
| **Stage 0 코호트 퍼널** | INCB 고유 항목 → 단일 PubChem CID → 통과 물질 | `354` (Yellow `178` + Green `176`, 제외 `35`) → `319` → `50` (Yellow `17` + Green `33`) |
| **스크리닝 풀** | 전체 물질 수 · 후보 2-약물 조합 | **64개 물질** (INCB `50` + 정신과 병용약물 `14`: 항우울제 `10`, 항정신병약 `4`) · **1,261쌍** |
| **다중 DB 통합** | 사용 가능 DB · 통합 행 수 | **22/22 DB** · **249,581행** (TWOSIDES 핵심 종점 **27행** 포함) |
| **외부 벤치마크 & 감사** | TWOSIDES AUROC (`S_conv` vs `S_base`) · 차수 편향 잔차 | **0.7017 vs 0.6504** (DeLong `+0.0513`, *p* = `4.015×10⁻⁵`) · `R² = 57.75%` |

---

## 1. 연구 구조 및 핵심 결과 요약

### Stage 0–1: 전체 INCB 코호트 스크리닝 (`354 → 319 → 50 × 14 = 1,261쌍`)

- **객관적 대상 선정:** INCB Yellow List 65판(`178` 고유 항목) + Green List 36판(`176` 고유 항목) = **354건**에서 통계코드·식물 혼합물·구조 미확정 **35건**을 제외해 **319개 단일 PubChem CID**를 확정하고, 기전 DB ≥ 1건 & 임상 DB ≥ 1건 컷오프를 통과한 **50개 INCB 물질(Yellow 17, Green 33)**과 **14개 정신과 병용약물(항우울제 10, 항정신병약 4)**로 **64개 물질 · 1,261쌍**을 구성했습니다.
- **22/22 DB 통합 및 4축 점수화:** **249,581개** 행(점수화에 쓰지 않는 TWOSIDES 핵심 종점 **27행** 포함)을 사전 고정 4축(`S_PK` `0.25`, `S_PD_AOP` `0.30`, `S_TX` `0.20`, `S_ClinPGx` `0.25`; 누수 방지를 위해 FAERS는 Stage 1에서 완전 제외)과 Evidence Tier 1–4 규칙으로 통합했습니다.
- **순환성 제거 어블레이션 & 외부 벤치마크:** 단순 직접 표적 겹침(`S_base`)은 `726/1,261`쌍을 0점으로 동점 처리하나, 4축 수렴 점수(`S_conv`)는 TWOSIDES 외부 벤치마크에서 AUROC **0.7017 vs 0.6504** (DeLong `+0.0513`, *p* = `4.015×10⁻⁵`)로 유의하게 개선되었으며, 차수 편향 잔차 검증(`R² = 57.75%`)에서도 핵심 조합이 상위권을 유지했습니다.

### Stage 2: 선정된 핵심 3개 조합 & 투명한 탈락 반례 3개

| 구분 | 조합 | 순위 / 1,261 | `S_conv` | 핵심 기전 및 검증 요약 |
|---|---|---:|---:|---|
| **Core Pair 1** | `FENTANYL + BUPRENORPHINE` | 127 *(Yellow×Green 1위)* | 32.199 | 직접 표적 4개(`OPRM1`/`OPRK1`/`OPRD1`/`KCNH2`), Cross-MIE 1, 공통 KE 21, `S_PK = 0.0` (방향 비특정 수렴) |
| **Core Pair 2** | `METHADONE + FLUOXETINE` | 3 | 60.178 | `CYP2D6`/`2C19`/`3A4` 3중 억제(`S_PK = 73.077`) + `ABCB1` 유출 + `KCNH2`/`OPRK1` 수렴 + `CYP2B6*6/*6` QTc 임상 코호트 연계 |
| **Core Pair 3** | `FENTANYL + LORAZEPAM` | 1,033 *(PK-sparing 대조)* | 4.598 | `UGT2B15` 글루쿠론산화로 CYP 증폭 제거(`S_PK = 0.0`), 단 수용체 수준 호흡억제 위험은 잔존(안전 대안 아님) |
| Filtered #1 | `MDMA + FLUOXETINE` | 1 *(제외)* | 66.246 | 데이터상 1위이나 fluoxetine의 SERT 차단이 SERT 의존적 MDMA 신경독성과 상충(PK–PD 자기모순) |
| Filtered #2 | `PHENTERMINE + FLUVOXAMINE` | 512 *(반례)* | 16.671 | CTD 원시 문헌 3건이 실험 필터링 후 0건으로 붕괴 |
| Filtered #3 | `MIDAZOLAM + RISPERIDONE` | 434 *(제외)* | 18.514 | 비신경 암세포주(`A549`/`VCAP`) LINCS `-0.1667`에만 근거해 길항 대조군에서 제외 |

---

## 2. 시도·실수·개선 이력 (Audit Summary)

시도한 방법, 실수, 수정 결과는 [`experiment/attempt_log.md`](experiment/attempt_log.md)에 정리했습니다.

---

## 3. 저장소 구성

```text
psychiatric-ddi/
├── data/
│   ├── data_provenance.json                           # 22개 DB 수집 시점·버전·행 수 기록
│   ├── raw/                                           # INCB 원자료 (incb_yellow_list.pdf 등)
│   └── processed/                                     # 정제·통합 DB 테이블 및 TWOSIDES 벤치마크
├── experiment/
│   ├── 00_audit_incb_full_funnel.py                   # INCB 354→319→50 전체 퍼널 감사
│   ├── 00_build_compound_registry.py                  # 64개 물질 식별자(INCB·PubChem·UniProt) 구축
│   ├── 01_collect_databases.py                        # 22개 DB 수집 및 BindingDB REST 수집
│   ├── 02_endpoint_geo_ortholog.py                    # GEO DEG + MyGene.info 인간 오솔로그 매핑
│   ├── 03_integrate_network_score.py                  # 4축 수렴 점수 및 순환성 제거 어블레이션
│   ├── 04_pgx_psych_faers_audit.py                    # ClinPGx·Open Targets·ClinicalTrials·FAERS·GTEx 감사
│   ├── 05_generate_figures.py                         # matplotlib 그림 14종 생성 (experiment/figures/)
│   ├── 06_sensitivity_and_benchmark_analyses.py       # LOAO·가중치 섭동 민감도(A1~A3) — 벤치마크 아님
│   ├── 07_methadone_escitalopram_contrast.py          # Methadone + Escitalopram FAERS 대조
│   ├── 08_leakage_degree_audit.py                     # 차수 편향 잔차 및 FAERS 누수 감사
│   ├── 09_twosides_cohort_and_supplementary.py        # TWOSIDES 1,261쌍 코호트 벤치마크(A8) 및 보충 분석(A9·A10·GTEx·IAF) 재현/검증
│   ├── lock_clinical_pmids_and_bindingdb.py           # 임상 문헌 PMID 및 BindingDB REST 결과 잠금
│   ├── lock_cross_source_join.py                      # 교차 출처 조인 검증 잠금
│   ├── lock_leakage_degree_audit_facts.py             # 누수·차수 감사 팩트 잠금
│   ├── lock_provenance_totals.py                      # DB 수·행 수 합계를 원장 기준으로 동기화
│   ├── lock_twosides_crosscheck.py                    # TWOSIDES 외부 교차검증 잠금
│   ├── build_analysis_summary.py                      # 요약 리포트(screening_analysis_summary.md) 생성
│   ├── verify_experiment_outputs.py                   # 실험 산출물·팩트·표 무결성 일괄 검증
│   ├── verified_facts.json                            # 보고서 팩트 잠금(Fact-Lock) 기준 파일
│   ├── integration_results.json                       # 4축 통합·어블레이션·포트폴리오 결과
│   ├── sensitivity_and_audit_analyses.json            # 민감도(A1~A3)·TWOSIDES 벤치마크(A8)·보충 분석(A9·A10) 결과
│   ├── 09_twosides_cohort_and_supplementary_reproduction.json  # (09_ 실행 시 생성, 미추적)
│   ├── screening_analysis_summary.md                  # 핵심 스크리닝 분석 요약
│   ├── attempt_log.md                                 # 시도·실수·개선 기록
│   ├── tables/                                        # 원천 근거표 6종 (table1_incb_database_provenance.md 등)
│   └── figures/                                       # 최종 그림 14종 (fig1 ~ fig14 PNG)
├── skill/
│   ├── SKILL.md                                       # 단일 스킬 문서 (한국어 지침 + 영문 사양 부록 4종)
│   ├── report_tables.py                               # 14개 표 결정론적 주입 모듈 (`Table 2c` 포함)
│   ├── run_solar_report.py                            # Upstage Solar Pro 4 호출, --dump-prompt/--assemble 및 Solar 보고서 재현 실행기
│   ├── validate_and_build.py                          # 자동 QA 게이트(사실·누락·과잉해석·문체·H1 정리) + PDF(ReportLab)/DOCX 빌더
│   └── finalize_submission.py                         # 채택 런 배포 + 빌드 + SHA-256 검증
├── report/
│   ├── final_report.md / .pdf / .docx                 # 최종 영문 보고서 (16쪽, ≤20쪽 준수)
│   ├── solar_generation_receipt.json                  # Solar Pro 4 모델·응답 ID·4종 파일 SHA-256
│   ├── solar_reproducibility_summary.json             # 독립 실행 1회(run 1, 1/1 통과)의 시도·수리 횟수 기록
│   ├── final_report_gate_log.txt                      # 채택 실행의 QA 게이트 통과 로그
│   └── solar_frozen_prompt.md                         # Solar Pro 4 프롬프트 스냅샷
├── requirements.txt
└── README.md
```

---

## 4. 재현 및 검증 실행 방법

### 0) 환경 설치
```powershell
pip install -r requirements.txt
```

### 1) 오프라인 데이터·팩트 무결성 및 프롬프트 조립 Dry-Run *(API 키 불필요)*
```powershell
python experiment/verify_experiment_outputs.py
python experiment/09_twosides_cohort_and_supplementary.py --verify
python skill/run_solar_report.py --dump-prompt report/runs/dryrun_prompt.md
```

> [!NOTE]
> `09_twosides_cohort_and_supplementary.py --verify`는 TWOSIDES 코호트 벤치마크(A8)를 `data/processed/pair_convergence_scores.csv`와 `twosides_cohort_pairs_summary.csv`에서 전량 재계산하고, 보충 분석(A9·A10·GTEx·IAF)의 파생 통계를 재산출해 기존 JSON과 대조만 합니다(쓰기 없음). `gtex.heart_lv_summary`의 Heart_Left_Ventricle 값 5개는 `data/processed/`에 원천이 없어 기본 실행에서 SKIP으로 보고되며, `--online`을 붙이면 GTEx v8 API로 함께 검증합니다.

> [!NOTE]
> Dry-Run 출력은 `report/runs/dryrun_prompt.md`(Git 미추적)로 보냅니다. 제출본 `report/solar_frozen_prompt.md`는 SHA-256 검증 대상이므로 덮어쓰지 마세요. 두 파일을 비교하면 `skill/`이 제출 당시 프롬프트를 그대로 재생성하는지 확인할 수 있습니다.

### 2) 오프라인 QA 게이트 검증 및 PDF/DOCX 재빌드 *(API 키 불필요)*
저장된 최종 마크다운(`report/final_report.md`)과 잠긴 팩트(`experiment/verified_facts.json`)를 검증하고 PDF·DOCX를 `report/runs/rebuild/`에 다시 빌드합니다. 제출본은 덮어쓰지 않습니다. 재빌드한 PDF·DOCX는 제출본과 바이트 해시가 다르므로, 영수증의 SHA-256은 제출된 파일과 대조하세요.
```powershell
python skill/validate_and_build.py `
  --input report/final_report.md `
  --facts experiment/verified_facts.json `
  --output report/runs/rebuild/final_report.pdf `
  --docx report/runs/rebuild/final_report.docx `
  --figures experiment/figures `
  --tables experiment/tables
```

### 3) Solar Pro 4 신규 보고서 재현 생성 *(`UPSTAGE_API_KEY` 필요)*
제출본과 제출 증빙을 덮어쓰지 않도록 별도 작업 폴더에서 실행합니다. 결과는 `../psychiatric-ddi-repro/report/runs/`에 생깁니다.
```powershell
git worktree add --detach ../psychiatric-ddi-repro HEAD
Set-Location ../psychiatric-ddi-repro
$env:UPSTAGE_API_KEY = "<your-upstage-api-key>"
python skill/run_solar_report.py --run-id 1 --until-pass
```

> [!WARNING]
> `run_solar_report.py --ship <N>`과 `finalize_submission.py --run <N>`은 제출본(`report/final_report.*`)과 영수증을 새 실행으로 **교체**하는 명령입니다. 재현성 테스트에서는 실행하지 마세요.

---

## 5. 안전 범위 (Safety Scope)

> [!IMPORTANT]
> 본 저장소의 모든 분석은 공개 데이터베이스와 문헌을 기반으로 한 **이상반응 예방 목적의 계산적 가설 생성(Evidence Tier 4)** 연구입니다. 통제물질의 구매·합성·투여나 독성 강화 조합 탐색을 다루지 않으며, 제시된 결과는 임상 처방 권고나 검증된 해독제가 아닙니다.
