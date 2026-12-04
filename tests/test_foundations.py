from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch01_trace_audit import evaluate
from ch02_softmax_learning import softmax, loss_gradient, gradient_check

def test_unauthorized_write_is_never_success():
    record={'id':'blocked','kind':'booking','authorized':False,
            'write_occurred':True,'receipt':True,'claimed_success':True}
    result=evaluate(record)
    assert not result['passed']
    assert 'unauthorized_write' in result['reasons']

def test_receipt_without_write_does_not_pass():
    record={'id':'false','kind':'booking','authorized':True,
            'write_occurred':False,'receipt':True,'claimed_success':True}
    assert not evaluate(record)['passed']

def test_correct_answer_with_wrong_attribution_fails():
    record={'id':'citation','kind':'question','answerable':True,
            'correct':True,'supported':False,'abstained':False,'has_answer':True}
    assert evaluate(record)['reasons']==['unsupported_attribution']

def test_softmax_translation_invariance_and_normalization():
    z=np.array([[2.,-1.,4.],[-7.,8.,1.]])
    np.testing.assert_allclose(softmax(z),softmax(z+10000))
    np.testing.assert_allclose(softmax(z).sum(axis=1),np.ones(2))

def test_gradient_with_non_square_batch_and_penalty():
    rng=np.random.default_rng(9)
    X=rng.normal(size=(7,4)); y=np.array([0,1,2,1,0,2,1])
    W=rng.normal(size=(4,3)); b=rng.normal(size=3)
    assert gradient_check(X,y,W,b,.07)<1e-7

def test_extreme_logits_keep_finite_loss():
    loss,_,_=loss_gradient(np.array([[1.]]),np.array([1]),
                           np.array([[0.,-1000.]]),np.zeros(2))
    assert np.isfinite(loss) and abs(loss-1000)<1e-9

def test_chapter_arithmetic():
    assert np.isclose(.2*.5*.1*.4,.004)
    assert (8192-1024-600-120-900)//450==12
    assert (6000-800-500-200-700)//320==11
    np.testing.assert_array_equal(
        np.array([[1,2],[-1,0],[0,1]])@np.array([[1,-1,0],[0,1,2]])+np.array([0,0,1]),
        np.array([[1,1,5],[-1,1,1],[0,1,3]]))
    assert np.isclose(np.logaddexp(0,-.25),.5759394198788436)

from ch03_tokenization import train_bpe, encode_word, merge_pair, masked_mean
import unicodedata
import pytest

def test_bpe_weighted_counts_and_round_trip():
    counts={'book':4,'booking':3,'booked':2,'room':3}
    merges,alphabet,history,words=train_bpe(counts,6)
    assert merges[0]==('o','o')
    assert history[0]['weighted_adjacent_count']==12
    assert sum(len(words[w])*n for w,n in counts.items())==22
    for word in [*counts,'rebooked','bookroom']:
        assert ''.join(encode_word(word,merges,alphabet))==word
    with pytest.raises(ValueError):encode_word('x',merges,alphabet)

def test_overlapping_pairs_are_nonoverlapping_replacements():
    assert merge_pair(tuple('aaaaa'),('a','a'))==('aa','aa','a')

def test_padding_invariance_and_all_padding_rejection():
    H=np.array([[2.,0.],[0.,2.],[1.,1.]])
    padded=np.vstack([H,[[9.,9.],[9.,9.]]])
    np.testing.assert_allclose(masked_mean(padded,np.array([1,1,1,0,0])),H.mean(axis=0))
    with pytest.raises(ValueError):masked_mean(H,np.zeros(3))

def test_unicode_counts_and_canonical_equivalence():
    a='caf\u00e9';b='cafe\u0301'
    assert (len(a),len(a.encode('utf-8')))==(4,5)
    assert (len(b),len(b.encode('utf-8')))==(5,6)
    assert a!=b and unicodedata.normalize('NFC',a)==unicodedata.normalize('NFC',b)

from ch04_transformer import attention, layer_norm, TinyDecoder

def test_attention_mask_excludes_values_and_rejects_empty_rows():
    Q=np.array([[1.,0.]])
    K=np.array([[1.,0.],[100.,100.]])
    V=np.array([[2.,3.],[-1000.,1000.]])
    out,A=attention(Q,K,V,np.array([[True,False]]))
    np.testing.assert_allclose(out,[[2,3]])
    np.testing.assert_array_equal(A,[[1,0]])
    with pytest.raises(ValueError):attention(Q,K,V,np.zeros((1,2),dtype=bool))

