"""H5 분리표본 점검: 학습 30회(0-29)에서 전략을 고르고 검증 30회(30-59)에서 평가."""
import pandas as pd, numpy as np, json
X=pd.read_csv('results2/X_switch.csv'); A=pd.read_csv('results2/A_table.csv')
A=A[A.lam==1.0]; A=A[A.pol!='adaptive'] if (A.pol=='adaptive').any() else A
X['p1']=X.pol.str.split('~').str[0]; X['p2']=X.pol.str.split('~').str[1]
R=lambda lo,hi:(lambda d:d[(d.rep>=lo)&(d.rep<hi)])
def run(tr,te):
    # commit: 두 시나리오 평균이 가장 큰 단일 전략
    def mean_by(d,keys): return d.groupby(keys).npv.mean()
    a_tr=R(*tr)(A); com=a_tr.groupby('pol').npv.mean().unstack if False else a_tr.pivot_table(index='pol',columns='scn',values='npv',aggfunc='mean')
    c_star=com.mean(axis=1).idxmax()
    # known: 시나리오별 최선
    k_star={s:com[s].idxmax() for s in ['EC','BCS']}
    # switch: p1 선택(후보 7), p2는 (scn,p1)별 최선
    x_tr=R(*tr)(X); g=x_tr.groupby(['p1','scn','p2']).npv.mean()
    best_p2={(p1,s):g.loc[p1,s].idxmax() for p1 in x_tr.p1.unique() for s in ['EC','BCS']}
    val={p1:np.mean([g.loc[p1,s].max() for s in ['EC','BCS']]) for p1 in x_tr.p1.unique()}
    p1_star=max(val,key=val.get)
    out={}
    a_te=R(*te)(A); x_te=R(*te)(X)
    reps=sorted(a_te.rep.unique())
    def per_rep(fn): return np.array([np.mean([fn(s,r) for s in ['EC','BCS']]) for r in reps])
    ai=a_te.set_index(['scn','pol','rep']).npv; xi=x_te.set_index(['scn','p1','p2','rep']).npv
    com_v=per_rep(lambda s,r: ai[(s,c_star,r)])
    kn_v=per_rep(lambda s,r: ai[(s,k_star[s],r)])
    sw_v=per_rep(lambda s,r: xi[(s,p1_star,best_p2[(p1_star,s)],r)])
    se=lambda d:float(d.std(ddof=1)/np.sqrt(len(d)))
    return dict(c_star=c_star,p1_star=p1_star,n=len(reps),commit=float(com_v.mean()),switch=float(sw_v.mean()),known=float(kn_v.mean()),
        sw_minus_commit=float((sw_v-com_v).mean()),se_sw_commit=se(sw_v-com_v),kn_minus_commit=float((kn_v-com_v).mean()),share=float((sw_v-com_v).mean()/(kn_v-com_v).mean()))
res={'train0-29_test30-59':run((0,30),(30,60)),'train30-59_test0-29':run((30,60),(0,30)),'insample0-59':run((0,60),(0,60))}
for k,v in res.items(): print(k,v)
json.dump(res,open('results2/h5_split.json','w'),ensure_ascii=False,indent=1)

# ---- 보강: 분기 정보 없이 쓰는 최선의 2단계 경로(공통 p1,p2)와 비교
def run2(tr,te):
    x_tr=R(*tr)(X); g=x_tr.groupby(['p1','p2','scn']).npv.mean().unstack()
    nob=g.mean(axis=1).idxmax()                    # 공통 (p1,p2)
    g2=x_tr.groupby(['p1','scn','p2']).npv.mean()
    p1v={p1:np.mean([g2.loc[p1,s].max() for s in ['EC','BCS']]) for p1 in x_tr.p1.unique()}
    p1s=max(p1v,key=p1v.get); bp2={s:g2.loc[p1s,s].idxmax() for s in ['EC','BCS']}
    kn={s:g[s].idxmax() for s in ['EC','BCS']}     # 분기를 미리 아는 최선 경로
    x_te=R(*te)(X).set_index(['scn','p1','p2','rep']).npv; reps=sorted(R(*te)(X).rep.unique())
    m=lambda f: np.array([np.mean([f(s,r) for s in ['EC','BCS']]) for r in reps])
    a=m(lambda s,r:x_te[(s,nob[0],nob[1],r)]); b=m(lambda s,r:x_te[(s,p1s,bp2[s],r)]); c=m(lambda s,r:x_te[(s,kn[s][0],kn[s][1],r)])
    se=lambda d:float(d.std(ddof=1)/np.sqrt(len(d)))
    return dict(nobranch_path=nob,nobranch=float(a.mean()),switch=float(b.mean()),known_path=float(c.mean()),info_value=float((b-a).mean()),se_info=se(b-a),upper_gap=float((c-a).mean()))
res2={'train0-29_test30-59':run2((0,30),(30,60)),'train30-59_test0-29':run2((30,60),(0,30))}
for k,v in res2.items(): print(k,v)
json.dump(res2,open('results2/h5_split2.json','w'),ensure_ascii=False,indent=1)
