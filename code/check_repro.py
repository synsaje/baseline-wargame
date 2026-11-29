"""재현 점검: 시뮬레이터가 논문의 주 성과표(A_table)와 같은 값을 내는지 샘플로 확인한다.
python check_repro.py  → results2/A_table_sample.csv(반복 0~4, 전략 244개, 시나리오 2개)의 NPV를 다시 계산해 소수 5째 자리까지 대조한다(약 20초)."""
import csv, os, sys
import sim2 as S
HERE = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(HERE, '..', 'results2', 'A_table_sample.csv')
PS = S.policy_space(); bad = n = 0
for r in csv.DictReader(open(fn, encoding='utf-8')):
    v = round(S.run_one(r['scn'], PS[r['pol']], int(r['rep']), float(r['lam']))['npv'], 5); n += 1
    if abs(v - float(r['npv'])) > 1e-9: bad += 1
print(f'{n - bad}/{n} 일치'); sys.exit(1 if bad else 0)
