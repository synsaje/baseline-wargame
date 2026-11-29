# M. 거시 충격·시나리오 파라미터 레지스터 (2027-2033 비즈니스 워게임용)

- 작성일/조회일: 2026-11-28
- 원칙: 직접 열어 본 출처의 값만 기재한다. 열어 보지 못한 값은 `[확인 필요: 사유]`로 남긴다. '검색요약 기준'은 WebSearch 결과 요약에서만 확인했고 원문 페이지를 열지 못했다는 뜻이다(신뢰도 한 단계 낮춤).
- 계산 표시: '(자체계산)'은 열어 본 원자료(FRED 등)의 수치로 직접 계산한 값이다. 통계량(평균·표준편차)은 표본표준편차이며 연 단위 값 16개 안팎이라 꼬리 위험은 과소평가된다.
- 공통 한계: 미국 제조업 '실질 수요'의 직접 연간 계열은 확보하지 못했다. 미국은 제조업 산업생산(FRED IPMAN), 중국·유로존·세계는 세계은행 산업(건설 포함) 부가가치 성장률을 수요의 대리변수로 썼다. 부가가치와 수요는 같지 않다.

---

### 1. 지역별 제조업 수요(생산) 성장률 2010-2025와 세계 상품무역 물량

| 항목 | 내용 |
|---|---|
| 정의 | 연간 성장률(%). 미국=제조업 산업생산 연평균 지수의 전년 대비(자체계산). 중국·유로존·세계=산업(건설 포함) 부가가치 실질 성장률. 유로존은 제조업 부가가치 성장률도 병기 |
| 단위 | % / 년 |
| 미국(제조업 IP) | 평균 +0.81, 표준편차 2.93, 최소 -6.45(2020), 최대 +6.60(2010). 2009년 -13.67, 2008년 -4.50, 2020년 -6.45 |
| 중국(산업 부가가치) | 평균 6.35, 표준편차 2.79, 최소 2.13(2020), 최대 12.68(2010). 2009년 +10.29. 감속 추세(2010-12년 약 8-13%, 2023-25년 약 4.4-5.0%) |
| 유로존(산업 부가가치) | 평균 1.10, 표준편차 3.05, 최소 -5.94(2020), 최대 +7.40(2021). 2009년 -11.31 |
| 유로존(제조업 부가가치) | 평균 2.16, 표준편차 4.50, 최소 -6.95(2020), 최대 +10.87(2021). 2009년 -15.14 |
| 세계(산업 부가가치) | 평균 3.29, 표준편차 2.24, 최소 -2.36(2020), 최대 +7.82(2010). 2009년 -3.52 |
| 기타 지역(ASEAN) | [확인 필요: 세계은행 API가 ASEAN 집계를 반환하지 않아 미조회] |
| 세계 상품무역 물량 | WTO 발표 기준: 2009년 -12.2%, 2010년 +14.5%(수출물량), 2020년 -5.3%, 2021년 +9.8%, 2022년 2.3%, 2023년 -0.9%, 2024년 2.7%, 2025년 4.6%. CPB(별도 계열): 2022년 3.3%, 2023년 -1.2%, 2024년 1.8%. WTO 전망: 2026년 3.9%, 2027년 4.1%(2026.10). 2011-2019 연도별 값은 [확인 필요: 해당 연도 WTO 발표문 미개봉]. 발표 시점이 달라 개정 전 초기치가 섞여 있음 |
| 점추정(게임 기준값) | 미국 제조업 +1%/년, 중국 +5%, 유로존 +1~2%, 세계 무역 +3%. 충격 하한은 2009년형(미국 -14%, 세계 무역 -12%) |
| 출처 | World Bank, World Development Indicators NV.IND.TOTL.KD.ZG / NV.IND.MANF.KD.ZG (API, lastupdated 2026-11-11), https://api.worldbank.org/v2/country/USA;CHN;WLD;EMU/indicator/NV.IND.TOTL.KD.ZG ; Board of Governors, Industrial Production: Manufacturing (NAICS) (FRED IPMAN), https://fred.stlouisfed.org/series/IPMAN (갱신 2026-11-24); WTO, Global Trade Outlook and Statistics (March 2026 edition, Table 1), https://www.astrid-online.it/static/upload/wto-/wto-global-trade-outlook-2026.pdf ; WTO PRESS/598 (2010), https://www.wto.org/english/news_e/pres10_e/pr598_e.htm ; WTO PRESS/628 (2011), https://www.wto.org/english/news_e/pres11_e/pr628_e.htm ; WTO PRESS/876 (2021), https://www.wto.org/english/news_e/pres21_e/pr876_e.htm ; WTO PRESS/902 (2022), https://www.wto.org/english/news_e/pres22_e/pr902_e.htm ; WTO news item 8 Oct 2026, https://www.wto.org/english/news_e/news26_e/stat_08oct26_510_e.htm ; CPB, World Trade Monitor December 2024, https://cpb.nl/sites/default/files/omnidownload/CPB-World-Trade-Monitor-December-2024.pdf |
| 조회일 | 2026-11-28 |
| 신뢰도 | 중간. 미국·세계·무역은 높음, 대리변수 성격과 ASEAN 공백 때문에 종합은 중간 |
| 비고 | 미국 제조업 IP는 2007년 평균 107.27에서 2009년 88.44로 떨어졌고 2007.12 수준(108.4)을 2026.10까지 회복하지 못했다(FRED 자료 범위 내). '충격 이후 영구 수준 하락' 사례로 쓸 수 있다. WTO 2009년·2010년 값은 당시 발표 수치. 중국 2009년 +10.3%는 대규모 부양의 결과라 중국 경기후퇴의 하한 근거로 부적합 |

