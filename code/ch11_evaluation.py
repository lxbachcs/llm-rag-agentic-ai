"""Evaluation arithmetic on authored outputs; no model or human study is run."""
from pathlib import Path
import json,math,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def binary(values):
    a=np.asarray(values)
    if a.ndim!=1 or len(a)==0 or not np.all(np.isin(a,[0,1])):
        raise ValueError('Nonempty one-dimensional binary observations required')
    return a.astype(float)

def wilson(successes,n,z=1.96):
    if type(n) is not int or type(successes) is not int or n<=0 or not 0<=successes<=n:
        raise ValueError('Valid integer counts required')
    if not math.isfinite(z) or z<=0:raise ValueError('Positive finite z required')
    p=successes/n;den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0.,center-half),min(1.,center+half)]

def paired_bootstrap(a,b,repeats=20000,seed=2026):
    a=binary(a);b=binary(b)
    if a.shape!=b.shape:raise ValueError('Paired arrays must have the same length')
    if type(repeats) is not int or repeats<1:raise ValueError('Positive repeat count required')
    delta=b-a;rng=np.random.default_rng(seed)
    samples=delta[rng.integers(0,len(delta),size=(repeats,len(delta)))].mean(axis=1)
    return {'difference':float(delta.mean()),'interval_95_percentile':np.quantile(samples,[.025,.975],method='linear').tolist(),
            'replicates':repeats,'seed':seed,'quantile_method':'linear','resampling_unit':'paired request row'},samples

def selective(confidence,correct,threshold):
    y=binary(correct);p=np.asarray(confidence,dtype=float)
    if p.shape!=y.shape or not np.all(np.isfinite(p)) or np.any((p<0)|(p>1)):
        raise ValueError('Matching finite confidence values in [0,1] required')
    if not math.isfinite(threshold) or not 0<=threshold<=1:raise ValueError('Threshold must be in [0,1]')
    chosen=p>=threshold;n=int(chosen.sum());good=int(y[chosen].sum())
    return {'threshold':threshold,'answered':n,'correct_answered':good,'coverage':n/len(y),
            'answer_precision':good/n if n else None,'selective_risk':1-good/n if n else None}

def calibration(confidence,correct,edges=(0,.5,.8,1)):
    selective(confidence,correct,0)
    p=np.asarray(confidence,dtype=float);y=binary(correct);edges=np.asarray(edges,dtype=float)
    if edges.ndim!=1 or len(edges)<2 or not np.all(np.isfinite(edges)) or edges[0]!=0 or edges[-1]!=1 or np.any(np.diff(edges)<=0):
        raise ValueError('Increasing bin edges from zero to one required')
    bins=[];ece=0.
    for i,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
        mask=(p>=lo)&((p<=hi) if i==len(edges)-2 else (p<hi));n=int(mask.sum())
        conf=float(p[mask].mean()) if n else None;acc=float(y[mask].mean()) if n else None
        if n:ece+=n/len(y)*abs(conf-acc)
        bins.append({'lower':float(lo),'upper':float(hi),'n':n,'mean_confidence':conf,'accuracy':acc})
    return {'brier':float(np.mean((p-y)**2)),'ece':ece,'bins':bins}

