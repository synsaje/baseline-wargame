# baseline-wargame: 재현 패키지

논문 「다중 에이전트 비즈니스 워게임을 활용한 미래 시나리오별 기준 전략 도출」(Deriving Scenario-Specific Baseline Strategies through Multi-Agent Business Wargaming)의 시뮬레이터, 모수 대장, 분석 스크립트, 요약 결과를 담았다.
This repository holds the simulator, parameter register, analysis scripts, and summary results for the paper above (a rule-based proof of concept).

## 구성

| 폴더 | 내용 |
|---|---|
| `code/` | 시뮬레이터(`sim2.py`, 경쟁사 적응 확장 `sim3.py`), 모수 대장·추출(`params_agi.py`), 패널·최선 집합(`core.py`, `stats_np.py`), 성과표 생성(`table2.py`, `table3.py`), 분석·그림 스크립트 |
| `params/` | 모수 조사 기록(국가·주제별 출처와 값, 조회일 2026-11-28). 논문 부록 표 A1의 근거 |
| `results2/` | 입력 파일 `keyset.json`(`extras2.py`의 R·X 단계가 읽는 전략 목록)과 점검용 샘플 `A_table_sample.csv`만 있다. 성과표 CSV와 분석 결과(JSON)는 저장소에 넣지 않았고 아래 절차로 다시 만든다 |
| `review/coders/` | 표 1의 대조에 쓴 LLM 코더 둘의 코드북과 기록(사람 전문가의 대조가 아니다) |

## 환경

- Python 3.15.2, numpy 2.5.4, pandas 3.1.1(일부 분석), matplotlib 3.11.2(그림 스크립트만). `requirements.txt` 참고. 다른 버전에서의 동작은 확인하지 않았다.
- 성과표 생성은 프로세스 14개를 쓴다(`table2.run`의 `workers`). 점검에 쓴 PC는 논리 코어 16개 AMD 노트북 CPU다. 코어가 적으면 `workers`를 줄이면 된다.

## 먼저 할 것: 시뮬레이터가 같은 값을 내는지 확인(약 15초)

```
cd code
python check_repro.py
```

`results2/A_table_sample.csv`(주 성과표의 반복 0~4, 전략 244개, 시나리오 2개)를 다시 계산해 소수 5째 자리까지 대조한다. 난수 시드는 (시나리오, 반복 번호)로 고정이라 같은 값이 나와야 한다.

## 논문 결과를 처음부터 다시 만드는 순서

```
cd code
python table2.py A                 # 주 성과표 (반복 0~99), 14개 작업자에서 약 40초
python table2.py V                 # 독립 재생성 표 1개 (반복 100~199)
python extras2.py G 15             # 추가 재생성 표 15개 (반복 200~1699), 약 10분
python extras2.py R                # 경쟁사 반응 강도 (a2b.py의 입력)
python extras2.py W                # 정적(replay) 성과표 (a2b.py의 입력)
python extras2.py X                # 2턴 전략 전환 (a2b.py의 입력)
python extras2.py S                # 모수 민감도 (a2b.py의 입력), 약 5분
python a1b.py                      # 기준 전략 1차 도출 → results2/a1.json (a2b.py의 입력)
python a2b.py                      # 기준 전략, 재생성 분포, 교차 후회, 반응 강도, 전환, 민감도, 정적 분석 → results2/a2.json
```

그 밖의 분석(논문 표와의 대응):

| 스크립트 | 결과 | 논문 |
|---|---|---|
| `a2b.py` | `results2/a2.json` | Ⅳ.1~Ⅳ.4, 표 2~4, 부록 표 A3, A4 |
| `h5_split.py`(저장소 최상위에서 `python code/h5_split.py`) | `results2/h5_split.json` | Ⅳ.3, 학습 30회·검증 30회 교차 분리 |
| `extra_v21.py` ~ `extra_v24.py` | `results2/v21_extra.json` ~ `v24_extra.json` | Ⅳ.1~Ⅳ.2(독립 재생성 16개 재현, 상위 5개 대안, 시험 횟수별 패널), 잔존가치와 쌍체 표준오차 |
| `table3.py mimic\|br ...`, `a3.py`, `a4.py` | `results3/a3.json`, `results3/v26.json`(`a4.py`) | Ⅳ.5, 표 5 (경쟁사 모방, 자체 최적화) |
| `global_sens.py`, `global_boot.py` | `v27_global.json`, `v29_global_boot.json` | Ⅳ.6, 부록 표 A5 (전역 민감도와 부트스트랩 구간) |
| `v30_extra.py`, `new_null.py gen\|an` | `v30_extra.json`, `v31_null.json` | Ⅳ.6, 부록 표 A7 (영 대조, 선택-평가 분리, 쌍체 표준오차) |
| `pstar_ci.py` | `v31_pstar.json` | Ⅳ.3 (손익분기 가중치 약 17%와 표집 구간) |
| `v33_extra.py panel\|grid` | `v33_panel.json`, `v33_cand.json`, `v33_grid.json` | 부록 표 A6, 표 6 (패널 크기·효용 구성, 5점 격자) |
| `speed_v37.py gen\|time\|conv` | `v37_timing.json`, `v37_conv.json` | Ⅳ.7, 부록 표 A8 |
| `figs.py`, `fig_proc.py`, `fig_arch.py` | 그림 파일(`figures/`) | 그림 1~4 |

분석 결과(JSON)와 성과표(CSV)는 저장소에 없고, 위 스크립트가 `results2/`, `results3/`에 만든다(`.gitignore`로 제외). 앞 단계의 결과를 읽는 스크립트는 순서를 지켜야 한다.

- `a2b.py`는 `a1b.py`의 `results2/a1.json`과 성과표 CSV를 읽는다.
- `extra_v22.py`와 `figs.py`는 `a2b.py`의 `results2/a2.json`을 읽고, `extra_v24.py`는 `a2.json`과 `extra_v22.py`의 `v22_extra.json`을 읽는다.
- `v33_extra.py grid`는 `v33_extra.py panel`의 `v33_cand.json`이 있으면 읽는다.

## 모수 대장과 고정 상수

- 38개 모수의 범위·등급(A 실측, B 유사사례, C 가정)·출처는 `code/params_agi.py`의 `REGISTER`와 `params/*.md`에 있다.
- 모수 대장 밖에 코드에 고정된 상수(로짓 점유율 가중, 보복 항의 크기 등)는 `code/sim2.py`와 `code/sim3.py`에 있다. 논문 본문에는 적지 않았으므로 숫자까지 재현하려면 이 코드를 쓰면 된다.

## 한계

- 전략가 에이전트는 LLM이 아니라 성과표를 표집하는 규칙 기반 의사결정자다. 이 패키지는 규칙 기반 개념 증명이며 LLM 전략가를 쓰는 코드는 없다.
- 라이선스는 아직 정하지 않았다. 공개하기 전에 정한다.