---

### 2. 제조업 제품 가격 인플레이션·디플레이션 2012-2025

| 항목 | 내용 |
|---|---|
| 정의 | 연평균 지수의 전년 대비 변화율(%, 자체계산) |
| 단위 | % / 년 |
| 미국 PPI 최종수요 완제품 | 평균 +2.40, 표준편차 4.20, 최소 -3.30(2015), 최대 +13.41(2022). 2020년 -1.33, 2021년 +8.91, 2025년 +1.99 |
| 미국 근원상품 CPI(식품·에너지 제외) | 평균 +0.99, 표준편차 2.63, 최소 -1.07(2024), 최대 +7.63(2022). 2013-2018년 대체로 0~-0.7%로 완만한 디플레이션, 2021-22년 급등 |
| 중국 PPI(산업 전체) | 2012-2022 평균 +0.72, 표준편차 4.16, 최소 -5.27(2015), 최대 +8.08(2021). 2024년 -2.2%(검색요약 기준, SCMP), 2025년 -2.6%(NBS 공표 확인). 2023년 [확인 필요: 연평균 미확보]. 제조업 한정 PPI는 [확인 필요: 계열 미확보], 산업 전체로 대체 |
| 유로존 제조업 생산자물가 | 2012-2022 평균 +2.07, 표준편차 5.00, 최소 -1.85(2020), 최대 +15.36(2022). 2023-2025 [확인 필요: FRED 계열이 2022.12에서 종료] |
| 점추정 | 평시 연 0~+2%(미국), 중국 -1~-2%(2024-25 디플레이션 지속), 유로존 +1~2%. 공급충격기 +8~13%(2021-22) |
| 출처 | BLS, PPI Final Demand: Finished Goods (FRED WPSFD49207), https://fred.stlouisfed.org/series/WPSFD49207 (갱신 2026-11-13); BLS, CPI: Commodities Less Food and Energy Commodities (FRED CUSR0000SACL1E), https://fred.stlouisfed.org/series/CUSR0000SACL1E (2025년은 10월 결측으로 11개월 평균); OECD/FRED, Producer Prices Index: Industrial Activities, Total for China (CHNPIEATI01GYM, 2022.12까지), https://fred.stlouisfed.org/series/CHNPIEATI01GYM ; OECD/FRED, Producer Prices Index: Manufacturing, Euro Area (PIEAMP01EZM661N), https://fred.stlouisfed.org/series/PIEAMP01EZM661N ; National Bureau of Statistics of China, Industrial Producer Price Indexes in December 2025, https://www.stats.gov.cn/english/PressRelease/202601/t20260112_1962293.html ; SCMP, China's consumer prices stay flat in 2025 amid focus on price wars, domestic demand, https://www.scmp.com/economy/economic-indicators/article/3339263/chinas-consumer-prices-stay-flat-2025-amid-focus-price-wars-domestic-demand (검색요약 기준) |
| 조회일 | 2026-11-28 |
| 신뢰도 | 미국 높음, 유로존·중국 중간(기간 불완전) |
| 비고 | 분포가 우편향이다. 2021-22 공급충격이 최대값을 만들었다. 수요가 꺼진 해(2015, 2020)에도 미국 완제품 가격은 -3%대까지만 내려갔다. 이 창에서 -4% 이하 연간 디플레이션은 없다 |

