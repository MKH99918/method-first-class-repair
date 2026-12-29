"""Recompute paired results from the frozen CSVs. No inference or test execution."""
from pathlib import Path
import pandas as pd, random
from scipy.stats import binomtest
base=Path(__file__).resolve().parent
archive=base.parent/'experiments'
out=base.parent/'output'
def read(name):
    folder='data' if name in ('study1_audit.csv','cascaded_outcomes.csv','outcomes.csv') else 'reports'
    return pd.read_csv(archive/folder/name)
d=read('study1_audit.csv')
c=read('cascaded_outcomes.csv')
w=read('pareto_master_4models.csv')
old=read('outcomes.csv')
names=['Local 7B','Cloud Qwen']
models=['local','qwen38','deepseekv41','kimi25']
datasets=['classeval','classevaltdd','classevalpro']
def exact(win,loss):
    return binomtest(int(win),int(win+loss)).pvalue if win+loss else 1
def boot(diff):
    rng=random.Random(42)
    v=list(diff)
    q=sorted(sum(v[rng.randrange(100)] for j in range(100))/100 for i in range(10000))
    return q[250],q[9750]
def check():
    if not __debug__: raise RuntimeError('Run without -O to enable validation')
    out.mkdir(exist_ok=True)
    assert len(d)==200 and not d.duplicated(['model','task_id']).any()
    assert len(c)==4500 and len(old)==4600
    assert not c.duplicated(['model','dataset','mode','task_id']).any()
    assert not old.duplicated(['run','task_id']).any()
    old.groupby('run').passed.agg(['size','sum']).to_csv(out/'legacy.csv')
    for tag,g in d.groupby('model'):
        g=g.sort_values('task_id')
        for a in read('controlled_tdd_'+tag+'_summary.csv').itertuples():
            k=a.group
            assert (g[k+'_private'].sum(),g[k+'_public'].sum(),g[k+'_total_tokens'].sum())==(a.private_passed,a.public_passed,a.total_tokens)
            if k!='A':
                assert (g[k+'_total_tokens']-g.A_total_tokens==g[k+'_repair_tokens']).all()
                assert (g.loc[g.A_public==1,k+'_repair_tokens']==0).all()
        for a in read('controlled_tdd_'+tag+'_paired.csv').itertuples():
            x,y=a.comparison.split('_vs_')
            dif=g[x+'_private']-g[y+'_private']
            assert ((dif>0).sum(),(dif<0).sum())==(a.g1_only,a.g2_only)
            assert abs(exact(a.g1_only,a.g2_only)-a.mcnemar_p)<0.000001
            if a.comparison in ['D_vs_B','D_vs_A','B_vs_A']:
                assert boot(dif*100)==(a.ci95_pass_lo,a.ci95_pass_hi)
                lo,hi=boot(g[x+'_total_tokens']-g[y+'_total_tokens'])
                assert max(abs(lo-a.ci95_tok_lo),abs(hi-a.ci95_tok_hi))<0.051
        h=g[g.A_public==0].copy()
        h['saving']=h.B_repair_tokens-h.D_repair_tokens
        h['scope']=h.initial_failing_methods.clip(upper=3)
        print(tag, 'net',h.saving.sum(),'small scope %',100*h[h.scope.isin([1,2])].saving.sum()/h.saving.sum(),'neither %',100*h[(h.B_private+h.D_private)==0].saving.sum()/h.saving.sum())
        print(h.groupby('scope')[['B_repair_tokens','D_repair_tokens','B_private','D_private','A_private','saving']].sum().to_string())
        print(h.groupby(['B_private','D_private']).saving.agg(['sum','size']))
        print('threshold overshoots',[(a,(h[a+'_repair_tokens']>3600).sum()) for a in 'BDEF'])
        print('length stops in D',h.D_code_length.sum(),(h.D_code_length>0).sum())
        print('new public passes also passing private',[(a,len(h[(h[a+'_public']==1)&(h[a+'_private']==1)])) for a in 'BD'])
    for i,m in enumerate(models):
        for j,b in enumerate(datasets):
            a=w.iloc[4*i+j]
            s=c[(c.model==m)&(c.dataset==b)]
            mat=s.pivot(index='task_id',columns='mode',values='passed')
            assert len(mat)==a.N and mat.no_sysml.sum()==a.direct_pass and mat.cascaded.sum()==a.cascaded_pass
            raw=s[s['mode']=='no_sysml'].total_tokens
            total=read('pareto_local_all3.csv').iloc[2].direct_tokens if raw.isna().all() else raw.sum()
            assert (total,s[s['mode']=='cascaded'].total_tokens.sum())==(a.direct_tokens,a.cascaded_tokens)
            assert abs(exact((mat.cascaded>mat.no_sysml).sum(),(mat.cascaded<mat.no_sysml).sum())-a.mcnemar_p)<1e-6
        sub=w.iloc[4*i:4*i+3]
        print(m,sub.gain_pp.mean(),100*(1-sub.cascaded_tokens.sum()/sub.direct_tokens.sum()))
    s=c[(c.model=='qwen38')&(c.dataset=='classeval')]
    ab=read('ablation_ch4_qwen38_classeval.csv')
    for j,k in enumerate(['no_sysml','cascaded',None,'wo_gate2','wo_local_ast','wo_compaction','tier2_wo_sysml','tier2_full']):
        if k is None:continue
        t=s[s['mode']==k]
        assert (t.passed.sum(),t.total_tokens.sum())==(ab.iloc[j].passed,ab.iloc[j].total_tokens)
    mat=s.pivot(index='task_id',columns='mode',values='passed')
    print('variant only / cascade only')
    for k in mat:print(k,(mat[k]>mat.cascaded).sum(),(mat[k]<mat.cascaded).sum())
    print('Checks passed.')
if __name__=='__main__':check()
