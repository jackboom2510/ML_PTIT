"""Dựng biểu đồ từ aggregate đã lưu; không huấn luyện thêm, không đọc URL."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]; NOTES=ROOT/'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu'
base=json.loads((NOTES/'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
shap=json.loads((NOTES/'KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json').read_text())
res={(r['model'],r['source'],r['target']):r for r in base['results']}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'savefig.facecolor':'white','axes.spines.top':False,'axes.spines.right':False})

def save(name):plt.savefig(HERE/'hinh'/name,dpi=180,bbox_inches='tight');plt.close()
for source in 'AB':
 for target in 'AB':
  r=res['RF',source,target];m=np.array([[r['tn'],r['fp']],[r['fn'],r['tp']]],dtype=int)
  assert m.sum()==sum(base['audit']['class_counts'][target]['test'].values())
  assert abs(2*m[1,1]/(2*m[1,1]+m[0,1]+m[1,0])-r['f1'])<1e-12
  norm=m/m.sum(axis=1,keepdims=True)
  fig,ax=plt.subplots(figsize=(5.8,4.1),layout='constrained');ax.imshow(norm,cmap='Blues',vmin=0,vmax=1)
  for (i,j),x in np.ndenumerate(m):ax.text(j,i,f'{x:,}'.replace(',','.')+'\n'+f'{norm[i,j]*100:.2f}'.replace('.',',')+'%',ha='center',va='center',fontsize=14,color='white' if norm[i,j]>.60 else 'black')
  ax.set_xticks([0,1],['Benign','Phishing']);ax.set_yticks([0,1],['Benign','Phishing']);ax.set_xlabel('Nhãn dự đoán');ax.set_ylabel('Nhãn thực tế')
  ax.set_title(f'RF baseline: train {source} → test {target}\nSố dòng và tỷ lệ theo nhãn thực tế',fontsize=11)
  save(f'cm-rf-{source.lower()}-{target.lower()}.png')
for source in 'AB':
 fig,ax=plt.subplots(figsize=(7.0,3.6),layout='constrained'); x=np.arange(2); width=.23
 for j,(model,c) in enumerate([('RF','#0072B2'),('LinearSVC','#E69F00'),('CharCNN','#009E73')]):
  vals=[100*res[model,source,t]['f1'] for t in 'AB'];bars=ax.bar(x+(j-1)*width,vals,width,label=model,color=c,edgecolor='black',linewidth=.5)
  ax.bar_label(bars,labels=[f'{v:.2f}'.replace('.',',') for v in vals],padding=3,fontsize=9)
 ax.set_xticks(x,['A','B']);ax.set_xlabel('Nguồn test');ax.set_ylabel('F1 lớp phishing (%)');ax.set_ylim(0,113);ax.legend(frameon=False,ncol=3,loc='upper right');ax.grid(axis='y',color='.88');ax.set_axisbelow(True)
 ax.set_title(f'Baseline: train {source}, ngưỡng chọn trên validation {source}',fontsize=11)
 save(f'f1-train-{source.lower()}.png')
fig,ax=plt.subplots(figsize=(7.0,3.8),layout='constrained');p=['train','validation','test'];x=np.arange(6);ben=[];phi=[]
for source in 'AB':
 for part in p:
  row=base['audit']['class_counts'][source][part];ben.append(row['0']);phi.append(row['1'])
ax.bar(x,ben,color='#0072B2',label='Benign');ax.bar(x,phi,bottom=ben,color='#D55E00',edgecolor='black',linewidth=.4,label='Phishing')
for i,(n,k) in enumerate(zip(ben,phi)):
 ax.text(i,n/2,f'{n:,}'.replace(',','.'),ha='center',va='center',color='white',fontsize=7)
 ax.text(i,n+k+3000,f'{k:,}'.replace(',','.'),ha='center',fontsize=7)
ax.set_xticks(x,[s+'\n'+t for s in 'AB' for t in p]);ax.set_ylabel('Số dòng sau lọc');ax.set_ylim(0,195000);ax.legend(frameon=False,ncol=2);ax.set_title('Phân bố nhãn theo nguồn và phân vùng')
save('eda-phan-bo-nhan.png')
fig,ax=plt.subplots(figsize=(7.0,3.6),layout='constrained'); items=[]
for s,l in [('A',0),('A',1),('B',0),('B',1)]:
 z=next(r for r in shap['eda_train'] if (r['source'],r['label'],r['feature'])==(s,l,'url_length'));items.append(z)
for i,z in enumerate(items):
 ax.hlines(i,z['q1'],z['q3'],color='#0072B2',lw=4);ax.scatter(z['median'],i,s=50,color='#D55E00',edgecolors='black',zorder=3)
 for val in ('q1','median','q3'):ax.annotate(f"{z[val]:g}",(z[val],i),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9)
ax.set_yticks(range(4),['A benign','A phishing','B benign','B phishing']);ax.invert_yaxis();ax.set_xlabel('Độ dài chuỗi URL (ký tự)');ax.set_title('Train: trung vị và khoảng tứ phân vị [Q1, Q3]');ax.grid(axis='x',color='.88');ax.set_axisbelow(True)
save('eda-do-dai-url.png')
print('8 hình; F1 đối chiếu confusion, tổng khớp test. Không lưu dữ liệu từng dòng.')
