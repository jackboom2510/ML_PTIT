"""Educational NumPy-only models: bagged trees, linear hinge SVM and char CNN.

No scikit-learn, torch, autograd or pretrained models. CPU only. This is a
bounded demonstration, not mathematically identical to sklearn/PyTorch models.
"""
from collections import Counter
from dataclasses import dataclass
from urllib.parse import urlsplit
import math
import numpy as np

from .url_groups import verify_global_partitions


@dataclass(frozen=True)
class ScratchOptions:
    seed: int = 42
    max_train_rows: int = 12000
    max_validation_rows: int = 6000
    trees: int = 8
    tree_depth: int = 5
    tree_min_leaf: int = 10
    tree_bins: int = 12
    svm_epochs: int = 8
    svm_batch: int = 256
    svm_learning_rate: float = 0.03
    svm_regularization: float = 0.001
    cnn_epochs: int = 3
    cnn_batch: int = 64
    cnn_learning_rate: float = 0.03
    max_url_length: int = 96
    min_validation_negatives: int = 100
    min_validation_negative_groups: int = 30
    max_validation_fpr: float = 0.01
    invalid_url_policy: str = 'drop'


def lexical_features(url):
    p = urlsplit(url); n = max(len(url), 1); count = Counter(url)
    entropy = -sum((v/n) * math.log2(v/n) for v in count.values())
    return [len(url), len(p.hostname or ''), len(p.path), len(p.query),
            sum(c.isdigit() for c in url), sum(c.isalpha() for c in url),
            *(url.count(c) for c in ('.','-','_','/','?','=','&','%','@')),
            int(p.scheme.lower() == 'https'), entropy]


def _subset(rows, source, part):
    return [r for r in rows if r['source'] == source and r['partition'] == part]


def _sample(rows, limit, rng):
    if limit < 2: raise ValueError('Sampling limit must be at least 2')
    if len(rows) <= limit: return list(rows)
    # Stratified sampling uses only that partition; each class remains represented.
    classes = [np.flatnonzero(np.array([r['label'] for r in rows]) == v) for v in (0, 1)]
    if any(len(x) == 0 for x in classes): raise ValueError('Both classes required')
    n0 = max(1, min(limit-1, round(limit * len(classes[0]) / len(rows))))
    n0 = max(limit - len(classes[1]), min(n0, len(classes[0])))
    indices = np.concatenate([rng.choice(classes[0], n0, replace=False),
                              rng.choice(classes[1], limit-n0, replace=False)])
    return [rows[int(i)] for i in rng.permutation(indices)]


def _xy(rows):
    return np.asarray([lexical_features(r['url']) for r in rows], dtype=np.float64), np.asarray([r['label'] for r in rows], dtype=np.int64)


class ScratchForest:
    """Bootstrap bagging and random-feature CART using Gini and train-only bins."""
    def __init__(self, n_trees=8, max_depth=5, min_leaf=10, bins=12, seed=42):
        self.n_trees, self.max_depth, self.min_leaf, self.bins, self.seed = n_trees, max_depth, min_leaf, bins, seed

    def fit(self, x, y):
        x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.int64)
        self.rng = np.random.default_rng(self.seed)
        quantiles = np.linspace(0, 1, self.bins + 1)[1:-1]
        self.thresholds = [np.unique(np.quantile(x[:,j], quantiles)) for j in range(x.shape[1])]
        self.trees = [self._grow(x, y, self.rng.integers(0, len(y), len(y)), 0) for _ in range(self.n_trees)]
        return self

    def _grow(self, x, y, idx, depth):
        labels = y[idx]; prob = float(labels.mean())
        if depth >= self.max_depth or len(idx) < self.min_leaf*2 or prob in (0., 1.):
            return ('leaf', prob)
        columns = self.rng.choice(x.shape[1], max(1, int(np.sqrt(x.shape[1]))), replace=False)
        best = (float('inf'), None, None)
        for col in columns:
            values = x[idx, col]
            for threshold in self.thresholds[col]:
                mask = values <= threshold; nleft = int(mask.sum()); nright = len(idx)-nleft
                if nleft < self.min_leaf or nright < self.min_leaf: continue
                lp = labels[mask].mean(); rp = labels[~mask].mean()
                loss = nleft * lp * (1-lp) + nright * rp * (1-rp)
                if loss < best[0]: best = (loss, int(col), float(threshold))
        if best[1] is None: return ('leaf', prob)
        col, threshold = best[1:]; mask = x[idx, col] <= threshold
        return ('node', col, threshold, self._grow(x,y,idx[mask],depth+1), self._grow(x,y,idx[~mask],depth+1))

    def predict_scores(self, x):
        x = np.asarray(x); total = np.zeros(len(x))
        def visit(node, indices, output):
            if not len(indices): return
            if node[0] == 'leaf': output[indices] = node[1]; return
            _, col, threshold, left, right = node
            mask = x[indices, col] <= threshold
            visit(left, indices[mask], output); visit(right, indices[~mask], output)
        for tree in self.trees:
            scores = np.empty(len(x)); visit(tree, np.arange(len(x)), scores); total += scores
        return total / len(self.trees)