---

### 3. 실업 증가기 내구재 소비와 실업 탄력성 (미국)

| 항목 | 내용 |
|---|---|
| 정의 | 실질 개인소비지출 내구재(PCEDGC96, 월별 연율, 2017년 연쇄달러)의 고점 대비 저점 변동(%). 탄력성=변동률/실업률 상승폭(%p). 자체계산 |
| 2008-09 침체 | 2007.10 1,008.8 → 2009.04 840.3 = -16.7%. 실업률 2007.12 5.0% → 2009.10 10.0% = +5.0%p. 실업 1%p당 내구재 소비 약 -3.3%. 조회 구간이 2007.10부터라 진짜 고점은 더 앞일 수 있어 낙폭은 하한 [확인 필요: 2007.10 이전 월값 미조회] |
| 2020 침체 | 2020.02 1,600.5 → 2020.04 1,235.7 = -22.8%. 실업률 3.5% → 14.8% = +11.3%p. 실업 1%p당 약 -2.0%. 2020.05 1,605.9로 1개월 만에 전 고점 회복 |
| 회복 경로 | 2008-09: 저점(2009.04) 이후에도 2010.06 917.0으로 2007.10 대비 -9.1%(느린 회복). 2020: 정책지원으로 V자 |
| 점추정 | 장기 침체형 탄력성 -3.3, 봉쇄·정책지원형 -2.0. 범위 -2.0 ~ -3.3 |
| 출처 | BEA/FRED, Real Personal Consumption Expenditures: Durable Goods (PCEDGC96), https://fred.stlouisfed.org/series/PCEDGC96 (갱신 2026-11-25); BLS/FRED, Unemployment Rate (UNRATE), https://fred.stlouisfed.org/series/UNRATE (갱신 2026-11-06) |
| 조회일 | 2026-11-28 |
| 신뢰도 | 원자료 높음, 탄력성은 표본 2개라 중간 |
| 비고 | 두 침체의 소득지원·신용 조건이 달라 '탄력성'은 인과 계수가 아니라 기술적 비율이다. 구조적 대량실업 시나리오에서 정책지원이 약할 가능성이 있어 2008-09형(-3.3)을 보수적 기준으로 권한다 |

---

### 4. 체계적 교란에 의한 수요·생산 충격 유추 (사이버공격으로 세계 제조업 마비 가정)

