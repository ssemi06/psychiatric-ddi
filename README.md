# 22-Database Integration & Convergence Scoring for Controlled-Substance × Psychiatric Co-Medication Adverse-Event Prevention

> 공개 데이터 소스 22종을 통합해 INCB 국제통제물질 50종과 정신과 병용약물 14종의 조합 1,261쌍을 스크리닝하고, 핵심 3개 조합을 임상·약물유전체·시판 후 감시 자료로 검증한 **이상반응 예방 목적**의 데이터 마이닝 기말 프로젝트입니다.

**검증한 조합:** 메타돈 + 플루옥세틴, 펜타닐 + 부프레노르핀, 펜타닐 + 로라제팜(기전 대조군이며 안전한 대안이 아님). 선정·제외 근거는 보고서 Table 3a에 있습니다.

**최종 보고서(영문, 15쪽):** [PDF](report/final_report.pdf) · [DOCX](report/final_report.docx) · [Markdown](report/final_report.md) — 그림까지 보려면 PDF를 권장합니다.

## 채점 항목별 안내

| 채점 항목 (각 20점) | 핵심 내용 | 확인할 곳 |
|---|---|---|
| [1. 데이터베이스 활용 다양성](#1-데이터베이스-활용-다양성) | 22/22 사용 가능, 249,581행 | [`data_provenance.json`](data/data_provenance.json), 보고서 Table 1a |
| [2. 추출 정보 간 연결](#2-데이터베이스-추출-정보-간-연결) | 공유 식별자 4종, 교차검증, 순환성 배제 | 보고서 Fig2, Table 2a·3b·3c |
| [3. 시각화 및 가독성](#3-분석-정보-시각화-및-가독성) | 그림 13개, 표 15개, 가독성 게이트 통과 | [`experiment/figures/`](experiment/figures), [게이트 로그](report/final_report_gate_log.txt) |
| [4. Skill 활용 재현성](#4-skill-활용-보고서-재현성) | Solar Pro 4 생성, 본문 무수정, 해시 대조 | [`SKILL.md`](skill/SKILL.md), [영수증](report/solar_generation_receipt.json) |
| [5. 심화 분석 및 분량 통제](#5-추가-심화-분석-및-분량-통제) | 정신질환 연계, 개인별 차이, 15쪽 | 보고서 4.3절, Table 4a–4d |

**API 키 없이 바로 검증하기**

```powershell
pip install -r requirements.txt
python -I experiment/verify_experiment_outputs.py
python -I skill/validate_and_build.py --input report/final_report.md --facts experiment/verified_facts.json --output report/runs/rebuild/final_report.pdf --docx report/runs/rebuild/final_report.docx
```

첫 번째 검증은 `ALL CHECKS PASSED`, 두 번째는 `RESULT: PASSED (0 warning(s))`와 15쪽이 나오면 정상입니다. 제출본은 덮어쓰지 않습니다.

---

## 1. 데이터베이스 활용 다양성

모든 소스의 조회일은 2026-12-14입니다. 소스별 URL, 버전, 필터 규칙, 행 수는 [`data/data_provenance.json`](data/data_provenance.json)에 있습니다.

| 기능군 | 수 | 출처 (행 수) | 합계 |
|---|---:|---|---:|
| 식별·등록 | 3 | PubChem + INCB Yellow/Green List (64), INCB 제외·식별자 감사 (14), UniProt (63) | 141 |
| 인간 생체활성 | 2 | ChEMBL (5,407), PubChem BioAssay (64) | 5,471 |
| 독성유전체·기전 | 3 | CTD (34,623), AOP-Wiki (10,389), LINCS L1000 (116) | 45,128 |
| 상호작용·경로 | 3 | STRING (198), KEGG (754), Reactome (307) | 1,259 |
| 임상·약물유전체·발현·감시 | 10 | ClinPGx (1,007), Open Targets (11,931), ClinicalTrials.gov (695), openFDA FAERS (98), GTEx v8 (441), DailyMed (64), PubMed (9,038), GEO (95,184), MyGene.info (359), TWOSIDES (27) | 118,844 |
| BindingDB (REST 복구) | 1 | BindingDB (78,738) | 78,738 |
| **합계** | **22** | **22/22 사용 가능** | **249,581** |

- **BindingDB 복구:** 구형 SOAP 엔드포인트가 HTTP 404를 반환해 공식 REST(`getLigandsByUniprots`)로 바꿔 10개 UniProt 표적의 78,738행을 확보했습니다. 화합물 단위 점수는 ChEMBL과 PubChem BioAssay만 쓰고, BindingDB는 표적 단위 교차 확인에 씁니다.
- **집계 기준:** 22개에는 INCB 원문을 정리한 로컬 감사표 1개가 포함됩니다. 행 수는 소스마다 단위가 다른 레코드의 합계입니다.

## 2. 데이터베이스 추출 정보 간 연결

- **공유 식별자 4종:** PubChem CID(화합물), UniProt(표적), MeSH(의학 용어), rsID(변이)로 소스를 연결합니다.
- **근거 구분:** 통합 지도(보고서 Fig2)에서 실선은 데이터베이스에 기록된 연결, 점선은 분석으로 만든 연결입니다. 근거 강도는 Tier 1(임상)부터 Tier 4(계산 가설)까지 나눕니다(Table 2a).
- **레코드 단위 교차검증:** ChEMBL과 BindingDB를 표적, PMID, 측정 유형, 수치로 조인해 709건의 일치를 확인했습니다([`lock_cross_source_join.py`](experiment/lock_cross_source_join.py)).
- **순환성 배제:** FAERS는 1단계 점수에서 완전히 빼고 사후 검증에만 씁니다. 직접 표적 겹침을 제거한 점수(`S_indirect`)도 따로 계산해 비교합니다(Table 3b).
- **외부 벤치마크:** TWOSIDES 기준 AUROC는 통합 점수 0.7017, 단순 표적 겹침 0.6504입니다(차이 +0.0513, DeLong *p* = 4.015×10⁻⁵).
- **민감도:** 축 제거, 가중치 격자, 표적 수 편향 보정에 따른 순위 변화를 Table 3c에 공개합니다.

## 3. 분석 정보 시각화 및 가독성

그림 13개는 모두 [`05_generate_figures.py`](experiment/05_generate_figures.py)가 matplotlib으로 만듭니다. 파일 번호는 제작 순서라서 보고서 번호와 다릅니다.

| 보고서 | 파일 | 내용 |
|---|---|---|
| Fig1 | [fig8](experiment/figures/fig8_incb_selection_funnel.png) | 대상 물질 선정 퍼널 |
| Fig2 | [fig7](experiment/figures/fig7_db_integration_architecture.png) | 22개 소스 통합 지도 |
| Fig3 | [fig1](experiment/figures/fig1_pipeline_coverage.png) | 소스별 수집 범위 |
| Fig4 | [fig9](experiment/figures/fig9_score_distribution_histogram.png) | 점수 분포 |
| Fig5 | [fig2](experiment/figures/fig2_discovery_ablation_volcano.png) | 절제 비교와 GEO 볼케이노 |
| Fig6 | [fig11](experiment/figures/fig11_sensitivity_rank_bump.png) | 민감도별 순위 변화 |
| Fig7 | [fig10](experiment/figures/fig10_pk_pd_quadrant_scatter.png) | PK·PD 축 산점도 |
| Fig8 | [fig3](experiment/figures/fig3_integrated_aop_ppi_network.png) | 통합 네트워크 |
| Fig9 | [fig12](experiment/figures/fig12_psych_partner_potency_heatmap.png) | 정신과 병용약물 비교 |
| Fig10 | [fig4](experiment/figures/fig4_assays_lincs_concordance.png) | 측정값 분포와 LINCS 비교 |
| Fig11 | [fig5](experiment/figures/fig5_psych_clinpgx_gtex.png) | Open Targets 패널 배경 검정 |
| Fig12 | [fig13](experiment/figures/fig13_cyp2b6_genotype_comed_grid.png) | 유전형별 임상 측정과 가설 격자 |
| Fig13 | [fig6](experiment/figures/fig6_faers_stress_evidence_tiers.png) | FAERS 검증과 근거 등급 |

| 가독성 게이트 | 기준 | 제출본 |
|---|---:|---:|
| 본문 글자 수 | ≤ 35,000 | 21,998 |
| 글자 수 / (그림 + 표) | ≤ 1,400 | 785.6 |
| 40단어 초과 문장 | 0 | 0 (최장 35단어) |
| 숫자 3개 이상인 문장 | 0 | 0 |
| 60단어 초과 캡션 | 0 | 0 (최장 48단어) |
| 10단어 초과 표 셀 | 0 | 0 |

## 4. Skill 활용 보고서 재현성

- **생성 모델:** Solar Pro 4입니다. API 요청명은 `solar-pro4`, 응답 모델은 `solar-pro4-260806`입니다.
- **역할 분담:** 모델은 [`SKILL.md`](skill/SKILL.md)와 `experiment/`의 잠긴 수치를 받아 본문을 씁니다. 표, 표 안내 문장, 그림 배치는 코드가 넣습니다.
- **무수정 원칙:** 본문을 사람이 고치지 않습니다. 문제가 있으면 Skill이나 코드를 고치고 다시 생성합니다.
- **통과 기록:** 제출본은 2번째 시도에서 전체 게이트를 통과했습니다([게이트 로그](report/final_report_gate_log.txt), [시도 기록](report/solar_reproducibility_summary.json)).

**해시 대조** — 제출본 4개 파일이 영수증과 같으면 모두 `True`가 나옵니다.

```powershell
$r = Get-Content report/solar_generation_receipt.json -Raw -Encoding UTF8 | ConvertFrom-Json
(Get-FileHash report/final_report.md).Hash -eq $r.markdown_sha256
(Get-FileHash report/solar_frozen_prompt.md).Hash -eq $r.prompt_sha256
(Get-FileHash report/final_report.pdf).Hash -eq $r.pdf_sha256
(Get-FileHash report/final_report.docx).Hash -eq $r.docx_sha256
```

**새 보고서 생성** (`UPSTAGE_API_KEY` 필요, 유료 호출)

```powershell
$env:UPSTAGE_API_KEY = "<your-upstage-api-key>"
python skill/run_solar_report.py --run-id 1 --until-pass
```

결과는 `report/runs/run1.md`와 `.pdf`, `.docx`, `.gate_log.txt`로 저장되고, `report/solar_reproducibility_summary.json`은 새 기록으로 바뀝니다. 새 결과를 제출본으로 교체할 때만 `python skill/finalize_submission.py --run 1`을 실행하세요.

**재현의 범위:** 조립된 프롬프트는 해시까지 같습니다. 생성 문장은 실행마다 달라질 수 있어 수치, 구조, 가독성 게이트 통과로 재현을 판정합니다. 다시 빌드한 PDF와 DOCX도 바이트 해시는 달라집니다.

## 5. 추가 심화 분석 및 분량 통제

**정신질환 연계**
- 주 근거는 DailyMed 라벨, CTD, ClinicalTrials.gov입니다. 임상시험 695건 중 292건(42.0%)이 오피오이드·벤조디아제핀 병용자를 제외해, 실제 병용 환자에 관한 근거가 부족합니다(Table 4c).
- Open Targets는 63개 유전자 패널을 배경으로 다시 검정했고 10개 용어 모두 유의하지 않았습니다(Table 4b). 그래서 연계 근거가 아닌 일관성 점검으로만 씁니다.

**개인별 부작용 차이**
- 메타돈 환자 179명 연구에서 `CYP2B6*6/*6` 동형접합자의 평균 QTc는 439 ms, 그 외 유전형은 421 ms였습니다(PMID: 17329992).
- 관련 변이의 인구집단 빈도는 다음과 같습니다(Table 4d, CPIC·NCBI ALFA).

| 변이 | 최고 집단 | 최저 집단 |
|---|---|---|
| `CYP2B6*6` | 사하라 이남 아프리카 37.49% | 동아시아 17.45% |
| `UGT2B15*2` | 유럽 52.53% | 동아시아 46.76% |
| `CYP2D6*10` | 동아시아 42.84% | 유럽 1.57% |
| `CYP2C19` PM+IM | 동아시아 59.03% | 유럽 28.63% |

- 유전형과 SSRI 병용이 겹칠 때의 영향은 **Tier 4 가설**입니다. 이를 직접 측정한 임상 자료는 없습니다.

**분량 통제:** 보고서는 최대 20쪽 기준에서 15쪽입니다. 본문은 5개 절로 압축하고 한계는 Table 6b 하나에 모았습니다.

---

## 부록 A. 시도·실수·개선 이력 (Audit Summary)

| 항목 | 초기 관찰 / 문제 | 적용한 수정 및 결과 |
|---|---|---|
| **BindingDB 수집** | 구형 axis2 SOAP 엔드포인트 HTTP 404 실패 | 공식 REST(`getLigandsByUniprots`)로 10개 UniProt 표적 **78,738행 복구** (22/22 DB 정상 수집) |
| **Open Targets 농축 편향** | 네트워크 유전자 `46/57`개가 사전 63-유전자 패널 출신이어서 전체 유전체 배경 Fisher 검정이 과대 농축 | 63-유전자 패널 배경으로 재적합(`0/10` 유의)해 순환성 제거; 정신질환 연계 주 근거를 DailyMed·CTD·ClinicalTrials.gov(`695`건 중 `42.0%` 병용 제외)로 전환 |
| **FAERS 데이터 누수 방지** | Stage-1 Axis 4에 FAERS 항이 포함되면 Stage-2 FAERS 검증과 순환 | `S_ClinPGx`에서 FAERS 항 완전 제거(FAERS-free 재정규화), Class-restricted ROR + 보정 4-층 Noren $\Omega$ + `rash` 음성 대조(`3/3` 핵심 조합 통과)로 독립 검증 |
| **INCB 식별자·명칭 함정** | 약어(`DMA`/`DOC`/`PMA`), CAS 오기(`PC 016` clonazolam), CTD 염 명칭(duloxetine MeSH `D000068736`), 미확정 이성질체(`PM 017`, `PT 002`) | 전체 화학명 조회·CAS 보정·MeSH 조회·35건 Stage-0 제외 규칙을 감사표(Table 1c)로 고정 |
| **Solar Pro 4 스킬 재현성** | 초기 실행에서 문장 반복·구버전 수치·인용 누락 발생 | 보고서 직접 수정 없이 `skill/` 프롬프트·스키마·자동 QA 게이트를 개선해 채택 실행이 2번째 시도에서 전체 게이트 통과 |

## 부록 B. 저장소 구성

```text
newnew/
├── data/
│   ├── data_provenance.json                           # 22개 DB 수집 시점·버전·행 수 기록
│   ├── raw/                                           # INCB 원자료 (incb_yellow_list.pdf 등)
│   └── processed/                                     # 정제·통합 DB 테이블 및 TWOSIDES 벤치마크
├── experiment/
│   ├── 00_audit_incb_full_funnel.py                   # INCB 354→319→50 전체 퍼널 감사
│   ├── 00_build_compound_registry.py                  # 64개 물질 식별자(INCB·PubChem·UniProt) 구축
│   ├── 01_collect_databases.py                        # 22개 DB 수집 및 BindingDB REST 복구
│   ├── 02_endpoint_geo_ortholog.py                    # GEO DEG + MyGene.info 인간 오솔로그 매핑
│   ├── 03_integrate_network_score.py                  # 4축 수렴 점수 및 순환성 제거 어블레이션
│   ├── 04_pgx_psych_faers_audit.py                    # ClinPGx·Open Targets·ClinicalTrials·FAERS·GTEx 감사
│   ├── 05_generate_figures.py                         # matplotlib 그림 13종 생성 (experiment/figures/)
│   ├── 06_sensitivity_and_benchmark_analyses.py       # 민감도·가중치·TWOSIDES 벤치마크
│   ├── 07_methadone_escitalopram_contrast.py          # Methadone + Escitalopram FAERS 대조
│   ├── 08_leakage_degree_audit.py                     # 차수 편향 잔차 및 FAERS 누수 감사
│   ├── lock_clinical_pmids_and_bindingdb.py           # 임상 문헌 PMID 및 BindingDB 복구 잠금
│   ├── lock_cross_source_join.py                      # 교차 출처 조인 검증 잠금
│   ├── lock_leakage_degree_audit_facts.py             # 누수·차수 감사 팩트 잠금
│   ├── lock_provenance_totals.py                      # DB 수·행 수 합계를 원장 기준으로 동기화
│   ├── lock_twosides_crosscheck.py                    # TWOSIDES 외부 교차검증 잠금
│   ├── build_analysis_summary.py                      # 요약 리포트(screening_analysis_summary.md) 생성
│   ├── verify_experiment_outputs.py                   # 실험 산출물·팩트·표 무결성 일괄 검증
│   ├── verified_facts.json                            # 보고서 팩트 잠금(Fact-Lock) 기준 파일
│   ├── integration_results.json                       # 4축 통합·어블레이션·포트폴리오 결과
│   ├── sensitivity_and_audit_analyses.json            # 민감도·차수·누수 감사 결과
│   ├── screening_analysis_summary.md                  # 핵심 스크리닝 분석 요약
│   ├── tables/                                        # 원천 근거표 6종 (table1_incb_database_provenance.md 등)
│   └── figures/                                       # 최종 그림 13종 (fig1 ~ fig13 PNG)
├── skill/
│   ├── SKILL.md                                       # 단일 스킬 문서 (한국어 지침 + 영문 사양 부록 3종)
│   ├── report_tables.py                               # 15개 표 결정론적 주입 모듈
│   ├── run_solar_report.py                            # Upstage Solar Pro 4 호출 및 3회 재현 실행기
│   ├── validate_and_build.py                          # 자동 QA 게이트 + PDF(ReportLab)/DOCX 빌더
│   └── finalize_submission.py                         # 채택 런 배포 + 빌드 + SHA-256 검증
├── report/
│   ├── final_report.md / .pdf / .docx                 # 최종 영문 보고서 (15쪽, ≤20쪽 준수)
│   ├── solar_generation_receipt.json                  # Solar Pro 4 모델·응답 ID·4종 파일 SHA-256
│   ├── solar_reproducibility_summary.json             # 채택 실행의 시도·수리 횟수 기록
│   ├── final_report_gate_log.txt                      # 채택 실행의 QA 게이트 통과 로그
│   └── solar_frozen_prompt.md                         # Solar Pro 4 프롬프트 스냅샷
├── requirements.txt
└── README.md
```

## 안전 범위 (Safety Scope)

> [!IMPORTANT]
> 본 저장소의 모든 분석은 공개 데이터베이스와 문헌을 기반으로 한 **이상반응 예방 목적의 계산적 가설 생성(Evidence Tier 4)** 연구입니다. 통제물질의 구매·합성·투여나 독성 강화 조합 탐색을 다루지 않으며, 제시된 결과는 임상 처방 권고나 검증된 해독제가 아닙니다.
