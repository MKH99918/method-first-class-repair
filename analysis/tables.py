"""Export the seven manuscript tables and task decompositions without inference."""
from verify import d, c, w, read, out, models, datasets, old, archive
import ast
import pandas as pd

def export():
    folder=out/'tables'
    folder.mkdir(parents=True,exist_ok=True)
    def save(name,rows):
        pd.DataFrame(rows).to_csv(folder/(name+'.csv'),index=False)
    limits={n.targets[0].id:n.value.value for n in ast.parse((archive/'run_controlled_tdd.py').read_text(encoding='utf8')).body
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and isinstance(n.value,ast.Constant)}
    assert [limits[k] for k in ['MAX_REPAIR_ROUNDS','REPAIR_BUDGET_CAP','MAX_FAIL_METHODS_FOR_LOCAL']]==[2,3600,2]
    full=limits['FULL_REPAIR_MAX_TOKENS']
    save('T1_policies',[dict(group=k,policy=policy,prior_step=prior,code_limit=limit) for k,policy,prior,limit in [
        ('A','Draft','Initial generation',limits['R1_MAX_TOKENS']),('B','Whole-Class','None',full),
        ('D','Method-First','AST localization',f"{limits['LOCAL_MAX_TOKENS']} or {full}"),
        ('E','Text-Plan','Text plan (260)',full),('F','SysML-Plan','Two diagrams (2 x 220)',full)]])
    rows,paired,scopes,parts=[],[],[],[]
    for model,g in d.groupby('model'):
        for k in 'ABDEF':
            y=g[k+'_private']
            t=g[k+'_total_tokens']
            r=t-g.A_total_tokens
            rows.append(dict(model=model,group=k,public=g[k+'_public'].sum(),private=y.sum(),
              fixed=(y>g.A_private).sum(),lost=(y<g.A_private).sum(),total=t.sum(),repair=r.sum(),
              tokens_per_pass=round(t.sum()/y.sum()),over=(r>limits['REPAIR_BUDGET_CAP']).sum(),
              rounds=0 if k=='A' else g[k+'_rounds'].mean()))
        p=read(f'controlled_tdd_{model}_paired.csv').set_index('comparison')
        paired.append(p.loc[['D_vs_B','D_vs_A','B_vs_A']].reset_index())
        h=g[g.A_public==0].copy()
        h['saved']=h.B_total_tokens-h.D_total_tokens
        assert h.saved.sum()==(g.B_total_tokens-g.D_total_tokens).sum()
        for f in [1,2,3,0]:
            a=h[h.initial_failing_methods.clip(upper=3)==f]
            scopes.append(dict(model=model,scope={0:'unmapped',1:'one',2:'two',3:'3+'}[f],
                n=len(a),A=a.A_private.sum(),B=a.B_private.sum(),D=a.D_private.sum(),
                D_only=(a.D_private>a.B_private).sum(),B_only=(a.B_private>a.D_private).sum(),
                fallback=(a.D_fallback_calls>0).sum(),B_tokens=a.B_repair_tokens.sum(),
                D_tokens=a.D_repair_tokens.sum(),saved=a.saved.sum(),share_pct=100*a.saved.sum()/h.saved.sum()))
        for b,y in [(0,0),(0,1),(1,0),(1,1)]:
            a=h[(h.B_private==b)&(h.D_private==y)]
            parts.append(dict(model=model,B_pass=b,D_pass=y,n=len(a),saved=a.saved.sum(),
                              share_pct=100*a.saved.sum()/h.saved.sum()))
    save('T2_outcomes',rows)
    save('T3_paired',pd.concat(paired))
    save('T4_scope',scopes)
    save('RQ2_outcome_partition',parts)
    workflow=[]
    for i,m in enumerate(models):
        for j,b in enumerate(datasets):
            a=w.iloc[4*i+j]
            z=c[(c.model==m)&(c.dataset==b)].pivot(index='task_id',columns='mode',values='passed')
            workflow.append(dict(model=m,benchmark=b,n=len(z),direct=z.no_sysml.sum(),
               cascade=z.cascaded.sum(),wins=(z.cascaded>z.no_sysml).sum(),losses=(z.cascaded<z.no_sysml).sum(),
               direct_tokens=int(a.direct_tokens),cascade_tokens=int(a.cascaded_tokens),
               rounds=a.avg_rounds,p=a.mcnemar_p,held_out=(i==0 and j==1)))
    save('T5_workflows',workflow)
    z=c[(c.model=='qwen38')&(c.dataset=='classeval')].pivot(index='task_id',columns='mode',values='passed')
    v=read('ablation_ch4_qwen38_classeval.csv')
    v['strategy']=['Direct','Default Cascade','Two-round estimate','No diagnostic stopping',
                   'Whole-class requests','Original prompt and larger limit','Coordinated revision','Coordinated revision with diagrams']
    for i,k in enumerate(['no_sysml',None,None,'wo_gate2','wo_local_ast','wo_compaction','tier2_wo_sysml','tier2_full']):
        if k:
            v.loc[i,'variant_only']=(z[k]>z.cascaded).sum()
            v.loc[i,'default_only']=(z[k]<z.cascaded).sum()
    save('T6_variants',v[['strategy','passed','variant_only','default_only','prompt_tokens','completion_tokens','total_tokens','delta_tokens_vs_full_pct']])
    counts=old.groupby('run').passed.sum()
    save('T7_earlier',[dict(model=m,benchmark=b,direct=counts[m+'-'+b+'-no_sysml'],adaptive=counts[m+'-'+b+'-adaptive']) for m in ['local','qwen38','api','kimi25'] for b in datasets])
    save('RQ2_disagreements',d.loc[d.D_private!=d.B_private,['model','task_id','initial_failing_methods','A_total_tokens','B_total_tokens','D_total_tokens','B_private','D_private','B_changed_method_asts','D_changed_method_asts','D_code_length']])
    print('Exported manuscript tables and RQ2 partitions to output/tables.')
if __name__=='__main__':
    export()