class ScratchSVM:
    """Train-scaled linear SVM via mini-batch subgradient descent on hinge loss."""
    def __init__(self, epochs=8, batch=256, lr=.03, regularization=.001, seed=42):
        self.epochs, self.batch, self.lr, self.regularization, self.seed = epochs,batch,lr,regularization,seed

    def fit(self, x, y):
        self.mean = x.mean(axis=0); self.scale = x.std(axis=0); self.scale[self.scale == 0] = 1
        x = (x-self.mean)/self.scale; yy = 2*np.asarray(y)-1
        self.weights = np.zeros(x.shape[1]); self.bias = 0.
        rng = np.random.default_rng(self.seed)
        for epoch in range(self.epochs):
            order = rng.permutation(len(y)); rate = self.lr / np.sqrt(epoch + 1)
            for pos in range(0, len(y), self.batch):
                idx = order[pos:pos+self.batch]; xx = x[idx]; labels = yy[idx]
                active = labels * (xx @ self.weights + self.bias) < 1
                gradient = self.regularization*self.weights - np.mean((labels*active)[:,None] * xx,axis=0)
                self.weights -= rate * gradient; self.bias += rate * np.mean(labels*active)
        return self

    def predict_scores(self, x): return ((x-self.mean)/self.scale) @ self.weights + self.bias


def _tokenize(rows, length):
    tokens = np.zeros((len(rows),length),dtype=np.int64); lengths = np.empty(len(rows),dtype=np.int64)
    for i,row in enumerate(rows):
        text = row['url'][:length]; lengths[i]=len(text)
        tokens[i,:len(text)] = [ord(c)-30 if 32 <= ord(c) <= 126 else 1 for c in text]
    return tokens, lengths