def confusion(reference,predicted):
    y=binary(reference);p=binary(predicted)
    if y.shape!=p.shape:raise ValueError('Matching labels required')
    tp=int(((y==1)&(p==1)).sum());fn=int(((y==1)&(p==0)).sum())
    fp=int(((y==0)&(p==1)).sum());tn=int(((y==0)&(p==0)).sum())
    return {'tp':tp,'fn':fn,'fp':fp,'tn':tn,'accuracy':(tp+tn)/len(y),
            'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None}

def citation_metrics(claims):
    links=[x for c in claims for x in c['links']]
    return {'claims':len(claims),'links':len(links),
            'context_support_fraction':sum(c['context_supported'] for c in claims)/len(claims) if claims else None,
            'citation_precision':sum(x['supports'] for x in links)/len(links) if links else None,
            'citation_completeness':sum(any(x['supports'] for x in c['links']) for c in claims)/len(claims) if claims else None}

def plot_evaluation(boot,samples,calib):
    """Paired bootstrap distribution and reliability diagram, in the book style."""
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.apply()
    fig,axes=plt.subplots(1,2,figsize=(fs.TEXT_WIDTH,2.6),gridspec_kw={'width_ratios':[1.15,1]})
    ax=axes[0];lo,hi=boot['interval_95_percentile']
    ax.axvspan(lo,hi,color=fs.OCHRE_LIGHT,lw=0,zorder=0)
    ax.hist(samples,bins=np.arange(-.52,.61,1/24),color=fs.BLUE_RAMP[0],edgecolor='white',linewidth=.6,zorder=2)
    ax.axvline(0,color=fs.INK,lw=.8,zorder=3)
    ax.axvline(boot['difference'],color=fs.BRICK,lw=1.3,ls=(0,(4,2)),zorder=3)
    top=ax.get_ylim()[1]*1.18;ax.set_ylim(0,top)
    ax.text(boot['difference']+.02,top*.93,f'observed {boot["difference"]:+.3f}',color=fs.BRICK,fontsize=7.5,va='top')
    ax.text(lo-.015,top*.7,f'95% interval\n[{lo:+.3f}, {hi:+.3f}]',color=fs.OCHRE,fontsize=7.2,va='top',ha='right')
    ax.text(-.015,top*.97,'no difference',color=fs.INK,fontsize=7,ha='right',va='top')
    ax.set(xlabel='B minus A task-success fraction',ylabel='Bootstrap replicates',xlim=(-.55,.62))
    ax.grid(axis='x',visible=False)
    ax.set_title('Paired bootstrap',loc='left')
    ax=axes[1];bins=calib['bins']
    x=np.array([b['mean_confidence'] for b in bins]);y=np.array([b['accuracy'] for b in bins]);n=np.array([b['n'] for b in bins])
    ax.plot([0,1],[0,1],color=fs.MUTED,lw=.8,ls=':',zorder=1)
    ax.text(.1,.2,'perfect calibration',fontsize=7,color=fs.MUTED,ha='left',va='bottom',rotation=45,rotation_mode='anchor')
    for xi,yi in zip(x,y):ax.plot([xi,xi],[xi,yi],color=fs.BRICK,lw=1.2,alpha=.75,zorder=2)
    ax.plot(x,y,color=fs.BLUE,lw=1.2,zorder=3)
    ax.scatter(x,y,s=26*n,color=fs.BLUE,edgecolor='white',linewidth=1,zorder=4)
    for xi,yi,ni,off in zip(x,y,n,[(9,2),(-8,7),(9,-4)]):
        ax.annotate(f'$n={ni}$',(xi,yi),xytext=off,textcoords='offset points',fontsize=7.5,ha='left' if off[0]>0 else 'right',color=fs.INK)
    ax.text(.04,.96,f'ECE = {calib["ece"]:.3f}',fontsize=7.5,va='top',color=fs.INK)
    ax.set(xlabel='Mean confidence in bin',ylabel='Observed correctness',xlim=(0,1),ylim=(-.06,1.04),aspect='equal')
    ax.set_title('Reliability diagram',loc='left')
    fig.tight_layout(w_pad=2.0)
    fs.save(fig,ROOT/'book/figures/ch11-evaluation.pdf')

def plot_risk_coverage(confidence,correct):
    """Selective risk against answer coverage for every confidence threshold in the fixture."""
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.apply()
    points=[selective(confidence,correct,t) for t in sorted(set(confidence),reverse=True)]
    cov=np.array([q['coverage'] for q in points]);risk=np.array([q['selective_risk'] for q in points])
    thr=[q['threshold'] for q in points]
    fig,ax=plt.subplots(figsize=(4.45,2.75))
    ax.axhline(risk[-1],color=fs.MUTED,lw=.7,ls=':')
    ax.text(.02,risk[-1]+.015,'answer everything',fontsize=7,color=fs.MUTED,va='bottom')
    ax.plot(cov,risk,color=fs.BLUE,lw=1.4,zorder=2)
    ax.scatter(cov,risk,s=24,color=fs.BLUE,edgecolor='white',linewidth=.8,zorder=3)
    # Label points by the thresholds used in the text; any tau in (0.4, 0.55] also gives coverage 0.7.
    marks={.3:('0.85',(6,5),'left'),.4:('0.8',(6,4),'left'),.7:('0.5',(4,-12),'left'),1.:('0',(-6,6),'right')}
    for cv,rk in zip(cov,risk):
        key=round(cv,2)
        if key in marks:
            t,(dx,dy),ha=marks[key]
            ax.annotate(f'$\\tau={t}$',(cv,rk),xytext=(dx,dy),textcoords='offset points',fontsize=7.3,ha=ha,color=fs.INK)
    k=[i for i,t in enumerate(thr) if t==.85][0]
    ax.scatter(cov[k:k+2],risk[k:k+2],s=60,facecolor='none',edgecolor=fs.BRICK,linewidth=1.1,zorder=4,
               label='$\\tau$: 0.8 $\\to$ 0.85 lowers coverage\nand raises risk')
    ax.legend(loc='lower right',fontsize=7.3,handletextpad=0.4,borderaxespad=0.6,labelcolor=fs.BRICK)
    ax.set(xlabel='Answer coverage $m/n$',ylabel='Selective risk $1-c/m$',xlim=(0,1.04),ylim=(-.03,.62))
    fig.tight_layout()
    fs.save(fig,ROOT/'book/figures/ch11-risk-coverage.pdf')

def run():
    data=json.loads((ROOT/'data/evaluation/ch11_outputs.json').read_text());cases=data['cases'];reports={};passed={}
    snapshot=data['source_snapshot']
    if hashlib.sha256((ROOT/snapshot['path']).read_bytes()).hexdigest()!=snapshot['sha256']:
        raise ValueError('Source snapshot changed; review fixture reference judgments')
    for name in ['A','B']:
        rows=[c['outputs'][name] for c in cases];passed[name]=[int(r['task_pass']) for r in rows]
        answered=[r for r in rows if r['status']=='answered'];success=sum(passed[name]);lat=np.array([r['latency_ms'] for r in rows])
        reports[name]={'requests':len(rows),'task_passes':success,'task_success_rate':success/len(rows),
                       'answered':len(answered),'answer_coverage':len(answered)/len(rows),
                       'correct_answered':sum(r['task_pass'] for r in answered),
                       'answer_precision':sum(r['task_pass'] for r in answered)/len(answered) if answered else None,
                       'wilson_95':wilson(success,len(rows)),
                       'synthetic_latency_ms':{'mean':float(lat.mean()),'median':float(np.quantile(lat,.5,method='linear')),
                        'p95_linear':float(np.quantile(lat,.95,method='linear')),'max':int(lat.max())}}
    boot,samples=paired_bootstrap(passed['A'],passed['B'])
    paired=confusion(passed['A'],passed['B']) # rows A, columns B; label names below avoid judge confusion.
    pair_counts={'both_pass':paired['tp'],'only_A':paired['fn'],'only_B':paired['fp'],'neither':paired['tn']}
    c=data['calibration'];j=data['judge']
    report={'setting':data['setting'],'source_snapshot':snapshot,'systems':reports,'paired_counts':pair_counts,'paired_bootstrap':boot,
            'selective':[selective(c['confidence'],c['correct'],t) for t in [0,.5,.8,.85,1]],
            'calibration':calibration(c['confidence'],c['correct']),
            'judge':confusion(j['reference_supported'],j['judge_supported']),
            'citations':citation_metrics(data['citation_example'])}
    (ROOT/'audit/ch11-evaluation.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_evaluation(boot,samples,report['calibration'])
    plot_risk_coverage(c['confidence'],c['correct'])
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