| 항목 | 내용 |
|---|---|
| 정의 | 산업생산 고점 대비 저점 하락률(%)과 회복 개월 수 |
| 미국 전체 산업생산 2007.12→2009.06 | 101.17 → 83.80 = -17.2%, 하락 18개월. 2010.12에 92.62(고점 대비 -8.4%). 고점 회복 시점 [확인 필요: 2011년 이후 월별 미조회] |
| 미국 제조업 산업생산 2007.12→2009.06 | 108.44 → 85.99 = -20.7%. 2026.10까지 2007.12 수준 미회복(최고 후행치 103.93, 2018.09) |
| 미국 전체 산업생산 2020.02→2020.04 | 100.30 → 83.64 = -16.6%, 하락 2개월. 2021.12에도 99.54로 2020.02 대비 -0.8%. 완전 회복 월 [확인 필요: 2022년 이후 미조회] |
| 세계 산업생산 2020.04 | 전월 대비 -8.1%(CPB 초기 추정, 원문 확인), 3개월 모멘텀 -5.6%. 4월 저점·5월 반등(UNIDO·Brookings, 검색요약 기준) |
| 세계 산업생산 2008-09 고점 대비 저점 | [확인 필요: VoxEU 'A tale of three depressions' 등이 403 오류로 수치 미확보]. 참고로 세계 산업(건설 포함) 부가가치 연성장률은 2009년 -3.5%(세계은행) |
| 세계 교역물량 | 2009년 -12.2%, 2020년 -5.3%(연평균). 2020.04 월간 -12.1%(CPB 초기 추정) |
| 2021 반도체 부족 자동차 생산 손실 | AlixPartners 2021.09 예측: 2021년 7.7백만 대 손실(2021.05 예측은 3.9백만 대, 매출손실 $110B→$210B). 총 생산 84.6백만 대(Bloomberg 인용, 검색요약 기준)로 환산하면 5월 예측 4.6%, 9월 예측 약 9.1%(자체계산, 분모 출처 미확인). AlixPartners 원문에는 총 생산 분모가 없음 |
| 점추정(마비형 충격) | 저점 -15~-21%. 급락형(2020)은 2개월 하락 후 12~18개월 내 -1% 근처까지 회복, 장기형(2009)은 18개월 하락 후 제조업 수준 영구 손실 |
| 출처 | Board of Governors/FRED, Industrial Production: Total Index (INDPRO), https://fred.stlouisfed.org/series/INDPRO ; IPMAN(1번과 동일); CPB, World Trade Monitor April 2020 (25 June 2020 memo), https://estatistica.dgeconomia.gov.pt/wp-content/uploads/2020/06/CPB-World-Trade-Monitor-April-2020.pdf ; AlixPartners, press release 2021.09.23, http://www.alixpartners.com/newsroom/press-release-shortages-related-to-semiconductors-to-cost-the-auto-industry-210-billion-in-revenues-this-year-says-new-alixpartners-forecast/ ; Bloomberg, Automotive chip shortage cost estimate surges to $110 billion (2021.05.14), https://www.bloomberg.com/news/articles/2021-05-14/automotive-chip-shortage-cost-estimate-surges-to-110-billion (분모 인용, 원문 미개봉) |
| 조회일 | 2026-11-28 |
| 신뢰도 | 미국 수치 높음, 세계 수치 낮음~중간, 자동차 손실률 낮음 |
| 비고 | 사이버공격 마비는 수요 충격이 아니라 공급·가동 충격이다. RAND 시나리오는 이를 '제조업 마비'로 서술하나 규모를 명시하지 않는다(7번). 2020년형과 2009년형은 낙폭이 비슷하고 회복 속도가 다르다. 둘 다 '세계 동시 마비'보다 약한 충격일 가능성이 크며, 마비가 길어지는 경우는 외삽 영역이다 |

---

### 5. 생산 중단·가동 손실 유추