class ScratchCNN:
    """Character embeddings → Conv1D → ReLU → masked max → linear sigmoid.

    Backpropagation is written by hand in NumPy; no tensor autograd is used.
    """
    def __init__(self, seed=42, embed=8, filters=8, kernel=3):
        self.kernel=kernel; rng=np.random.default_rng(seed)
        self.embedding=rng.normal(0,.08,(97,embed)); self.embedding[0]=0
        self.conv=rng.normal(0,.08,(kernel,embed,filters)); self.conv_bias=np.zeros(filters)
        self.head=rng.normal(0,.08,filters); self.bias=0.

    def _forward(self,tokens,lengths):
        emb=self.embedding[tokens]; positions=tokens.shape[1]-self.kernel+1
        windows=np.stack([emb[:,k:k+positions,:] for k in range(self.kernel)],axis=2)
        pre=np.einsum('bpke,kef->bpf',windows,self.conv)+self.conv_bias
        act=np.maximum(pre,0); valid=np.maximum(1,np.minimum(positions,lengths-self.kernel+1))
        mask=np.arange(positions)[None,:] < valid[:,None]
        masked=np.where(mask[:,:,None],act,-np.inf)
        indices=np.argmax(masked,axis=1); pooled=np.take_along_axis(masked,indices[:,None,:],axis=1)[:,0,:]
        logits=pooled @ self.head+self.bias
        return logits,(tokens,windows,pre,indices,pooled)

    def gradients(self,tokens,lengths,labels):
        logits,cache=self._forward(tokens,lengths); tokens,windows,pre,indices,pooled=cache
        labels=np.asarray(labels,dtype=np.float64)
        loss=float(np.mean(np.logaddexp(0,logits)-labels*logits))
        sig=1/(1+np.exp(-np.clip(logits,-40,40))); dlogits=(sig-labels)/len(labels)
        dhead=pooled.T @ dlogits; dbias=float(dlogits.sum())
        dpool=dlogits[:,None]*self.head[None,:]; dpre=np.zeros_like(pre)
        np.add.at(dpre,(np.arange(len(tokens))[:,None],indices,np.arange(len(self.head))[None,:]),dpool)
        dpre *= (pre>0)
        dconv=np.einsum('bpke,bpf->kef',windows,dpre); dconv_bias=dpre.sum(axis=(0,1))
        dwindows=np.einsum('bpf,kef->bpke',dpre,self.conv); dembed=np.zeros_like(self.embedding)
        positions=pre.shape[1]
        for k in range(self.kernel):
            np.add.at(dembed,tokens[:,k:k+positions].ravel(),dwindows[:,:,k,:].reshape(-1,self.embedding.shape[1]))
        dembed[0]=0
        return loss, {'embedding':dembed,'conv':dconv,'conv_bias':dconv_bias,'head':dhead,'bias':dbias}

    def fit(self,rows,length,epochs=3,batch=64,lr=.03,seed=42):
        self.length=length; rng=np.random.default_rng(seed); self.losses=[]
        for _ in range(epochs):
            order=rng.permutation(len(rows)); loss_total=0.
            for start in range(0,len(rows),batch):
                sample=[rows[int(i)] for i in order[start:start+batch]]
                tokens,lengths=_tokenize(sample,length); y=[r['label'] for r in sample]
                loss,grads=self.gradients(tokens,lengths,y); loss_total += loss*len(sample)
                for name,grad in grads.items(): setattr(self,name,getattr(self,name)-lr*grad)
                self.embedding[0]=0
            self.losses.append(loss_total/len(rows))
        return self

    def predict_scores(self,rows,batch=256):
        scores=[]
        for start in range(0,len(rows),batch):
            tokens,lengths=_tokenize(rows[start:start+batch],self.length)
            scores.extend(self._forward(tokens,lengths)[0].tolist())
        return np.asarray(scores)


def _threshold(rows, scores, fallback, opts):
    y=np.asarray([r['label'] for r in rows]); scores=np.asarray(scores)
    neg=int((y==0).sum()); groups=len({r['group'] for r in rows if r['label']==0})
    if neg < opts.min_validation_negatives or groups < opts.min_validation_negative_groups:
        return float(fallback),'fallback_insufficient_validation_negatives_or_groups'
    order=np.argsort(-scores,kind='stable'); y=y[order]; scores=scores[order]
    tp=np.cumsum(y==1); fp=np.cumsum(y==0)
    ends=np.r_[np.flatnonzero(scores[:-1]!=scores[1:]),len(scores)-1]
    eligible=ends[fp[ends]/neg <= opts.max_validation_fpr]
    if not len(eligible): return float(fallback),'fallback_no_finite_candidate'
    return float(scores[eligible[np.argmax(tp[eligible])]]),'validation_max_recall_under_fpr'


def _ranking_metrics(y,scores):
    """Average precision and trapezoidal ROC-AUC, using exact tie boundaries."""
    y=np.asarray(y); scores=np.asarray(scores); order=np.argsort(-scores,kind='stable')
    y=y[order]; scores=scores[order]
    ends=np.r_[np.flatnonzero(scores[:-1]!=scores[1:]),len(scores)-1]
    tp=np.cumsum(y==1)[ends]; fp=np.cumsum(y==0)[ends]
    recall=tp/(y==1).sum(); fpr=fp/(y==0).sum(); precision=tp/(tp+fp)
    ap=float(np.sum(np.diff(np.r_[0.,recall])*precision))
    r=np.r_[0.,recall]; f=np.r_[0.,fpr]
    auc=float(np.sum((r[1:]+r[:-1])*(f[1:]-f[:-1])*0.5))
    return ap,auc


