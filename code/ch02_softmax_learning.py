"""Small, inspectable softmax learning experiment with analytic gradient checks."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]

def softmax(z):
    z = np.asarray(z, dtype=np.float64)
    if z.shape[-1] == 0 or not np.isfinite(z).all():
        raise ValueError('Require finite logits and at least one class')
    shifted = z - z.max(axis=-1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=-1, keepdims=True)

def loss_gradient(X, labels, W, b, regularization=0.0):
    z = X @ W + b
    m = z.max(axis=1, keepdims=True)
    shifted = z - m
    log_denom = np.log(np.exp(shifted).sum(axis=1))
    loss = (log_denom - shifted[np.arange(len(z)), labels]).mean()
    loss += 0.5 * regularization * np.square(W).sum()
    error = softmax(z)
    error[np.arange(len(z)), labels] -= 1
    error /= len(z)
    return float(loss), X.T @ error + regularization*W, error.sum(axis=0)

def gradient_check(X, y, W, b, regularization):
    _, gW, gb = loss_gradient(X,y,W,b,regularization)
    step = 1e-5
    errors=[]
    for param, analytic in [(W,gW),(b,gb)]:
        for idx in np.ndindex(param.shape):
            original=param[idx]
            param[idx]=original+step
            plus=loss_gradient(X,y,W,b,regularization)[0]
            param[idx]=original-step
            minus=loss_gradient(X,y,W,b,regularization)[0]
            param[idx]=original
            errors.append(abs((plus-minus)/(2*step)-analytic[idx]))
    return float(max(errors))

def plot_learning(history,X,y,X_test,y_test,W,b):
    """Objective curve and learned decision regions, in the shared book style."""
    import figstyle as fs
    from matplotlib.colors import ListedColormap
    fs.apply()
    colors=[fs.BLUE,fs.OCHRE,fs.TEAL];light=[fs.BLUE_LIGHT,fs.OCHRE_LIGHT,fs.TEAL_LIGHT]
    fig,axes=plt.subplots(1,2,figsize=(fs.TEXT_WIDTH,2.55),gridspec_kw={'width_ratios':[1.05,1]})
    ax=axes[0];steps=np.arange(len(history))
    ax.fill_between(steps,history,min(history)*0.9,color=fs.BLUE_LIGHT,lw=0)
    ax.plot(steps,history,color=fs.BLUE)
    for k in (0,len(history)-1):
        ax.plot(k,history[k],'o',color=fs.BLUE,ms=4.5,mec='white',mew=0.8,zorder=3)
    ax.annotate(f'start {history[0]:.3f}',(0,history[0]),xytext=(12,-2),textcoords='offset points',fontsize=8,va='center',color=fs.INK)
    ax.annotate(f'after 400 updates {history[-1]:.3f}',(len(history)-1,history[-1]),xytext=(0,10),textcoords='offset points',fontsize=8,ha='right',color=fs.INK)
    ax.set(xlabel='Gradient updates',ylabel='Regularized mean loss',xlim=(-8,410),ylim=(min(history)*0.9,history[0]*1.08))
    ax.set_title('Objective decreases',loc='left',pad=17)
    ax=axes[1]
    gx,gy=np.meshgrid(np.linspace(-2.6,2.6,400),np.linspace(-0.7,2.6,300))
    region=(np.c_[gx.ravel(),gy.ravel()]@W+b).argmax(axis=1).reshape(gx.shape)
    ax.contourf(gx,gy,region,levels=[-.5,.5,1.5,2.5],cmap=ListedColormap(light),alpha=0.9)
    ax.contour(gx,gy,region,levels=[.5,1.5],colors=[fs.MUTED],linewidths=0.6)
    markers=['o','s','^']
    for k,marker in enumerate(markers):
        ax.scatter(X[y==k,0],X[y==k,1],marker=marker,s=42,color=colors[k],edgecolor='white',linewidth=0.8,zorder=3,label=f'Class {k}')
        ax.scatter(X_test[y_test==k,0],X_test[y_test==k,1],marker=marker,s=30,facecolor='white',edgecolor=colors[k],linewidth=1.3,zorder=3)
    ax.scatter([],[],marker='o',s=36,facecolor='white',edgecolor=fs.MUTED,linewidth=1.2,label='evaluation')
    ax.set(xlabel='Feature 1',ylabel='Feature 2',xlim=(-2.6,2.6),ylim=(-0.7,2.6))
    ax.grid(False)
    ax.set_title('Learned decision regions',loc='left',pad=17)
    ax.legend(loc='lower left',bbox_to_anchor=(-0.02,0.99),ncol=4,fontsize=7.5,handletextpad=0.2,columnspacing=0.7,borderaxespad=0.1)
    fig.tight_layout(w_pad=2.0)
    fs.save(fig,ROOT/'book/figures/ch02-learning.pdf')

def run():
    rng=np.random.default_rng(7)
    X=np.array([[2,0],[1.5,.5],[-2,0],[-1.5,.5],[0,2],[.2,1.5]],dtype=float)
    y=np.array([0,0,1,1,2,2])
    X_test=np.array([[1.8,-.1],[-1.8,-.1],[0,1.8]])
    y_test=np.array([0,1,2])
    W_check=rng.normal(0,.2,(2,3));b_check=rng.normal(0,.2,3)
    error=gradient_check(X,y,W_check,b_check,.01)
    assert error<1e-7, error
    expected=np.array([.6652409558,.2447284711,.0900305732])
    np.testing.assert_allclose(softmax([2,1,0]),expected,atol=1e-10)
    np.testing.assert_allclose(softmax([1002,1001,1000]),expected,atol=1e-10)
    extreme=loss_gradient(np.array([[1.]]),np.array([1]),
                          np.array([[0.,-1000.]]),np.zeros(2))[0]
    assert abs(extreme-1000)<1e-9
    W=np.zeros((2,3));b=np.zeros(3)
    history=[]
    for iteration in range(401):
        loss,gW,gb=loss_gradient(X,y,W,b,.01)
        history.append(loss)
        if iteration<400:
            W-=.15*gW;b-=.15*gb
    train_pred=(X@W+b).argmax(axis=1)
    test_pred=(X_test@W+b).argmax(axis=1)
    assert history[-1]<history[0]
    np.testing.assert_array_equal(train_pred,y)
    report={'setting':'synthetic 2-feature, 3-class example; no language model',
            'seed':7,'updates':400,'learning_rate':.15,'l2_coefficient':.01,
            'max_gradient_check_absolute_error':error,
            'initial_regularized_loss':history[0],'final_regularized_loss':history[-1],
            'training_correct':int((train_pred==y).sum()),'training_n':len(y),
            'held_out_correct':int((test_pred==y_test).sum()),'held_out_n':len(y_test),
            'held_out_predictions':test_pred.tolist(),
            'W':W.tolist(),'b':b.tolist(),
            'softmax_example':softmax([2,1,0]).tolist(),
            'single_binary_update_loss':float(np.logaddexp(0,-.25)),
            'extreme_logit_loss':extreme}
    (ROOT/'audit/ch02-numerics.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_learning(history,X,y,X_test,y_test,W,b)
    print(json.dumps(report,indent=2))
    return report

if __name__=='__main__':run()