| 항목 | 내용 |
|---|---|
| 정의 | 공급충격으로 인한 생산 중단 기간 및 연간 생산 대비 손실률(%) |
| 2011 도호쿠 지진 | 일본 자동차 국내 생산 2011년 -12.8%(8.397백만 대, MarkLines 인용 JAMA) 또는 -13.8%(Ward's 인용 JAMA). 월별 3월 -57%, 4월 -60%(European Rubber Journal 인용, 모두 검색요약 기준). 3~4월 평년의 약 40% 수준에서 여름에 거의 정상화(MarkLines, 검색요약 기준). 연간 손실 약 13%, 최악 월 -60%, 회복 약 3~5개월 |
| 2011 태국 홍수 | 혼다 100,000대 이상 손실, 글로벌 생산의 약 3%(Nikkei 인용, TTAC, 검색요약 기준). 도요타 글로벌 260,000대 손실(Toyota 사사, 검색요약 기준). 닛산 태국 40,000대. 중단 기간 약 1.5~2개월(10~11월) |
| 2021 반도체 부족 | 4번 참조: 연간 생산 약 4.6~9.1%(AlixPartners 예측 기반) |
| 2025 Nexperia 사태 | 2025.10 말 중국 둥관 공장 웨이퍼 출하 중단, 혼다 멕시코 HR-V 라인 중단, 11월 17일 주간 재개 예상(검색요약 기준). 총 손실 대수·연간 비율 [확인 필요: 집계 자료 미확인] |
| 2025 희토류 수출통제 | 생산 손실 규모 [확인 필요: 미조회] |
| 점추정(마비 기간) | 지역·부문 단위 중단 6~10주, 연간 손실 3~13%. 세계 제조업 동시 마비는 역사적 유추가 없다. 상한은 [확인 필요: 근거 없음] |
| 출처 | MarkLines, FY2011 outlooks of Japanese OEMs and influence of Thailand flooding, https://www.marklines.com/en/report/rep1022_201111 ; Ward's Auto, JAMA Report Details Impact of Japan Earthquake, Pace of Recovery, https://wardsauto.com/industry/jama-report-details-impact-of-japan-earthquake-pace-of-recovery ; The Truth About Cars, Thai Flood Worse Than Earthquake, Tsunami, And Nuclear Meltdown (2011.10), https://www.thetruthaboutcars.com/2011/10/thai-flood-worse-than-earthquake-tsunami-and-nuclear-meltdown/ ; Toyota Motor Corporation, 75 Years of Toyota, Section 5, https://www.toyota-global.com/company/history_of_toyota/75years/text/leaping_forward_as_a_global_corporation/chapter5/section5/item2.html ; Tom's Hardware, Nexperia fallout threatens automobile production (2025.10), https://www.tomshardware.com/tech-industry/semiconductors/nexperia-fallout-threatens-automobile-production-as-japanese-carmakers-warn-of-supply-disruptions-while-european-companies-prep-assembly-line-shut-downs-mature-node-chip-market-in-crisis-as-supply-dwindles |
| 조회일 | 2026-11-28 |
| 신뢰도 | 낮음~중간(모두 검색요약 단계, 원문 미개봉) |
| 비고 | 격상하려면 JAMA 연감, 도요타·혼다 결산자료, ACEA 보도자료 원문을 열어야 한다 |

---

### 6. 무역정책 관세 경로

| 항목 | 내용 |
|---|---|
| 정의 | 미국의 대중국 평균 관세와 전체 교역상대국 평균 유효관세율의 변화(%p) |
| 대중국 평균 관세 | 2018년 개전 전 약 3%(PIIE, 검색요약 기준). 2020.02 19.3%(1단계 합의 후, PIIE 원문 확인). 15~16개월간 약 +16%p, 연 환산 약 +12%p/년(자체계산; PIIE 2026 워킹페이퍼는 +18%p로 서술, 검색요약 기준). 2024.09-2025.01 20.7%. 2025.05 초 정점 126.1%(약 3개월 +105%p). 2025.05.14 제네바 합의 후 51.7%. 2026.08.22 현재 35.2% |
| 전체 교역상대국 평균 유효관세율(예일 예산연구소) | 2025.04.07 22.5%(1909년 이후 최고, 사전 대체 기준), 관세 변화로 약 +20%p 암시(원문 확인), 즉 기저 약 2.4%(자체계산). 2025.04 정점 약 28%, 2025.10.30 17.9%(둘 다 검색요약 기준). 2026.04.08 11.8%(원문 확인), 대체 효과 후 2026 말 8.2% 전망 |
| 점추정/경로 범위 | 2018-19형 점진 경로: 대중 +12%p/년. 2025형 충격 경로: 전체 +15~20%p(수개월), 대중 +100%p(1분기). 협상 후 되돌림: 정점 대비 -40~-60%(대중 126%→52%→35%) |
| 출처 | Bown, C., US-China Trade War Tariffs: An Up-to-Date Chart, PIIE (as of 2026.08.22), https://www.piie.com/research/piie-charts/2019/us-china-trade-war-tariffs-date-chart ; The Budget Lab at Yale, State of U.S. Tariffs: Week of April 7, 2025, https://budgetlab.yale.edu/research/state-us-tariffs-week-april-7-2025 ; The Budget Lab at Yale, State of U.S. Tariffs: April 8, 2026, https://budgetlab.yale.edu/research/state-us-tariffs-april-8-2026 |
| 조회일 | 2026-11-28 |
| 신뢰도 | 높음(PIIE·예산연구소 원문). 2025 정점 28%·17.9%는 중간 |
| 비고 | 2026-11 최신 예산연구소 수치는 [확인 필요: 페이지 길이로 본문 판독 실패]. 법적 관세와 유효관세, 사전·사후 대체 기준이 다르다 |

---

### 7. RAND 'Infinite Potential' 시나리오 문서의 정량 파라미터

| 항목 | 내용 |
|---|---|
| 대상 문서 | (a) Infinite Potential—Insights on Economic and Societal Impacts Across Two Scenarios: After-Action Report from a Series of Day After Artificial General Intelligence Games, RR-A4767-4 (RAND, 2026.11.16, 28쪽; Shenk, Girven, Smith, Sytsma). (b) Infinite Potential: Insights from the Business and Civil Society Scenario, RR-A4767-1 (2026.04.13, 24쪽). (c) Infinite Potential: Insights from the Cyber Surprise Scenario, RR-A4626-1 (2026.03.09, 29쪽) |
| (a) RR-A4767-4 (PDF 전문 판독) | 문서가 밝힌 수치: 26회 게임(Economic Crisis, Business and Civil Society), 2025.04~2026.05 진행, 게임당 보통 10~16명·2시간, 시나리오 설정 시점은 12~18개월 후. **실업률·GDP 성장률·공격 규모·지속 기간의 수치 파라미터는 없다.** 질적 서술만 있다. 시나리오 1: 2026 말~2027 중반 AGI 달성, '기록적 GDP 성장과 대량 지식노동자 실직', 부채 악순환, 의회 교착, 중국 '무인공장'과 로봇 부품 수출통제. 시나리오 2: 2027 말 AGI 배치로 생산성 급증, 미국 대량실업·불평등·사회불안, 2028 초 AI 모델 기반 사이버공격이 제조업·핵심 인프라·로봇 시스템을 전 세계적으로 마비(귀속 불명: 적대국가 대 통제 이탈 AI). 실업 수준 등은 '발동 임계값' 예시 개념으로만 언급 |
| (b) RR-A4767-1 | 정량 파라미터 없음. 의사결정 주기 '수개월' 대 기술 진화 '수주·수시간'이라는 서술과 '인터넷 상실은 핵공격만큼 파괴적'이라는 비유뿐(초록 페이지 확인, 전문 미판독) |
| (c) RR-A4626-1 | 정량 파라미터 없음. 6회 진행, 중국의 사이버-AI 능력 배치를 가정한 정성 서술(초록 페이지 확인, 전문 미판독) |
| 관련 정량 문서 | RAND RR-A4220-1, Quantifying AI's Economic Potential: Growth Differentials Between Assistive and Autonomous Development Scenarios (Sytsma, 2025.10.08): 에이전트 세계가 도구 세계 대비 연 GDP 성장률 평균 +3.8%p, 중앙값 +2.6%p, 2045년 GDP 약 3.6배, AI 에이전트가 R&D 인력의 90% 이상이면 +25%p 이상. 안전·정렬 문제 해결 가정, 예측이 아닌 예시 시나리오 |
| 출처 | https://www.rand.org/pubs/research_reports/RRA4767-4.html ; PDF https://www.rand.org/content/dam/rand/pubs/research_reports/RRA4700/RRA4767-4/RAND_RRA4767-4.pdf ; https://www.rand.org/pubs/research_reports/RRA4767-1.html ; https://www.rand.org/pubs/research_reports/RRA4626-1.html ; https://www.rand.org/pubs/research_reports/RRA4220-1.html |
| 조회일 | 2026-11-28 |
| 신뢰도 | 높음(정량 부재 판정은 (a)는 전문, (b)(c)는 초록 기준) |
| 비고 | 워게임의 실업률·성장률은 RAND에서 가져올 수 없어 8번 등 외부 범위로 설정해야 한다. (b)(c) 전문에 숫자가 있을 가능성은 배제하지 못한다 |

---

### 8. AGI 시대 거시 변수 전망 범위

| 항목 | 내용 |
|---|---|
| 일자리 노출 비중 | IMF: 세계 고용의 약 40%, 선진국 약 60%, 신흥국 40%, 저소득국 26%(SDN/2024/001, 2024.01.14, 검색요약 기준). 펜실베이니아 와튼 예산모델: 현재 일자리의 약 42%, 노동소득의 약 40%가 노출(2025.09.08, 원문 확인). 골드만삭스: 미국·유럽 일자리의 약 3분의 2가 어느 정도 노출, 전일제 환산 3억 개(2023.03, 검색요약 기준). Anthropic: 일자리의 49%가 과업의 4분의 1 이상에서 Claude 사용(Economic Index 2026.01, 검색요약 기준); 관측 노출 기준 노동자 약 30%는 적용 0(Massenkoff & McCrory, 2026.03.05, 원문 확인) |
| 실제 자동화 비중 | 와튼: 노출 과업의 23%가 결국 자동화 가정, 현재 GDP의 10% 미만에 영향, 20년에 걸쳐 약 15%(원문 확인) |
| 실업 영향 | 골드만삭스: 미국 근로자의 6~7% 대체(범위 3~14%), 전환기 실업률 약 +0.5%p(검색요약 기준, 원문 403). 후속 약 9%(2026.10 IBTimes 보도, 검색요약 기준). Anthropic(2026.03): 노출 직종의 체계적 실업 증가 없음, 탐지 한계 약 1%p, 22~25세 노출 직종 진입률 월 약 0.5%p 하락(원문 확인). Amodei: 입문 사무직 절반 소멸, 실업률 10~20% 가능(Axios 인용, 연구결과가 아닌 개인 예측, 검색요약 기준). 와튼은 실업 전망 없음 |
| GDP 성장 효과 | 와튼: 수준 효과 +1.5%(2035), 약 +3%(2055), +3.7%(2075); 연성장 기여 정점 약 +0.2%p(2032), 장기 +0.04%p 미만(원문 확인). 골드만삭스: 10년 후 세계 GDP +7%(검색요약 기준, 원문 403). OECD: 고노출국 노동생산성 연 +0.4~1.3%p(시카고 연은 워킹페이퍼 인용, 2차, 검색요약 기준). RAND RR-A4220-1: 에이전트 세계 대 도구 세계 +3.8%p(평균)/+2.6%p(중앙값, 원문 확인) |
| 점추정/범위(워게임 브래킷) | 노출 40~60%, 실질 자동화 6~15%, 전환기 실업 +0.5~+2%p(주류 전문가), 극단 +10%p 이상은 Amodei 한 건의 발언에만 근거. 연 GDP 성장 기여 +0.04~+0.2%p(와튼) ~ +2.6~3.8%p(RAND, 자율 에이전트 가정) |
| 출처 | Cazzaniga et al., Gen-AI: Artificial Intelligence and the Future of Work, IMF Staff Discussion Note SDN/2024/001, https://www.imf.org/en/Publications/staff-discussion-notes/Issues/2024/01/14/Gen-AI-Artificial-Intelligence-and-the-Future-of-Work-542379 ; Penn Wharton Budget Model, The Projected Impact of Generative AI on Future Productivity Growth (2025.09.08), https://budgetmodel.wharton.upenn.edu/issues/2025/9/8/projected-impact-of-generative-ai-on-future-productivity-growth ; Briggs & Kodnani, The Potentially Large Effects of Artificial Intelligence on Economic Growth, Goldman Sachs (2023.03), https://www.goldmansachs.com/insights/articles/generative-ai-could-raise-global-gdp-by-7-percent ; Goldman Sachs, How Will AI Affect the Global Workforce?, https://www.goldmansachs.com/insights/articles/how-will-ai-affect-the-global-workforce ; Massenkoff & McCrory, Labor market impacts, Anthropic (2026.03.05), https://www.anthropic.com/research/labor-market-impacts ; Anthropic Economic Index, January 2026 report, https://www.anthropic.com/research/anthropic-economic-index-january-2026-report ; Axios, Anthropic study says job impact is more evolution than apocalypse (2026.01.15), https://axios.com/2026/01/15/anthropic-study-work-ai-jobs |
| 조회일 | 2026-11-28 |
| 신뢰도 | 와튼·Anthropic 노동시장 연구·RAND 높음(원문), 나머지 중간~낮음 |
| 비고 | '미국 지식노동자 대체'를 직접 말하는 수치는 확인하지 못했다. 노출(exposure)과 대체(displacement)는 다르고, 와튼·골드만삭스는 수준·전환기 효과를 말하므로 RAND 시나리오의 '기록적 GDP 성장과 대량 실직'은 주류 전망의 상단 바깥에 있다. 꼬리 시나리오로 명시해야 한다 |

---

### 9. 기업 할인율 브래킷과 산업재 EV/EBIT

| 항목 | 내용 |
|---|---|
| 내재 주식위험프리미엄(미국) | 2025년 말 기준(2026년 1월 갱신) 4.23%. 최근 6년: 2020 4.72, 2021 4.24, 2022 5.94, 2023 4.60, 2024 4.33, 2025 4.23(%) |
| 무위험(미국 10년물, Damodaran 기재) | 2025년 말 4.18%(2024 4.58, 2022-23 3.88) |
| 한국 국채 10년 | 약 3.875%(2026.11.05, ADB Asia Bonds Online, 검색요약 기준), 2026.10 말 약 4.0%. 11월 후속 값 [확인 필요: 확정 종가 미확인] |
| 자기자본비용 브래킷(자체계산) | 미국: 4.18% + β×4.23%. β=1이면 8.4%, β=1.2이면 9.3%. 한국 무위험(약 3.9~4.0%)을 쓰면 비슷한 수준이나 국가위험 가산은 [확인 필요: Damodaran 한국 국가위험 프리미엄 미조회]. 부채를 포함한 가중평균자본비용은 이보다 낮아지므로 7~10% 할인율은 합리적 범위를 포괄한다 |
| EV/EBIT(Damodaran, 2026.01, 전체 기업 기준) | 기계 21.33(105개사), 전기장비 45.34(112), 항공우주·방산 41.06(79), 자동차 부품 14.18(35), 엔지니어링·건설 25.69(48), 전자(일반) 30.48(114), 자동차·트럭 162.97(33, 이익이 작아 의미 없음), 전체 시장 31.12(5,994). EBITDA 양수 기업만: 기계 21.04, 전기장비 43.19, 자동차 부품 12.38, 전체 29.12 |
| 점추정 | 산업재(기계 중심) EV/EBIT 약 21배, 범위 14(자동차 부품)~45(전기장비). 시장 전체 약 31배 |
| 출처 | Damodaran, A., Historical Implied Equity Risk Premiums (Update January 2026), https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html ; Damodaran, A., Enterprise Value Multiples by Sector (US), Last Updated in January 2026, https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/vebitda.html ; ADB, Asia Bonds Online: Republic of Korea, https://asianbondsonline.adb.org/korea/ (검색요약 기준) |
| 조회일 | 2026-11-28 |
| 신뢰도 | 미국 ERP·무위험·EV/EBIT 높음(원문 확인), 한국 10년물 중간 |
| 비고 | Damodaran 월별 ERP는 2026.01 이후 4.2~4.3%대로 보도되나 [확인 필요: 11월 값 원문 미개봉]. EV/EBIT는 미국 상장기업 표본이며 한국 기업에는 낮은 멀티플이 일반적이라고 알려져 있으나 [확인 필요: 한국 산업재 멀티플 미조회]. 현재(2026.11) 미국 10년물 [확인 필요: 미조회] |

---

## 검증 현황 요약

- 원문을 직접 열어 확인: 1(미국·중국·유로존·세계 성장률, WTO 2009·2010·2020-2025), 2(미국 PPI·근원 CPI, 유로존·중국 FRED, NBS 2025), 3, 4(미국 IP, CPB 2020.04, AlixPartners), 6(PIIE, 예산연구소 2025.04·2026.04), 7 전체, 8(와튼, Anthropic 노동시장, RAND 4220-1), 9(Damodaran).
- 검색요약만 확인(원문 미개봉): 중국 2024 PPI, 도호쿠·태국 손실, 골드만삭스·IMF·Anthropic 지수 수치, 한국 10년물, 2025 예산연구소 정점(28%·17.9%).
- [확인 필요]: ASEAN 수요, 2011-2019 WTO 물량, 중국 2023 PPI, 유로존 PPI 2023-25, 세계 산업생산 2009 고점 대비 저점, 회복 개월 수, Nexperia·희토류 손실 규모, 미국 지식노동자 대체 직접 수치, 한국 산업재 멀티플.