def fit_scratch_models(rows, opts=ScratchOptions()):
    if min(opts.max_train_rows,opts.max_validation_rows,opts.trees,opts.tree_depth,opts.tree_min_leaf,opts.tree_bins,opts.svm_epochs,opts.svm_batch,opts.cnn_epochs,opts.cnn_batch) < 1 or opts.max_url_length < 3:
        raise ValueError('Invalid scratch options')
    verify_global_partitions(rows)
    for source in ('A','B'):
        for part in ('train','validation','test'):
            if {r['label'] for r in _subset(rows,source,part)} != {0,1}: raise ValueError('Both classes required')
    models={}; selections=[]; rng=np.random.default_rng(opts.seed)
    for source in ('A','B'):
        train=_sample(_subset(rows,source,'train'),opts.max_train_rows,rng)
        val=_sample(_subset(rows,source,'validation'),opts.max_validation_rows,rng)
        x,y=_xy(train); vx,vy=_xy(val)
        forest=ScratchForest(opts.trees,opts.tree_depth,opts.tree_min_leaf,opts.tree_bins,opts.seed).fit(x,y)
        svm=ScratchSVM(opts.svm_epochs,opts.svm_batch,opts.svm_learning_rate,opts.svm_regularization,opts.seed).fit(x,y)
        length=max(3,min(opts.max_url_length,int(np.ceil(np.quantile([len(r['url']) for r in train],.95)))))
        cnn=ScratchCNN(opts.seed).fit(train,length,opts.cnn_epochs,opts.cnn_batch,opts.cnn_learning_rate,opts.seed)
        for name,model,scores,fallback in [('ScratchRF',forest,forest.predict_scores(vx),.5),
            ('ScratchSVM',svm,svm.predict_scores(vx),0.),('ScratchCNN',cnn,cnn.predict_scores(val),0.)]:
            threshold,method=_threshold(val,scores,fallback,opts); ap,_=_ranking_metrics(vy,scores)
            models[(source,name)]={'model':model,'threshold':threshold}
            entry={'source':source,'model':name,'threshold':threshold,'threshold_method':method,
                   'validation_ap':ap,'train_rows_used':len(train),'validation_rows_used':len(val)}
            if name=='ScratchCNN': entry.update(length=length,train_loss_by_epoch=cnn.losses)
            selections.append(entry)
    return models,selections


def evaluate_scratch(rows,models,opts=ScratchOptions()):
    verify_global_partitions(rows)
    required={(s,n) for s in ('A','B') for n in ('ScratchRF','ScratchSVM','ScratchCNN')}
    if set(models)!=required: raise ValueError('All six trained models required')
    results=[]
    for source,name in sorted(required):
        ref=models[(source,name)]
        for target in ('A','B'):
            test=_subset(rows,target,'test'); x,y=_xy(test)
            scores=ref['model'].predict_scores(test) if name=='ScratchCNN' else ref['model'].predict_scores(x)
            pred=(scores>=ref['threshold']).astype(int)
            tn=int(((y==0)&(pred==0)).sum());fp=int(((y==0)&(pred==1)).sum())
            fn=int(((y==1)&(pred==0)).sum());tp=int(((y==1)&(pred==1)).sum())
            if not (tp+fn and tn+fp): raise ValueError('Both test classes required')
            precision=tp/(tp+fp) if tp+fp else 0.; recall=tp/(tp+fn)
            f1=2*precision*recall/(precision+recall) if precision+recall else 0.
            ap,auc=_ranking_metrics(y,scores)
            results.append({'model':name,'source':source,'target':target,'support':len(y),
                'tn':tn,'fp':fp,'fn':fn,'tp':tp,'threshold':ref['threshold'],'fpr':fp/(fp+tn),
                'precision':precision,'recall':recall,'f1':f1,'balanced_accuracy':(recall+tn/(tn+fp))/2,
                'average_precision':ap,'roc_auc':auc})
    return results
