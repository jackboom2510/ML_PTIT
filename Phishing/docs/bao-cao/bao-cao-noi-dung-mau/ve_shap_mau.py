"""Vẽ biểu đồ từ hai bộ khớp fingerprint; không lưu URL hoặc số liệu từng dòng.

Tái fit đúng cấu hình, mẫu validation và Tree/LinearExplainer của protocol SHAP.
Mỗi chấm biểu thị một bản ghi ẩn danh, vì thế biểu đồ tiết lộ phân bố SHAP và
giá trị đặc trưng tương đối dù không kèm URL, nhóm miền hay điểm từng dòng.
"""
from pathlib import Path
import json, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, LinearSegmentedColormap
from matplotlib.cm import ScalarMappable

HERE=Path(__file__).resolve().parent/'hinh'
ROOT=Path('/home/user/NIDS_ML_PTIT')
TV=ROOT/'Phishing/du-an/thanh-vien/tv3-thai'
sys.path.insert(0,str(TV/'src'))
from kaggle_tv3.data_audit import audit_csvs
from kaggle_tv3.baseline_core import _feature
from kaggle_tv3.baseline_tuning import make_estimator, _fit
from kaggle_tv3.shap_eda import FEATURES,pick_validation,explain

A=Path('/tmp/phiusiil-original.csv')
B=ROOT/'Phishing/data/URL_Phish_dataset.csv'
SH=json.loads((TV/'ghi-chu/KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json').read_text())
TUNE=json.loads((TV/'ghi-chu/KET-QUA-KIEM-DINH-SIEU-THAM-SO.json').read_text())
BASE=json.loads((TV/'ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
LABEL={'url_length':'Độ dài URL','host_length':'Độ dài hostname','path_length':'Độ dài path','query_length':'Độ dài query','digits':'Số chữ số','letters':'Số chữ cái','dot':'Số dấu chấm','hyphen':'Số dấu gạch nối','underscore':'Số dấu gạch dưới','slash':'Số dấu /','question':'Số dấu ?','equal':'Số dấu =','ampersand':'Số dấu &','percent':'Số dấu %','at':'Số dấu @','https':'HTTPS (0/1)','entropy':'Entropy ký tự'}
CMAP=LinearSegmentedColormap.from_list('shap_blue_red', ['#008bd2','#f01068'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})

def beeswarm(phi,x,model,source,target):
    top=np.argsort(np.abs(phi).mean(axis=0))[-10:][::-1]
    fig,ax=plt.subplots(figsize=(7.0,4.4),layout='constrained')
    # Density stacking in narrow horizontal bins. Jitter only changes vertical
    # placement; horizontal positions and normalized feature values are genuine.
    for row,j in enumerate(top):
        values=phi[:,j]; bins=np.floor((values-values.min())/(np.ptp(values)+1e-15)*52).astype(int)
        rng=np.random.default_rng(120+j); offsets=np.zeros(len(values))
        for b in np.unique(bins):
            ix=np.flatnonzero(bins==b); rng.shuffle(ix)
            ranks=np.arange(len(ix)); offsets[ix]=np.where(ranks%2, (ranks+1)//2, -(ranks//2))
        if np.max(np.abs(offsets)):offsets=offsets/max(np.max(np.abs(offsets)),1)*.34
        vals=x[:,j].astype(float); low,high=np.percentile(vals,[5,95]);
        if high==low:low,high=float(vals.min()),float(vals.max())
        norm=np.clip((vals-low)/(high-low),0,1) if high>low else np.full(len(vals),.5)
        ax.scatter(values,row+offsets,c=norm,cmap=CMAP,vmin=0,vmax=1,s=12,alpha=.75,edgecolors='none',rasterized=True)
    ax.axvline(0,color='0.35',lw=.8);ax.grid(axis='x',color='0.88',lw=.6);ax.set_axisbelow(True)
    ax.set_yticks(range(len(top)),[LABEL[FEATURES[i]] for i in top]);ax.invert_yaxis()
    ax.set_xlabel('Giá trị SHAP — '+('đầu ra RF lớp phishing' if model=='RF' else 'margin LinearSVC'))
    ax.set_title(f'{model} sau CV · train {source}, validation {target}\n200 dòng: 100 benign + 100 phishing',fontsize=10)
    cbar=fig.colorbar(ScalarMappable(norm=Normalize(0,1),cmap=CMAP),ax=ax,pad=.02,shrink=.8,ticks=[0,1])
    cbar.ax.set_yticklabels(['Thấp','Cao']);cbar.set_label('Giá trị tương đối\ncủa từng đặc trưng',fontsize=8)
    fig.savefig(HERE/f'shap-{model.lower()}-{source.lower()}-{target.lower()}.png',dpi=180);plt.close(fig)

def auxiliary():
    vals=[]
    for m in ('RF','LinearSVC','CharCNN'):
      vals.append([100*next(z['fpr'] for z in BASE['results'] if (z['model'],z['source'],z['target'])==(m,s,t)) for s,t in [('A','A'),('A','B'),('B','A'),('B','B')]])
    fig,ax=plt.subplots(figsize=(7,3.5),layout='constrained');x=np.arange(4); w=.24
    for i,(name,style) in enumerate(zip(('RF','LinearSVC','CharCNN'),('#0072B2','#E69F00','#009E73'))):
      bars=ax.bar(x+(i-1)*w,vals[i],w,color=style,edgecolor='black',linewidth=.6,label=name)
      ax.bar_label(bars,labels=[f'{v:.2f}'.replace('.',',') for v in vals[i]],padding=2,fontsize=7,rotation=90)
    ax.set_ylim(0,112);ax.set_ylabel('FPR trên test (%)');ax.set_xticks(x,['A→A','A→B','B→A','B→B']);ax.set_xlabel('Nguồn train → nguồn test');ax.legend(ncol=3,frameon=False);ax.grid(axis='y',color='.88');ax.set_axisbelow(True)
    fig.savefig(HERE/'fpr-baseline.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,3.5),layout='constrained')
    labels=['A benign','A phishing','B benign','B phishing']; values=[]
    for s,l in [('A',0),('A',1),('B',0),('B',1)]:
      item=next(e for e in BASE['lexical_summary'] if (e['source'],e['partition'],e['label'])==(s,'train',l));values.append(100*item['https_rate'])
    bars=ax.bar(np.arange(4),values,color=['#0072B2','#D55E00','#0072B2','#D55E00'],edgecolor='black');ax.bar_label(bars,labels=[f'{v:.2f}%'.replace('.',',') for v in values],padding=3)
    ax.set_xticks(np.arange(4),labels);ax.set_ylim(0,112);ax.set_ylabel('Tỷ lệ HTTPS trong từng nhóm train (%)');ax.grid(axis='y',color='.88');ax.set_axisbelow(True)
    fig.savefig(HERE/'https-train.png',dpi=180);plt.close(fig)

if __name__=='__main__':
 datasets={'A':{'path':str(A),'url_column':'URL','label_column':'label','label_map':{'0':1,'1':0},'expected_sha256':SH['audit']['input_sha256']['A']},'B':{'path':str(B),'url_column':'url','label_column':'label','label_map':{'0':0,'1':1},'expected_sha256':SH['audit']['input_sha256']['B']}}
 print('Audit và đối chiếu fingerprint...',flush=True)
 rows,audit=audit_csvs(datasets,seed=42,invalid_url_policy='drop')
 for k in ('input_sha256','input_rows','excluded_unsupported_urls','class_counts','cross_source_groups','cross_source_canonical_urls'):
    assert audit[k]==SH['audit'][k],k
 parts={(s,p):[r for r in rows if r['source']==s and r['partition']==p] for s in ('A','B') for p in ('train','validation')}
 def matrix(rs):return np.asarray([_feature(r['url']) for r in rs],dtype=np.float32),np.array([r['label'] for r in rs],dtype=int)
 mats={key:matrix(value) for key,value in parts.items()}; del rows
 samples={}
 for s in ('A','B'):
    x,y=mats[s,'validation'];ix=pick_validation(y,each=100,seed=2026);samples[s]=(x[ix],y[ix])
 maxerr=0
 for source in ('A','B'):
  for name in (('RF','LinearSVC') if source=='A' else ('RF',)):
   params=next(z['selected_params'] for z in TUNE['selection'] if z['source']==source and z['model']==name)
   print('Fit',source,name,params,flush=True);model=make_estimator(name,params,threads=2)
   _,warning=_fit(model,*mats[source,'train']);assert not warning
   for target in ('A','B'):
    x,y=samples[target];phi,base,err,_=explain(model,name,mats[source,'train'][0],x)
    ref=next(z for z in SH['shap'] if (z['source'],z['target'],z['model'],z['variant'])==(source,target,name,'tuned'))
    for label in (0,1):
     cls=next(v for v in ref['class_summaries'] if v['label']==label)
     for j,f in enumerate(cls['features']):
      assert f['feature']==FEATURES[j]
      maxerr=max(maxerr,abs(float(np.abs(phi[y==label,j]).mean())-f['mean_absolute_shap']),abs(float(phi[y==label,j].mean())-f['mean_signed_shap']))
    assert maxerr<1e-7,(source,target,name,maxerr)
    beeswarm(phi,x,name,source,target)
    print('  ',target,'SHAP additive error',err,'aggregate diff',maxerr,flush=True)
 auxiliary();print('Done; no URL, domains, models, per-row arrays or scores saved.',flush=True)
