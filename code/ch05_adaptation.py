"""Synthetic matrix adaptation and exact preference arithmetic; no LLM training."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]

def factor_loss_gradient(B,A,target):
    residual=B@A-target
    G=residual/residual.size
    return float(np.sum(residual**2)/(2*residual.size)),G@A.T,B.T@G

def fit(target,rank,steps=3000,rate=.8,seed=17):
    rng=np.random.default_rng(seed)
    B=np.zeros((target.shape[0],rank))
    A=rng.normal(0,.1,(rank,target.shape[1]))
    history=[]
    for step in range(steps+1):
        loss,gB,gA=factor_loss_gradient(B,A,target)
        history.append(loss)
        if step<steps:B,A=B-rate*gB,A-rate*gA
    return B,A,history

def preference_loss(log_policy,log_reference,beta=1.):
    """Two candidates, ordered preferred then dispreferred; sequence log probabilities."""
    if not np.isfinite(beta) or beta<=0:raise ValueError('beta must be finite and positive')
    lp,lr=np.asarray(log_policy),np.asarray(log_reference)
    if lp.shape!=(2,) or lr.shape!=(2,) or not np.isfinite(lp).all() or not np.isfinite(lr).all():
        raise ValueError('Two finite log probabilities per distribution required')
    margin=float(beta*((lp[0]-lr[0])-(lp[1]-lr[1])))
    return float(np.logaddexp(0,-margin)),margin

def gradient_error(B,A,target,eps=1e-6):
    _,gB,gA=factor_loss_gradient(B,A,target);errors=[]
    for array,gradient in [(B,gB),(A,gA)]:
        for index in np.ndindex(array.shape):
            old=array[index]
            array[index]=old+eps;plus=factor_loss_gradient(B,A,target)[0]
            array[index]=old-eps;minus=factor_loss_gradient(B,A,target)[0]
            array[index]=old
            errors.append(abs((plus-minus)/(2*eps)-gradient[index]))
    return max(errors)

def plot_rank_curves(loss1,loss2,rank1_bound):
    """Residual curves for rank-one and rank-two factorizations."""
    import figstyle as fs
    fs.apply()
    floor=1e-32
    fig,ax=plt.subplots(figsize=(4.95,2.75))
    ax.axhline(rank1_bound,color=fs.OCHRE,lw=0.8,ls=':',zorder=1)
    ax.text(3000,rank1_bound/40,f'rank 1 stops at the best possible rank-1 residual (SVD), $\\approx${rank1_bound:.4f}',ha='right',va='top',fontsize=7.5,color=fs.OCHRE)
    ax.semilogy(np.maximum(loss1,floor),color=fs.OCHRE,ls=(0,(5,2)),label='Rank 1: cannot represent target')
    ax.semilogy(np.maximum(loss2,floor),color=fs.BLUE,label='Rank 2: enough capacity')
    flat=int(np.argmax(np.asarray(loss2)<1e-28))
    ax.annotate('floating-point floor',(flat,max(loss2[flat],floor)),xytext=(40,22),textcoords='offset points',
                fontsize=7.5,color=fs.MUTED,arrowprops=dict(arrowstyle='-',color=fs.MUTED,lw=0.6))
    ax.set(xlabel='Gradient updates',ylabel='Mean squared residual / 2',xlim=(-40,3040),ylim=(1e-32,20))
    ax.legend(loc='center right',bbox_to_anchor=(1.0,0.5))
    fig.tight_layout()
    fs.save(fig,ROOT/'book/figures/ch05-adaptation.pdf')

def run():
    rng=np.random.default_rng(5)
    target=rng.normal(size=(8,2))@rng.normal(size=(2,6))
    initial_B=np.zeros((8,2));initial_A=np.random.default_rng(17).normal(0,.1,(2,6))
    _,first_B,first_A=factor_loss_gradient(initial_B,initial_A,target)
    rank1=fit(target,1);rank2=fit(target,2)
    error=gradient_error(rng.normal(size=(8,2)),rng.normal(size=(2,6)),target)
    singular=np.linalg.svd(target,compute_uv=False)
    rank1_bound=float(np.sum(singular[1:]**2)/(2*target.size))
    loss,margin=preference_loss(np.log([.75,.25]),np.log([.5,.5]))
    assert rank2[2][-1]<1e-12
    assert abs(rank1[2][-1]-rank1_bound)<1e-10
    assert error<1e-7 and np.linalg.norm(first_A)==0 and np.linalg.norm(first_B)>0
    report={'setting':'synthetic matrix fitting, not a language-model adaptation benchmark',
            'target_seed':5,'initialization_seed':17,'target_shape':[8,6],
            'iterations':3000,'learning_rate':.8,'initial_loss':rank2[2][0],
            'rank1_final_loss':rank1[2][-1],'rank2_final_loss':rank2[2][-1],
            'rank1_best_possible_loss_svd':rank1_bound,
            'rank1_parameters':14,'rank2_parameters':28,'full_update_parameters':48,
            'first_gradient_A_norm':float(np.linalg.norm(first_A)),
            'first_gradient_B_norm':float(np.linalg.norm(first_B)),
            'gradient_max_error':error,'preference_margin':margin,'preference_loss':loss,
            'hypothetical_training_flops':6*10**9*20*10**9,
            'hypothetical_ideal_days':6*10**9*20*10**9/10**14/86400}
    (ROOT/'audit/ch05-adaptation.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_rank_curves(rank1[2],rank2[2],rank1_bound)
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