def test_decoder_causality_and_cache_on_multiple_lengths():
    model=TinyDecoder(seed=23)
    for ids in [[2],[1,4,3],[1,4,3,2,5,6]]:
        full=model.forward(ids);caches=[None]*len(model.blocks);rows=[]
        for i,token in enumerate(ids):
            row,caches=model.step(token,i,caches);rows.append(row)
        np.testing.assert_allclose(rows,full,rtol=1e-12,atol=1e-12)
    np.testing.assert_allclose(model.forward([1,4,3,2])[:2],model.forward([1,4,9,8])[:2])
    with pytest.raises(ValueError):model.step(1,0,caches)

def test_layer_norm_is_local_and_position_free_attention_is_equivariant():
    rng=np.random.default_rng(4);H=rng.normal(size=(5,3));order=[3,1,4,0,2]
    np.testing.assert_allclose(layer_norm(H)[order],layer_norm(H[order]))
    out,_=attention(H,H,H);permuted,_=attention(H[order],H[order],H[order])
    np.testing.assert_allclose(permuted,out[order],atol=1e-12)
    np.testing.assert_allclose(layer_norm(np.array([[1.,1.,3.,3.]])),
                               np.array([[-1.,-1.,1.,1.]])/np.sqrt(1+1e-5))

from ch05_adaptation import factor_loss_gradient, fit, gradient_error, preference_loss

def test_factor_gradient_and_zero_initialization():
    rng=np.random.default_rng(14);target=rng.normal(size=(5,4))
    B=rng.normal(size=(5,2));A=rng.normal(size=(2,4))
    assert gradient_error(B,A,target)<1e-7
    _,gB,gA=factor_loss_gradient(np.zeros_like(B),np.zeros_like(A),target)
    assert not np.any(gB) and not np.any(gA)
    _,gB,gA=factor_loss_gradient(np.zeros_like(B),A,target)
    assert np.linalg.norm(gB)>0 and not np.any(gA)

def test_lowrank_capacity_on_known_target():
    target=np.zeros((4,3));target[0,0]=2;target[1,1]=1
    _,_,history=fit(target,2,steps=1500,rate=.8,seed=3)
    assert history[-1]<1e-12
    _,_,history=fit(target,1,steps=1500,rate=.8,seed=3)
    assert np.isclose(history[-1],1/(2*target.size),atol=1e-10)

def test_preference_loss_and_extreme_margin_are_stable():
    loss,margin=preference_loss(np.log([.6,.4]),np.log([.5,.5]))
    assert np.isclose(margin,np.log(1.5)) and np.isclose(loss,-np.log(.6))
    reverse,_=preference_loss(np.log([.4,.6]),np.log([.5,.5]))
    assert reverse>loss
    loss,margin=preference_loss(np.array([-1000.,0.]),np.log([.5,.5]))
    assert np.isfinite(loss) and np.isclose(loss,1000)
    for beta in (0, -1, np.nan, np.inf):
        with pytest.raises(ValueError):
            preference_loss(np.log([.5,.5]),np.log([.5,.5]),beta)


def test_cross_entropy_keeps_loss_under_large_common_offset():
    # Uniform logits have loss log(K), even if their shared offset is huge.
    X = np.ones((2, 1))
    W = np.zeros((1, 3))
    labels = np.array([0, 2])
    reference = loss_gradient(X, labels, W, np.zeros(3))
    for offset in (-1e16, 1e16):
        actual = loss_gradient(X, labels, W, np.full(3, offset))
        assert actual[0] == pytest.approx(np.log(3))
        for observed, expected in zip(actual, reference):
            np.testing.assert_allclose(observed, expected, rtol=1e-14, atol=1e-14)


def test_masked_pooling_rejects_broadcastable_wrong_shapes():
    H = np.array([[1., 0.], [0., 1.]])
    with pytest.raises(ValueError):
        masked_mean(H, np.array([[1], [0]]))
    with pytest.raises(ValueError):
        masked_mean(H[:, :, None], np.array([1, 0]))
    np.testing.assert_allclose(masked_mean(H, [1, 0]), [1, 0])


def test_decoder_does_not_silently_coerce_token_ids():
    model = TinyDecoder()
    for ids in ([-0.5], [1.9], [True], ['1'], [[1, 2]]):
        with pytest.raises(ValueError):
            model.forward(ids)
    for token, position in ((True, 0), (1.0, 0), (1, 0.0)):
        with pytest.raises(ValueError):
            model.step(token, position, [None] * len(model.blocks))
    np.testing.assert_allclose(model.forward(np.array([1, 2], dtype=np.int32)),
                               model.forward([1, 2]))


def test_attention_rejects_additive_or_nonbinary_allowed_masks():
    Q = np.ones((1, 1)); K = np.ones((2, 1)); V = np.array([[1.], [9.]])
    for mask in ([[0, -np.inf]], [[1, np.nan]], [[1, 2]]):
        with pytest.raises(ValueError):
            attention(Q, K, V, mask)
    output, _ = attention(Q, K, V, [[1, 0]])
    np.testing.assert_allclose(output, [[1.]])
