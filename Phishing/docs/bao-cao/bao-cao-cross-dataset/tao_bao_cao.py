"""Create the editable report and printable PDF from aggregate experiment data.

Dependencies: python-docx, reportlab, matplotlib, numpy. No raw datasets,
URLs, per-sample scores or learned token vocabularies are loaded or exported.
"""
from pathlib import Path
import json, math, html
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.ticker import PercentFormatter

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
DATA=PROJECT/'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu'
FIG=HERE/'hinh'; FIG.mkdir(parents=True,exist_ok=True)
DOCX=HERE/'Bao-cao-phan-loai-URL-phishing.docx'
PDF=HERE/'Bao-cao-phan-loai-URL-phishing.pdf'
base=json.loads((DATA/'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text(encoding='utf-8'))
char=json.loads((DATA/'KET-QUA-DAC-TRUNG-CHARACTER.json').read_text(encoding='utf-8'))
cv=json.loads((DATA/'KET-QUA-CV-NLP.json').read_text(encoding='utf-8'))
audit=base['audit']
assert base['source_files_sha256']==char['source_files_sha256']==cv['source_files_sha256']
assert len(base['results'])==12 and len(char['results'])==16 and len(cv['test_results'])==14
for result in (base['results'],char['results'],cv['test_results']):
 for r in result:
  if r.get('status','ok')=='ok':
   assert r['tn']+r['fp']+r['fn']+r['tp']==r['support']
   assert math.isclose(r['fpr'],r['fp']/(r['fp']+r['tn']),rel_tol=1e-8,abs_tol=1e-8)
assert audit['included_rows']=={'A':234403,'B':116560}

BLUE='#315d7d'; ORANGE='#d28a3d'; GREEN='#46806b'; VIOLET='#77669a'; RED='#b75858'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.2,'axes.spines.top':False,
                     'axes.spines.right':False,'figure.facecolor':'white','savefig.facecolor':'white',
                     'axes.titleweight':'bold','axes.labelcolor':'#263238','xtick.color':'#263238','ytick.color':'#263238'})

def save(fig,name):
 fig.savefig(FIG/name,dpi=190,bbox_inches='tight',facecolor='white');plt.close(fig)


def draw_pipeline():
 fig,ax=plt.subplots(figsize=(11,3.8));ax.set(xlim=(0,11.6),ylim=(0,3.65));ax.axis('off')
 def box(x,y,w,h,text,color='#eaf1f5',fontsize=10):
  ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=0.08',fc=color,ec='#667d8c',lw=1))
  ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=fontsize,color='#1e3440',linespacing=1.25)
 def arrow(a,b): ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,color='#5b7180',lw=1.1))
 box(.1,2.55,1.6,.7,'A · PhiUSIIL');box(.1,1.18,1.6,.7,'B · URL-Phish')
 box(2.25,1.72,2.05,.8,'Audit & chia nhóm\ndomain toàn A/B')
 box(4.95,2.65,1.75,.65,'Train nguồn','#e5f2e9');box(4.95,1.65,1.75,.65,'Validation nguồn','#fff1df');box(4.95,.65,1.75,.65,'Test A / B','#fcebea')
 box(7.3,2.55,1.65,.8,'Feature + fit\nRF / SVM / CNN','#e5f2e9');box(7.3,1.55,1.65,.8,'Chọn ngưỡng\nFPR ≤ 1%*','#fff1df');box(9.65,1.4,1.65,1.,'Đánh giá 2×2\nsau khi khóa','#fcebea')
 for a,b in [((1.78,2.9),(2.22,2.2)),((1.78,1.53),(2.22,2.1)),((4.38,2.15),(4.9,2.98)),((4.38,2.12),(4.9,1.98)),((4.38,2.0),(4.9,.98)),((6.78,2.98),(7.25,2.95)),((6.78,1.98),(7.25,1.95)),((9.03,2.9),(9.62,2.16)),((9.03,1.95),(9.62,1.95)),((6.78,.98),(9.62,1.55))]:arrow(a,b)
 ax.text(5.5,.05,'*Nếu đủ bằng chứng validation; nếu không dùng ngưỡng dự phòng đã quy định.',ha='center',va='bottom',fontsize=8.6)
 save(fig,'01_quy_trinh.png')

def draw_distributions():
 fig,axes=plt.subplots(1,2,figsize=(10.7,3.8),sharey=True)
 for ax,source in zip(axes,('A','B')):
  cs=audit['class_counts'][source];parts=['train','validation','test'];x=np.arange(3)
  benign=np.array([cs[p]['0'] for p in parts]);phish=np.array([cs[p]['1'] for p in parts])
  ax.bar(x,benign,label='Benign (0)',color=BLUE);ax.bar(x,phish,bottom=benign,label='Phishing (1)',color=ORANGE)
  for i in range(3):
   ax.text(i,(benign[i]+phish[i])+2000,f'{benign[i]+phish[i]:,}',ha='center',fontsize=8)
  ax.set_xticks(x,['Train','Validation','Test']);ax.set_title('Nguồn '+source);ax.grid(axis='y',alpha=.17);ax.set_axisbelow(True)
 axes[0].set_ylabel('Số dòng sau audit');axes[1].legend(frameon=False,loc='upper right',fontsize=8)
 fig.subplots_adjust(top=.84,wspace=.14);save(fig,'02_phan_bo_lop.png')

def heatmaps():
 fig,axes=plt.subplots(1,3,figsize=(10.2,3.4),sharey=True)
 for ax,name in zip(axes,('RF','LinearSVC','CharCNN')):
  a=np.array([[next(r['f1'] for r in base['results'] if r['model']==name and r['source']==s and r['target']==t) for t in ('A','B')] for s in ('A','B')])
  im=ax.imshow(a,vmin=0,vmax=1,cmap='Blues');ax.set_xticks([0,1],['A','B']);ax.set_yticks([0,1],['A','B']);ax.set_title(name)
  ax.set_xlabel('Nguồn test')
  for y in range(2):
   for x in range(2):ax.text(x,y,f'{a[y,x]:.3f}',ha='center',va='center',fontsize=11,fontweight='bold',color='white' if a[y,x]>.60 else '#102b3b')
 axes[0].set_ylabel('Nguồn train');fig.subplots_adjust(wspace=.32,left=.08,right=.88);cax=fig.add_axes([.91,.2,.018,.6]);fig.colorbar(im,cax=cax,label='F1');save(fig,'03_f1_baseline.png')

def confusion():
 fig,axes=plt.subplots(1,2,figsize=(9.4,4))
 for ax,(source,target) in zip(axes,(('A','B'),('B','A'))):
  r=next(x for x in base['results'] if x['model']=='RF' and x['source']==source and x['target']==target)
  matrix=np.array([[r['tn'],r['fp']],[r['fn'],r['tp']]])
  normalized=matrix/matrix.sum(axis=1,keepdims=True)
  ax.imshow(normalized,vmin=0,vmax=1,cmap='Blues')
  for y in range(2):
   for x in range(2): ax.text(x,y,f'{matrix[y,x]:,}\n({normalized[y,x]:.1%})',ha='center',va='center',fontsize=10,color='white' if normalized[y,x]>.6 else '#132b3a')
  ax.set_xticks([0,1],['Benign','Phishing']);ax.set_yticks([0,1],['Benign','Phishing']);ax.set_xlabel('Dự đoán');ax.set_title(f'RF: train {source} → test {target}')
 axes[0].set_ylabel('Nhãn thực');fig.tight_layout();save(fig,'04_confusion_rf.png')

def shortcuts():
 data={ (x['source'],x['label']):x for x in base['lexical_summary'] if x['partition']=='train'}
 fig,axes=plt.subplots(1,2,figsize=(10,3.9),sharey=True);groups=[('A',0),('A',1),('B',0),('B',1)];x=np.arange(4)
 for ax,(key,title) in zip(axes,(('has_any_path_rate','Có path (gồm cả /)'),('https_rate','Dùng HTTPS'))):
  vals=[data[g][key]*100 for g in groups];ax.bar(x,vals,color=[BLUE,ORANGE,BLUE,ORANGE],width=.65)
  for i,v in enumerate(vals):ax.text(i,min(v+2,103),f'{v:.1f}%',ha='center',fontsize=8)
  ax.set_xticks(x,['A\nbenign','A\nphishing','B\nbenign','B\nphishing']);ax.set_ylim(0,112);ax.set_title(title);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
 axes[0].set_ylabel('% trong lớp của nguồn train');fig.tight_layout();save(fig,'05_shift_cu_phap.png')

def perturb():
 fig,axes=plt.subplots(1,2,figsize=(10.2,3.9),sharey=True);x=np.arange(3);models=('RF','LinearSVC','CharCNN');w=.33
 for ax,target,title in zip(axes,('A','B'),('A validation: thêm /','B validation: bỏ /')):
  ds=[next(r for r in base['slash_counterfactual'] if r['target']==target and r['model']==m) for m in models]
  for j,(key,label,color) in enumerate((('positive_before','Trước',BLUE),('positive_after','Sau',ORANGE))):
   vals=[d[key]/d['rows']*100 for d in ds];pos=x+(j-.5)*w;ax.bar(pos,vals,w,label=label,color=color)
   for xx,v in zip(pos,vals):ax.text(xx,min(v+2,104),f'{v:.1f}',ha='center',fontsize=8)
  ax.set_ylim(0,112);ax.set_xticks(x,models);ax.set_title(title);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
 axes[0].set_ylabel('% dự đoán phishing trên benign');axes[1].legend(frameon=False,fontsize=8);fig.tight_layout();save(fig,'06_doi_chung_slash.png')

def character_comparison():
 specs=[('LinearSVC_components','SVM\nthành phần'),('RF_components','RF\nthành phần'),('LinearSVC_binary_char12','SVM\nbinary 1–2'),('LinearSVC_tfidf_char35','SVM\nTF-IDF 3–5')]
 fig,axes=plt.subplots(1,2,figsize=(10.6,4.2),sharey=True);x=np.arange(len(specs));width=.36
 for ax,(source,target) in zip(axes,(('A','B'),('B','A'))):
  for k,(metric,color) in enumerate((('f1',BLUE),('fpr',ORANGE))):
   vals=[next(r[metric] for r in char['results'] if r['model']==name and r['source']==source and r['target']==target) for name,_ in specs]
   pos=x+(k-.5)*width;ax.bar(pos,vals,width,color=color,label=metric.upper())
   for xx,v in zip(pos,vals):ax.text(xx,min(v+.02,1.02),f'{v:.2f}',ha='center',fontsize=7.5)
  ax.set_xticks(x,[label for _,label in specs]);ax.set_ylim(0,1.12);ax.set_title(f'Train {source} → test {target}');ax.grid(axis='y',alpha=.14);ax.set_axisbelow(True)
 axes[0].set_ylabel('Giá trị (0–1)');axes[1].legend(frameon=False);fig.tight_layout();save(fig,'07_character_cheo.png')

def cv_comparison():
 specs=[('A','full'),('A','common'),('A','unique'),('B','full'),('B','common'),('B','unique'),('AB','common')]
 x=np.arange(len(specs));w=.36;fig,ax=plt.subplots(figsize=(11,4.5))
 for i,(target,color) in enumerate((('A',BLUE),('B',ORANGE))):
  rows=[next(r for r in cv['cv_summary'] if r['source']==s and r['representation']==rep and r['target']==target) for s,rep in specs]
  means=[r['f1_mean'] for r in rows];std=[r['f1_std'] or 0 for r in rows];pos=x+(i-.5)*w
  ax.bar(pos,means,w,label='Fold '+target,color=color,yerr=std,capsize=2,error_kw={'lw':.8})
 ax.set_ylim(0,1.16);ax.set_xticks(x,[s+' / '+rep for s,rep in specs],rotation=15,ha='right');ax.set_ylabel('F1 trung bình ± SD');ax.set_title('3-fold theo nhóm domain (ngưỡng 0 cố định)')
 ax.legend(frameon=False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);fig.tight_layout();save(fig,'08_group_cv.png')

def feature_sets():
 f=cv['final_feature_counts'];fig,ax=plt.subplots(figsize=(7.6,3.6))
 labels=['A-only','Chung A∩B','B-only'];vals=[f['A_unique'],f['common'],f['B_unique']]
 bars=ax.barh(labels,vals,color=[BLUE,VIOLET,ORANGE],height=.62)
 for b,v in zip(bars,vals):ax.text(v+70,b.get_y()+b.get_height()/2,f'{v:,}',va='center',fontsize=9)
 ax.set_xlim(0,max(vals)*1.23);ax.set_xlabel('Số n-gram trong vocabulary top-K');ax.set_title('Phân chia đặc trưng character trên train');ax.grid(axis='x',alpha=.13);ax.set_axisbelow(True);fig.tight_layout();save(fig,'09_ngram_chung_rieng.png')

for f in (draw_pipeline,draw_distributions,heatmaps,confusion,shortcuts,perturb,character_comparison,cv_comparison,feature_sets):f()
print('Built nine aggregate-only figures')

# Document content is shared by DOCX and PDF. Heading labels follow the sample.
content=[]
def h(level,text):content.append(('heading',level,text))
def p(text):content.append(('paragraph',text))
def bullet(text):content.append(('bullet',text))
def table(caption,headers,rows,note=None):content.append(('table',caption,headers,rows,note))
def figure(filename,caption,note=None):content.append(('figure',filename,caption,note))
def pagebreak():content.append(('pagebreak',))
def num(value):return f'{value:,.0f}'.replace(',','.')
def dec(value,n=4):return f'{value:.{n}f}'.replace('.',',')
def pct(value,n=2):return f'{value*100:.{n}f}'.replace('.',',')+'%'

h(1,'1. Giới thiệu về bài toán')
h(2,'1.1 Bối cảnh')
p('Phishing là hình thức lừa người dùng truy cập hoặc tương tác với tài nguyên giả mạo nhằm chiếm đoạt thông tin hay tài sản. Trước khi mở một trang, hệ thống có thể phân tích chuỗi URL như một dạng dữ liệu văn bản để hỗ trợ sàng lọc. Tuy nhiên, một kết quả dự đoán chỉ là tín hiệu rủi ro, không phải bằng chứng kết luận một địa chỉ an toàn hay độc hại.')
p('Các bộ dữ liệu công bố có cách thu thập, gán nhãn, tỷ lệ lớp và định dạng URL khác nhau. Một mô hình đạt điểm rất cao khi train và test cùng nguồn chưa chắc giữ hiệu quả khi chuyển sang nguồn khác. Do đó, báo cáo xem xét cả đánh giá cùng nguồn lẫn chéo nguồn, bên cạnh phân tích những đặc trưng cú pháp mà mô hình có thể học tắt.')
h(2,'1.2 Phát biểu bài toán')
p('Đầu vào là một chuỗi URL được xử lý ngoại tuyến; đầu ra là điểm số và quyết định nhị phân: 0 = benign và 1 = phishing. Dữ liệu dùng hai nguồn A (PhiUSIIL) và B (URL-Phish v2). Với mỗi mô hình, train trên nguồn A hoặc B rồi test trên cả A và B, tạo bốn hướng A→A, A→B, B→A và B→B.')
p('Phạm vi là URL-only: không gửi request tới URL, không phân giải DNS, không tải hay thực thi nội dung trang; không sử dụng HTML, WHOIS hoặc các cột đặc trưng tính sẵn của hai bộ dữ liệu. URL có thể chứa thông tin nhạy cảm nên báo cáo chỉ trình bày số liệu tổng hợp.')
h(2,'1.3 Thách thức của bài toán')
bullet('Khác biệt miền: quy trình thu thập và cách biểu diễn URL có thể làm thay đổi đồng thời phân phối đặc trưng và mối liên hệ giữa đặc trưng với nhãn.')
bullet('Mất cân bằng lớp: tỷ lệ phishing trên B-test chỉ 8,69%, vì vậy false positive cao có thể làm precision giảm mạnh dù recall cao.')
bullet('Rò rỉ dữ liệu: URL và registrable domain có thể trùng giữa hai nguồn; phải kiểm tra toàn cục trước khi chia nhóm và không fit preprocessing trên tập test.')
bullet('Tính bất biến cú pháp và tính hợp lệ của nhãn: các chuỗi chỉ khác dấu gạch chéo có thể tạo biểu diễn khác nhau; không được tự coi mọi thay đổi path hay query là bảo toàn ngữ nghĩa.')
bullet('Khả năng giải thích: độ quan trọng theo mô hình hoặc tương quan chỉ là bằng chứng mô tả; cần kiểm tra đối chứng và nêu giới hạn của từng phép đo.')
h(2,'1.4 Mục tiêu, phạm vi và bố cục báo cáo')
p('Mục tiêu là mô tả pipeline có thể tái lập, so sánh RF, LinearSVC, CharCNN và một số biểu diễn character; đánh giá 2×2; kiểm tra chéo theo nhóm domain; và phân tích nguyên nhân của sai lệch hiệu năng. Phần 1 giới thiệu bài toán, phần 2 trình bày cơ sở lý thuyết, phần 3 mô tả dữ liệu, quy trình, kết quả và phân tích lỗi; cuối báo cáo là tài liệu tham khảo và phụ lục.')
p('Báo cáo tổng hợp kết quả thực nghiệm URL-only hiện có của phạm vi TV3. Bảng phân công phản ánh tên đã đối chiếu và vai trò đề xuất, không hàm ý đã kiểm chứng tiến độ hay có kết quả thực nghiệm của TV1/TV2. Thông tin hành chính và tỷ lệ đóng góp phải được nhóm xác nhận trước khi nộp.')

h(1,'2. Cơ sở lý thuyết')
h(2,'2.1 URL như dữ liệu văn bản')
p('URL gồm scheme, authority/host và có thể có path, query, fragment. Trong bài toán này, URL được xem như chuỗi ký tự thay vì câu ngôn ngữ tự nhiên. Việc phân tích thành phần giúp tính đặc trưng như độ dài, số dấu, tỷ lệ chữ số và entropy, trong khi character n-gram ghi nhận các mảnh ký tự liền kề [3], [7].')
p('Không áp dụng mặc định những bước dành cho tiếng Việt tự nhiên như bỏ từ dừng, stemming hay tách từ tiếng Việt: chúng không phù hợp với cú pháp URL và có thể thay đổi thông tin. Đặc biệt, không tự chuyển chữ hoa/thường của path hoặc query vì có thể làm đổi ý nghĩa tài nguyên.')
h(2,'2.2 Tiền xử lý và biểu diễn ký tự')
h(3,'2.2.1 Đặc trưng lexical và theo thành phần')
p('Baseline dùng 17 đặc trưng số: độ dài URL/host/path/query; số chữ số, chữ cái; số lần xuất hiện của một số dấu; cờ HTTPS; và Shannon entropy tính trên phân bố ký tự của từng URL. Mô hình mở rộng đếm và tính tỷ lệ ký tự trên toàn URL và từng thành phần host, directory, file và query. Đây là các đặc trưng suy trực tiếp từ chuỗi, không yêu cầu truy cập mạng.')
p('Entropy được tính H(x) = −Σ p(c) log₂ p(c), với p(c) là tần suất ký tự c trong URL x. Giá trị cao có thể liên quan đến tính đa dạng ký tự nhưng không tự khẳng định URL là phishing. Các đặc trưng có thể tương quan, ví dụ số dấu / thường liên quan độ dài path.')
h(3,'2.2.2 Binary character n-gram và TF-IDF')
p('Một character n-gram là dãy n ký tự liên tiếp. Binary n-gram cho biết một mảnh có xuất hiện trong URL hay không; thí nghiệm dùng 1–2 gram. TF-IDF character 3–5 gram giảm trọng số các mảnh xuất hiện phổ biến: TF đo tần suất trong URL, IDF tăng trọng số tương đối của mảnh ít xuất hiện trên tập train [3], [4].')
p('Với tập D gồm N URL train và df(t) URL chứa n-gram t, một dạng IDF có làm trơn là idf(t) = log((1 + N)/(1 + df(t))) + 1. Công thức và chuẩn hóa thực tế theo scikit-learn; thí nghiệm dùng sublinear TF. Vocabulary, IDF và scaler được fit lại trên train tương ứng, không học từ validation/test.')
h(2,'2.3 Các thuật toán phân loại')
h(3,'2.3.1 Random Forest')
p('Random Forest tổng hợp nhiều cây quyết định được huấn luyện trên các mẫu bootstrap; khi tách nút, mỗi cây xem xét tập con đặc trưng ngẫu nhiên [5]. Phân loại có thể dùng trung bình tỷ lệ lớp từ các lá làm score. Trong thực nghiệm, rừng gồm 150 cây và đầu vào là vector lexical; RF không yêu cầu chuẩn hóa thang đo như SVM tuyến tính.')
h(3,'2.3.2 Máy hỗ trợ véc-tơ tuyến tính')
p('SVM tuyến tính tìm siêu phẳng có biên phân loại lớn đồng thời điều tiết lỗi và độ phức tạp [6]. Điểm quyết định có dạng s(x) = wᵀx + b; điểm này là margin, không mặc định là xác suất. Trong baseline, StandardScaler chỉ fit trên source train; mô hình là scikit-learn LinearSVC, không đồng nhất về implementation với mọi SVM tuyến tính khác.')
h(3,'2.3.3 Character-level CNN')
p('CharCNN mã hóa từng ký tự thành token cố định: PAD = 0, ký tự ASCII in được có mã riêng, ký tự khác dùng UNK. Chuỗi được cắt/pad theo chiều dài chọn từ train nguồn. Token đi qua embedding, một Conv1D kernel 3, ReLU, masked global max-pooling, dropout và đầu ra nhị phân; masking ngăn vị trí padding chi phối pooling.')
p('CNN được huấn luyện với binary cross-entropy và Adam. Trong lần chạy workspace này, mô hình chỉ chạy 1 epoch trên CPU; do đó không được coi là tái lập đầy đủ cấu hình notebook tối đa 6 epoch. Đây là baseline CNN cơ bản, không phải tái lập nguyên vẹn URLNet [7].')
h(2,'2.4 Chia nhóm, cross-dataset và thích nghi miền')
p('Train dùng để fit mô hình; validation nguồn dùng để chọn ngưỡng; test dùng để báo kết quả sau khi mô hình cố định. Các URL cùng registrable domain được gán vào cùng partition trên toàn A/B bằng PSL offline. Kiểm soát này hạn chế rò rỉ domain nhưng không đảm bảo các campaign hoặc nguồn thu thập độc lập [8].')
p('Thí nghiệm cross-validation dùng GroupKFold 3 fold trên train, bảo đảm một group không đồng thời nằm trong fold-train và fold-heldout. Từ vựng full của từng nguồn chỉ học train nguồn; common và unique được tính từ vocabulary của cả A-train và B-train không nhãn, do đó là unsupervised target-domain adaptation. Mô hình AB/common dùng nhãn train của cả hai nguồn, không phải đánh giá source-only.')
p('Notebook XAI tham khảo phân tích full/common/unique trên các cột đặc trưng bảng được ánh xạ, có đánh giá model gộp; nó không định nghĩa chính những character n-gram được dùng ở đây [9]. Phần thực nghiệm chỉ lấy cảm hứng so sánh, không tuyên bố tái lập notebook tham khảo.')
h(2,'2.5 Độ đo đánh giá')
p('Với phishing là lớp dương: TP là phishing dự đoán phishing; FN là phishing bị bỏ sót; FP là benign bị cảnh báo; TN là benign dự đoán benign. Các độ đo tại ngưỡng: Precision = TP/(TP+FP), Recall = TP/(TP+FN), FPR = FP/(FP+TN), F1 = 2·Precision·Recall/(Precision+Recall).')
p('Balanced accuracy lấy trung bình recall hai lớp. ROC-AUC đo chất lượng xếp hạng trên các ngưỡng; average precision (AP) tổng hợp precision theo recall, cần đọc cùng tỷ lệ lớp dương (prevalence) [10]. AUC gần 0,5 không có nghĩa mọi vùng precision–recall đều bằng baseline. Khi mẫu số bằng 0 phải nêu quy ước hoặc báo không xác định.')
p('Ngưỡng được chọn trên validation nguồn để tối đa recall với FPR ≤ 1% khi đủ số âm và nhóm âm; nếu bằng chứng không đủ thì dùng ngưỡng dự phòng. Ràng buộc trên validation không đảm bảo FPR ≤ 1% trên nguồn khác hoặc dữ liệu triển khai.')

h(1,'3. Thực nghiệm và kết quả')
h(2,'3.1 Môi trường và công cụ')
p('Các phép chạy thực được thực hiện trực tiếp trong workspace, CPU 2 threads, seed 42, không sampling train/test; dùng numpy 1.26.4, pandas 2.3.3, scikit-learn 1.9.1, PyTorch 2.2.2 và tldextract 5.3.0. Notebook 05 là baseline package, 06 nhúng code thư viện, 07 là bản NumPy giáo dục với ngân sách lấy mẫu khác, 08 triển khai thí nghiệm character theo nhóm. Báo cáo số thực ở đây sử dụng baseline 05, các biến thể 05/06 và group-CV 08; không coi 07 là phép thử tương đương.')
table('Bảng 3.1. Cấu hình các lần chạy thực', ['Thí nghiệm','Thiết lập chính','Thời gian'],[
 ['Baseline 2×2','RF 150 cây; LinearSVC; CharCNN 1 epoch; full train/test','106,57 s'],
 ['Character 2×2','RF/SVM theo thành phần; binary 1–2 gram; TF-IDF 3–5 gram','157,80 s'],
 ['NLP Group-CV','3 fold train-only; 10.000 n-gram/nguồn; full/common/unique','341,41 s']],
 'Thời gian thực đo trong workspace; không so trực tiếp như benchmark phần cứng.')
h(2,'3.2 Nguồn và phạm vi dữ liệu')
p('Nguồn A là PhiUSIIL Phishing URL Dataset do UCI công bố; B là URL-Phish v2 của Mendeley [1], [2]. File A bản mirror LF được khôi phục CRLF và khớp SHA-256 đã cấu hình; B khớp SHA-256 của bản v2. Chỉ chọn URL và nhãn; các cột khác không được đưa vào mô hình.')
table('Bảng 3.2. Audit và ánh xạ nhãn hai nguồn',['Nguồn','Dòng gốc','Loại','Còn lại','Nhãn gốc → nội bộ'],[
 ['A · PhiUSIIL','235.795','1.392','234.403','0→1 phishing; 1→0 benign'],
 ['B · URL-Phish v2','116.600','40','116.560','0→0 benign; 1→1 phishing']],
 'URL không hỗ trợ bị loại. Mapping theo tài liệu nguồn, không xác minh thủ công từng nhãn.')
p('Hash A: a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6. Hash B: d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1. File A phục hồi đặt trong thư mục tạm khi chạy và có thể không tồn tại ở phiên sau; cần cung cấp lại file đúng hash khi tái lập.')
h(2,'3.3 Làm sạch, nhãn và audit overlap')
h(3,'3.3.1 Làm sạch và quy tắc xử lý')
p('Pipeline xác minh fingerprint, schema, nhãn và URL trước khi train. Parser chỉ nhận các URL được hỗ trợ theo chính sách HTTP/HTTPS, authority hợp lệ và domain có thể đăng ký theo PSL offline; lỗi được đếm theo nguồn và loại. Không tự sửa nhãn sai hoặc gộp các URL có nhãn canonical xung đột: trường hợp này làm audit dừng.')
p('Canonical key chuẩn hóa scheme/host, bỏ port mặc định và fragment, giữ path/query. Không decode percent-encoding và không đối sánh gần đúng. Bản trùng được giữ lại và tính trong metric theo dòng; do đó các group lớn có thể ảnh hưởng nhiều hơn nhóm nhỏ.')
h(3,'3.3.2 Overlap và phân phối')
p('Sau audit có 595 canonical URL và 7.135 group domain chung giữa A/B; tổng 2.604 dòng trùng canonical toàn cục. Riêng trùng nội bộ A có 604 canonical key/1.230 dòng, B có 1.020 key/2.403 dòng. Các nhóm trùng có thể giao nhau; không cộng số dòng của hai loại như thể độc lập. Audit overlap chỉ để kiểm toàn vẹn dữ liệu, không phải nguồn đặc trưng cho model.')
table('Bảng 3.3. Phân bố lớp sau audit',['Nguồn','Tập','Benign','Phishing','Tổng','Tỷ lệ phishing'],[[s,part,num(audit['class_counts'][s][part]['0']),num(audit['class_counts'][s][part]['1']),num(sum(audit['class_counts'][s][part].values())),pct(audit['class_counts'][s][part]['1']/sum(audit['class_counts'][s][part].values()))] for s in ('A','B') for part in ('train','validation','test')], 'Một seed; chia theo group thay vì đảm bảo tỷ lệ chính xác theo dòng.')
figure('02_phan_bo_lop.png','Hình 3.1. Số dòng theo lớp và partition của hai nguồn','Nguồn: audit của lần chạy workspace; nhãn dương là phishing.')
h(2,'3.4 Tiền xử lý và tổ chức thí nghiệm')
figure('01_quy_trinh.png','Hình 3.2. Quy trình baseline 2×2 theo nhóm domain','Sơ đồ nhóm tổng hợp từ pipeline hiện có. FPR chỉ là mục tiêu trên validation nguồn, không bảo đảm trên target.')
p('Seed 42 gán mỗi registrable domain vào train/validation/test trên toàn A/B theo hash, với tỷ lệ mục tiêu theo group 70/15/15. Tất cả mô hình và ngưỡng được fit/chọn trên train/validation trước khi gọi test trong phiên chạy. Kiểm tra chéo khẳng định cùng group/canonical key không nằm ở nhiều partition; test đã từng được xem trong các vòng trước nên không còn là đánh giá xác nhận độc lập.')
p('Để tránh ngộ nhận về cách xử lý, URL dùng làm input không bị thay đổi theo các phép đối chứng trong mục 3.7. Mọi phép thay đổi dấu / chỉ là chẩn đoán sau khi model đã cố định và được thực hiện trên validation, không thay dữ liệu train hay chỉnh ngưỡng.')
h(2,'3.5 Trích chọn đặc trưng và huấn luyện')
p('Trong baseline, RF và SVM dùng cùng vector 17 đặc trưng lexical; CNN dùng dãy ký tự của chính URL đó. Mỗi nguồn A/B có ba model-source, do vậy có sáu mô hình và 12 ô test. Validation chọn threshold theo quy tắc nguồn; score SVM/CNN là margin/logit, không coi là xác suất được hiệu chuẩn.')
table('Bảng 3.4. Biểu diễn và cấu hình chính',['Biểu diễn','Mô hình','Thiết lập đã chạy'],[
 ['Lexical baseline','RF / LinearSVC','17 đặc trưng; RF 150 cây; scaler chỉ cho SVM'],
 ['Chuỗi ký tự','CharCNN','Embedding 32; Conv1D 64 kernel 3; 1 epoch CPU'],
 ['Thành phần URL','RF / LinearSVC','Đếm, tỷ lệ, entropy theo URL/host/directory/file/query'],
 ['Binary char n-gram','LinearSVC','1–2 gram; tối đa 8.192 feature; min_df=2'],
 ['TF-IDF char n-gram','LinearSVC','3–5 gram; tối đa 40.000 feature; min_df=2']],
 'N-gram lấy tối đa 256 ký tự đầu; vocab và IDF chỉ fit train nguồn.')
p('Bản group-CV dùng top 10.000 character 3–5 gram cho từng nguồn, phân biệt hoa/thường. Tập common là giao hai vocabulary đã giới hạn; unique là hiệu sau lọc, không chứng minh n-gram đó chỉ tồn tại trong một dataset trên toàn bộ dữ liệu. Thí nghiệm pooled sử dụng nhãn train của cả A và B nên có điều kiện thông tin khác baseline source-only.')

h(2,'3.6 Kết quả')
h(3,'3.6.1 Kết quả baseline 2×2')
p('Bảng 3.5 báo cáo kết quả trên cùng cohort test cho từng model-source. B-test gồm 1.433 phishing trong 16.486 dòng, prevalence 8,69%; A-test gồm 13.738 phishing trong 33.898 dòng, prevalence 40,53%. Các giá trị là một lần chạy, không có khoảng tin cậy hay lặp seed.')
ordered=sorted(base['results'],key=lambda x:({'RF':0,'LinearSVC':1,'CharCNN':2}[x['model']],x['source'],x['target']))
table('Bảng 3.5. Kết quả baseline trên test',['Mô hình','Train → test','N','Prec.','Recall','F1','FPR','AP','AUC'],[[r['model'],r['source']+'→'+r['target'],num(r['support']),dec(r['precision']),dec(r['recall']),dec(r['f1']),dec(r['fpr']),dec(r['average_precision']),dec(r['roc_auc'])] for r in ordered], 'AUC là ROC-AUC; AP không phải cách gọi thay thế chính xác cho mọi định nghĩa PR-AUC. CNN chỉ 1 epoch.')
figure('03_f1_baseline.png','Hình 3.3. Ma trận F1 2×2 của các mô hình baseline','Số liệu: test đã quan sát; nguồn train theo hàng, nguồn test theo cột.')
p('RF đạt F1 0,9896 trên A→A nhưng 0,1668 trên A→B; LinearSVC đạt 0,9865 trên A→A và 0,1691 trên A→B. Cùng nguồn và chéo nguồn có sự khác biệt rất lớn. Chiều B→A của RF và SVM lần lượt có recall 0,3125 và 0,2718: nhiều URL phishing không vượt ngưỡng đã chọn trên B.')
figure('04_confusion_rf.png','Hình 3.4. Ma trận nhầm lẫn RF ở hai chiều chéo nguồn','Số trong ô là số dòng; tỷ lệ trong ngoặc chuẩn hóa theo từng lớp thực, không phải theo toàn bộ test.')
p('Tại A→B, RF gắn nhãn nhầm 14.042/15.053 benign (FPR 0,9328); SVM gắn nhầm 13.816/15.053 benign (FPR 0,9178). Dù recall của cả hai khoảng 0,983, precision chỉ xấp xỉ 0,09 do số false positive lớn và prevalence B-test thấp. AUC lần lượt 0,5173 và 0,5053, cho thấy chất lượng xếp hạng trên toàn bộ các cặp lớp gần ngẫu nhiên.')
p('Ngược lại, RF B→A có ROC-AUC 0,7705 nhưng recall tại threshold nguồn chỉ 0,3125. Điều này cho thấy còn tín hiệu xếp hạng nhưng chưa chứng minh có ngưỡng triển khai tốt. SVC B→A có ROC-AUC 0,5068; chỉ điều chỉnh threshold không thể tự thay đổi AUC.')
h(3,'3.6.2 So sánh đặc trưng character')
figure('07_character_cheo.png','Hình 3.5. F1 và FPR của bốn biến thể character ở hai chiều chéo nguồn','Ngưỡng được chọn riêng theo validation nguồn; xem bảng đầy đủ ở Phụ lục A.')
p('Ở chiều A→B, bốn biến thể character có F1 từ 0,1663 đến 0,1751 và FPR từ 0,8960 đến 0,9536. Binary 1–2 gram có AUC 0,6559 nhưng FPR vẫn 0,9536 tại ngưỡng nguồn. TF-IDF 3–5 gram có AUC 0,4986 và AP 0,0774, thấp hơn prevalence B-test 0,0869. Chỉ thay cách biểu diễn không tự động khắc phục shift.')
p('Ở B→A, TF-IDF 3–5 gram + SVM đạt F1 0,7096 và recall 0,5614, so với baseline SVM F1 0,4242 và recall 0,2718; FPR tương ứng tăng từ 0,0066 lên 0,0143. Đây là so sánh mô tả trên test đã xem, không dùng để khẳng định mô hình tốt nhất cho triển khai. Hai mô hình có threshold số học khác nhau dù dùng chung quy tắc chọn trên validation nguồn.')
h(3,'3.6.3 Group cross-validation và đặc trưng chung/riêng')
figure('09_ngram_chung_rieng.png','Hình 3.6. Số n-gram chung và riêng sau giới hạn top-K trên train','Common/unique được xác định bằng vocabulary của cả A-train và B-train không nhãn; không xuất token.')
p('Mỗi nguồn có vocabulary top-10.000 n-gram; giao gồm 6.121, mỗi phần hiệu gồm 3.879. Các lượng này phụ thuộc min_df, top-K, chiều dài cắt và tập train, không phải tập n-gram độc quyền vĩnh viễn của nguồn. Common/unique sử dụng văn bản train của target nên có thông tin thích nghi miền không nhãn.')
figure('08_group_cv.png','Hình 3.7. F1 trung bình và độ lệch chuẩn trên ba fold theo domain','Ngưỡng 0 cố định. AB/common dùng nhãn train A+B; không so như zero-shot. SD qua ba fold không phải khoảng tin cậy.')
p('Với ngưỡng 0 trên fold-heldout, A/full→B có F1 trung bình 0,3080 và FPR trung bình 0,8278; A/common→B có F1 0,3063 và FPR 0,8345. Trên test sau chọn threshold validation, hai ô này có F1 0,1749 và 0,1745. Không so trực tiếp F1 giữa CV và test như cùng operating point: threshold khác, và tỷ lệ phishing của B-heldout qua các fold là 13,37%, 18,85%, 14,83%, so với 8,69% trên B-test.')
p('A/unique→B trên test đạt F1 0,4763 và FPR 0,0351 nhưng chỉ 51,46% URL test có ít nhất một n-gram active. B/unique→A có độ phủ 50,34% và recall 0,1538. Các kết quả unique có adaptation không nhãn và đã quan sát test; không đủ cơ sở để chọn model hay khẳng định sẽ tốt hơn trong tương lai.')
p('AB/common→B đạt F1 0,8434 nhưng mô hình được train với nhãn B, nên không so ngang bằng A→B source-only. Ngưỡng pooled được chọn trên validation gộp; FPR B-test là 2,06%, minh họa rằng một ràng buộc pooled không bảo đảm kiểm soát riêng từng miền. Toàn bộ kết quả CV và test nằm trong Phụ lục B.')
h(2,'3.7 Phân tích lỗi')
h(3,'3.7.1 Khác biệt phân bố theo lớp')
figure('05_shift_cu_phap.png','Hình 3.8. Tỷ lệ URL có path và HTTPS theo nguồn và lớp trên train','Path khác rỗng bao gồm cả dấu / ở root. Đây là thống kê dữ liệu, không phải quy tắc an toàn.')
p('A-train có 94.562/94.562 URL benign path rỗng và HTTPS. Trong B-train, 89,01% benign có path, trong đó 65,79% tổng benign chỉ có dấu / ở root; chỉ 34,84% benign dùng HTTPS. Tỷ lệ HTTPS ở phishing là 48,53% tại A nhưng 92,52% tại B: tương quan giữa HTTPS và nhãn đổi chiều giữa hai nguồn.')
p('Trong RF-A, impurity importance của HTTPS là 0,4462, path_length là 0,1864 và số dấu slash là 0,1692. Hệ số SVM chuẩn hóa của HTTPS lần lượt −0,8707 ở A và +0,4217 ở B. Đây là bằng chứng model có thể dựa vào shortcut theo nguồn, nhưng importance có thể thiên lệch và đặc trưng tương quan; không diễn giải như hiệu ứng nhân quả.')
h(3,'3.7.2 False positive và false negative theo nhóm')
p('B-test có 13.324 benign URL với path khác rỗng. RF-A và SVM-A dự đoán phishing cả 13.324 URL trong nhóm này tại ngưỡng đã khóa; CharCNN-A dự đoán phishing 13.299. Ở chiều ngược, A-test có 5.900 phishing URL path rỗng: RF-B phát hiện 271/5.900 (4,59%), còn SVM-B phát hiện 177/5.900 (3,00%).')
p('Các phân tích nhóm chỉ mô tả sự đồng xuất hiện của điều kiện path với lỗi; chúng không tách riêng được đóng góp của scheme, độ dài hay các đặc trưng khác. Không có URL, hostname hoặc ví dụ dự đoán riêng lẻ nào được trích trong báo cáo.')
h(3,'3.7.3 Đối chứng một dấu gạch chéo trên validation')
figure('06_doi_chung_slash.png','Hình 3.9. Độ nhạy với thay đổi dấu / trên URL benign validation','Thêm/bỏ dấu / tại root URL không query/fragment; giữ model và ngưỡng A. Không mở URL hay xác minh nhãn sau biến đổi.')
p('Với 20.128 benign A-validation không path, thêm dấu / làm số dự đoán phishing của RF-A tăng từ 170 lên 20.128 và của SVM-A từ 176 lên 20.128. CharCNN-A tăng từ 195 lên 19.921. Trên 9.705 benign B-validation có root slash, bỏ dấu / làm tỷ lệ dự đoán phishing của RF-A giảm từ 100% xuống 76,52%, SVM-A từ 100% xuống 70,03%.')
p('Thí nghiệm cho thấy độ nhạy rất lớn của mô hình với cú pháp root. Tuy nhiên, không thể giả định mọi thay đổi URL đều bảo toàn nhãn hoặc nội dung, và sau khi bỏ / phần lớn benign B vẫn bị dự đoán phishing. Do đó path không giải thích toàn bộ lỗi; quy trình thu thập, HTTPS và các đặc trưng khác cũng cần được kiểm tra.')
h(2,'3.8 Kết luận và hướng phát triển')
p('Trên hai nguồn đã kiểm hash, các mô hình baseline có hiệu năng cùng nguồn cao nhưng transfer A→B thất bại nghiêm trọng tại ngưỡng validation nguồn; trong chiều B→A, recall còn thấp. Character n-gram và phân tích common/unique cung cấp góc nhìn bổ sung nhưng không đảm bảo giảm lỗi trên mọi hướng. Sự phụ thuộc vào dấu / và tương quan HTTPS đảo chiều là các dấu hiệu mạnh của shortcut và distribution shift.')
bullet('Rà soát nguồn thu thập, chính sách gán nhãn, tính đại diện và sự độc lập theo thời gian/campaign; group split theo domain không giải quyết hết mọi phụ thuộc.')
bullet('Đăng ký trước ablation hoặc chuẩn hóa cú pháp phù hợp use case, kiểm chứng ngữ nghĩa trước khi biến đổi, chỉ fit và chọn model/ngưỡng trên dữ liệu train/validation hợp lệ.')
bullet('Đánh giá full/common/unique và AB trong đúng điều kiện thông tin; nếu dùng target train không nhãn thì ghi rõ adaptation, còn AB dùng nhãn cả hai nguồn không phải source-only.')
bullet('Đóng băng thiết kế trước khi kiểm tra trên cohort mới, độc lập và ưu tiên khác thời gian/campaign; báo prevalence, support, AP, AUC, FPR, độ bất định và chi phí lỗi. Không chọn model từ test đã quan sát.')
p('Những con số trong báo cáo là một lần chạy thăm dò trên dữ liệu đã nêu, không chứng minh an toàn vận hành hoặc khả năng phát hiện mọi URL phishing. Nhóm cần bổ sung kết quả đã xác minh của các thành viên khác, nếu có, và hoàn thiện thông tin hành chính trước khi nộp.')

h(1,'Tài liệu tham khảo')
refs=[
 '[1] A. Prasad và S. Chandra, “PhiUSIIL Phishing URL (Website),” UCI Machine Learning Repository, 2024. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset',
 '[2] Mendeley Data, “URL-Phish dataset, version 2,” DOI: 10.17632/65z9twcx3r.2. https://data.mendeley.com/datasets/65z9twcx3r/2',
 '[3] C. D. Manning, P. Raghavan và H. Schütze, Introduction to Information Retrieval, Cambridge University Press, 2008. https://nlp.stanford.edu/IR-book/',
 '[4] F. Pedregosa và cộng sự, “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, 12, 2011, tr. 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html',
 '[5] L. Breiman, “Random Forests,” Machine Learning, 45, 2001, tr. 5–32. https://doi.org/10.1023/A:1010933404324',
 '[6] C. Cortes và V. Vapnik, “Support-vector networks,” Machine Learning, 20, 1995, tr. 273–297. https://doi.org/10.1007/BF00994018',
 '[7] H. Le và cộng sự, “URLNet: Learning a URL Representation with Deep Learning for Malicious URL Detection,” 2018. https://arxiv.org/abs/1802.03162',
 '[8] scikit-learn, “GroupKFold,” tài liệu API. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html',
 '[9] Deviation in Feature Contribution, “XAI_Phishing.ipynb,” artifact nghiên cứu ẩn danh. https://anonymous.4open.science/r/Deviation-in-Feature-Contribution-7760/Code/XAI_Phishing.ipynb',
 '[10] J. Davis và M. Goadrich, “The Relationship Between Precision-Recall and ROC Curves,” ICML, 2006. https://doi.org/10.1145/1143844.1143874',
 '[11] Báo cáo chẩn đoán và JSON tổng hợp trong workspace TV3, KET-QUA-CHAN-DOAN-CHEO-DATASET.json, KET-QUA-DAC-TRUNG-CHARACTER.json và KET-QUA-CV-NLP.json; kết quả một seed, đã xem test.'
]
for item in refs:p(item)

h(1,'Phụ lục A. Bảng kết quả character đầy đủ')
p('Cùng cohort test A/B và quy tắc chọn ngưỡng validation nguồn. Kết quả của 4 biểu diễn × 4 chiều được trình bày đủ, không dùng bảng test đã xem để chọn model.')
char_rows=sorted(char['results'],key=lambda x:(x['model'],x['source'],x['target']))
short={'LinearSVC_binary_char12':'SVM binary 1–2','LinearSVC_components':'SVM thành phần','LinearSVC_tfidf_char35':'SVM TF-IDF 3–5','RF_components':'RF thành phần'}
table('Bảng A.1. Các biến thể character trên test',['Biểu diễn','Hướng','N','Prec.','Recall','F1','FPR','AP','AUC'],[[short[r['model']],r['source']+'→'+r['target'],num(r['support']),dec(r['precision']),dec(r['recall']),dec(r['f1']),dec(r['fpr']),dec(r['average_precision']),dec(r['roc_auc'])] for r in char_rows], 'Số liệu thực, một seed. N-gram học vocabulary/IDF từ train nguồn.')
h(1,'Phụ lục B. Group-CV và ngưỡng baseline')
p('Bảng B.1 dùng ngưỡng 0 cố định cho từng fold; F1 trung bình và SD không phải kết quả trên test, không phải khoảng tin cậy. Common/unique dùng train không nhãn hai nguồn; AB dùng nhãn train cả hai nguồn.')
table('Bảng B.1. Trung bình và độ lệch chuẩn qua ba fold',['Train','Biểu diễn','Heldout','Số fold','F1 TB','SD F1','FPR TB','AUC TB'],[[r['source'],r['representation'],r['target'],str(r['f1_folds'])+'/'+str(r['folds_total']),dec(r['f1_mean']),dec(r['f1_std']),dec(r['fpr_mean']),dec(r['roc_auc_mean'])] for r in cv['cv_summary']], 'GroupKFold trên train; mỗi metric tính trung bình trên các fold khả dụng.')
table('Bảng B.2. NLP full/common/unique trên test',['Train','Biểu diễn','Test','N','F1','FPR','AP','AUC','Độ phủ'],[[r['source'],r['representation'],r['target'],num(r['support']),dec(r['f1']),dec(r['fpr']),dec(r['average_precision']),dec(r['roc_auc']),dec(r['nonempty_document_fraction'])] for r in cv['test_results']], 'Ngưỡng chọn trên validation nguồn; AB dùng validation gộp. Độ phủ là tỷ lệ URL có ít nhất một n-gram active.')
table('Bảng B.3. Ngưỡng và AP trên validation nguồn của baseline',['Nguồn','Mô hình','Threshold','AP validation','Quy tắc'],[[r['source'],r['model'],dec(r['threshold']),dec(r['validation_ap']),'Max recall, FPR ≤1%'] for r in base['validation_selections']], 'Threshold RF là score theo mô hình; SVM là margin; CNN là logit. Không so trực tiếp giá trị giữa các loại.')
h(1,'Phụ lục C. Ma trận nhầm lẫn baseline')
table('Bảng C.1. Số lượng theo bốn ô confusion matrix',['Mô hình','Train → test','TN','FP','FN','TP','Tổng'],[[r['model'],r['source']+'→'+r['target'],num(r['tn']),num(r['fp']),num(r['fn']),num(r['tp']),num(r['support'])] for r in ordered], 'Nhãn dương là phishing; các dòng trùng được giữ theo chính sách audit.')
p('Nguồn số liệu: các tệp JSON tổng hợp trong Phishing/du-an/thanh-vien/tv3-thai/ghi-chu. Script và notebook liên quan không lưu URL thô trong báo cáo này. Khi tái chạy, dùng file đầu vào đúng hash, quản lý dataset và output nhạy cảm ở nơi riêng tư.')

# Document rendering: editable DOCX, plus a paginated PDF with real TOC.
from docx import Document
from docx.shared import Cm, Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def set_docx_field(paragraph,instruction,placeholder=''):
 r=paragraph.add_run(); begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');r._r.append(begin)
 inst=OxmlElement('w:instrText');inst.set(qn('xml:space'),'preserve');inst.text=' '+instruction+' ';r._r.append(inst)
 sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');r._r.append(sep)
 if placeholder:
  t=OxmlElement('w:t');t.text=placeholder;r._r.append(t)
 end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');r._r.append(end)


def set_cell_background(cell,color):
 tcPr=cell._tc.get_or_add_tcPr();shd=tcPr.find(qn('w:shd'))
 if shd is None:shd=OxmlElement('w:shd');tcPr.append(shd)
 shd.set(qn('w:fill'),color)


def fix_row(row,header=False):
 trPr=row._tr.get_or_add_trPr();x=OxmlElement('w:cantSplit');trPr.append(x)
 if header:
  t=OxmlElement('w:tblHeader');t.set(qn('w:val'),'true');trPr.append(t)


def docx_table(document,headers,rows):
 t=document.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
 t.autofit=True
 for i,heading in enumerate(headers):
  c=t.rows[0].cells[i];c.text=str(heading);set_cell_background(c,'E7EFF4')
 fix_row(t.rows[0],True)
 for values in rows:
  row=t.add_row();fix_row(row)
  for i,value in enumerate(values):row.cells[i].text=str(value)
 for row in t.rows:
  for c in row.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(1);para.paragraph_format.space_before=Pt(1);para.paragraph_format.line_spacing=1.0
    for run in para.runs:
     run.font.name='Times New Roman';run.font.size=Pt(8.2 if len(headers)>=7 else 9.2)
     if row==t.rows[0]:run.bold=True
 return t


def docx_caption(document,text):
 par=document.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.CENTER
 par.paragraph_format.space_before=Pt(5);par.paragraph_format.space_after=Pt(4)
 run=par.add_run(text);run.italic=True;run.font.name='Times New Roman';run.font.size=Pt(10)
 return par


def make_docx():
 d=Document();sec=d.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
 sec.left_margin=Cm(3);sec.right_margin=Cm(2);sec.top_margin=Cm(2.2);sec.bottom_margin=Cm(2)
 sec.different_first_page_header_footer=True
 normal=d.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(12)
 normal.paragraph_format.line_spacing=1.25;normal.paragraph_format.space_after=Pt(5)
 normal.paragraph_format.first_line_indent=Cm(.7)
 for name,size in [('Heading 1',15),('Heading 2',13),('Heading 3',12)]:
  style=d.styles[name];style.font.name='Times New Roman';style.font.size=Pt(size);style.font.bold=True;style.font.color.rgb=RGBColor(0,0,0)
  style.paragraph_format.space_before=Pt(10);style.paragraph_format.space_after=Pt(4);style.paragraph_format.keep_with_next=True
 footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER;set_docx_field(footer,'PAGE')
 settings=d.settings.element;update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)
 def centered(text,size=12,bold=False,space_before=0,space_after=0):
  q=d.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.first_line_indent=Cm(0)
  q.paragraph_format.space_before=Pt(space_before);q.paragraph_format.space_after=Pt(space_after)
  r=q.add_run(text);r.bold=bold;r.font.name='Times New Roman';r.font.size=Pt(size);return q
 centered('HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG',13,True,space_before=24)
 centered('KHOA CÔNG NGHỆ THÔNG TIN I',12,True,space_after=8)
 centered('—————— o0o ——————',11,False,space_after=7)
 q=d.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.first_line_indent=Cm(0);q.add_run().add_picture(str(FIG/'logo-ptit.png'),width=Cm(3.5))
 centered('BÁO CÁO BÀI TẬP LỚN',18,True,space_before=14,space_after=6)
 centered('PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ KHẢ NĂNG TỔNG QUÁT HÓA CHÉO BỘ DỮ LIỆU',16,True,space_after=22)
 centered('Môn học: [Cần xác nhận]',12,True)
 centered('Giảng viên hướng dẫn: [Cần bổ sung]',12)
 centered('Nhóm sinh viên: [Cần bổ sung tên nhóm / lớp]',12)
 centered('Nguyễn Tất Thắng · Phạm Thanh Tân · Nguyễn Danh Thái',12,True)
 centered('Mã sinh viên: [Cần bổ sung và đối chiếu]',11)
 centered('Hà Nội, [tháng/năm]',12,True,space_before=56)
 d.add_page_break()
 d.add_heading('BẢNG PHÂN CHIA CÔNG VIỆC',level=1)
 p0=d.add_paragraph('Bảng ghi nhận nhân sự theo đối chiếu trước và phạm vi mô hình theo đề xuất; phân công, mức đóng góp và kết quả cá nhân cần nhóm xác nhận. Báo cáo tập trung các kết quả URL-only đã chạy trong workspace của phạm vi TV3.');p0.paragraph_format.first_line_indent=Cm(0)
 team=[['1','Nguyễn Tất Thắng','TV1: Random Forest, Logistic Regression; EBM là mô hình phụ theo kế hoạch.','[Xác nhận]'],['2','Phạm Thanh Tân','TV2: Logistic Regression, SVM tuyến tính; XGBoost là mô hình phụ theo kế hoạch.','[Xác nhận]'],['3','Nguyễn Danh Thái','TV3: Random Forest, SVM và CharCNN; phần thực nghiệm A/B trong báo cáo.','[Xác nhận]']]
 docx_table(d,['STT','Thành viên','Phạm vi phân công','Đóng góp'],team)
 d.add_paragraph('MSSV, vai trò thực tế, tỷ lệ đóng góp và giảng viên hướng dẫn cần được nhóm điền, đối chiếu trước khi nộp. Không suy diễn kết quả của TV1/TV2 từ kết quả TV3.')
 d.add_heading('TÓM TẮT',level=1)
 d.add_paragraph('Báo cáo nghiên cứu phát hiện URL phishing theo hướng URL-only trên hai nguồn PhiUSIIL và URL-Phish v2, so sánh đánh giá cùng nguồn, chéo nguồn và GroupKFold theo domain. Thực nghiệm cho thấy hiệu năng cùng nguồn cao không đảm bảo chuyển miền: RF A→A có F1 0,9896 nhưng A→B chỉ 0,1668, với FPR 0,9328. Phân tích dữ liệu và đối chứng cú pháp cho thấy dấu / và tương quan HTTPS có liên quan mạnh tới shortcut; đây là kết quả thăm dò, cần cohort độc lập để xác nhận.')
 d.add_page_break();d.add_heading('MỤC LỤC',level=1)
 par=d.add_paragraph();par.paragraph_format.first_line_indent=Cm(0);set_docx_field(par,'TOC \\o "1-3" \\h \\z \\u','Mở trong Microsoft Word và nhấn Ctrl+A, F9 để cập nhật mục lục và số trang.')
 d.add_paragraph('Mục lục có số trang đã được tạo sẵn trong bản PDF đi kèm.')
 d.add_page_break();d.add_heading('DANH MỤC CHỮ VIẾT TẮT',level=1)
 docx_table(d,['Ký hiệu','Giải thích'],[['AP','Average precision'],['CNN','Convolutional Neural Network'],['CV','Cross-validation'],['FPR','False positive rate'],['NLP','Natural Language Processing'],['RF','Random Forest'],['ROC-AUC','Diện tích dưới đường cong ROC'],['SVM','Support Vector Machine'],['TF-IDF','Term frequency – inverse document frequency'],['URL','Uniform Resource Locator']])
 for item in content:
  kind=item[0]
  if kind=='heading':
   _,level,text=item
   if level==1: d.add_page_break()
   d.add_heading(text,level=level)
  elif kind=='paragraph':
   q=d.add_paragraph(item[1]);q.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
  elif kind=='bullet':
   q=d.add_paragraph(item[1],style='List Bullet');q.paragraph_format.first_line_indent=Cm(0)
  elif kind=='table':
   _,caption,headers,rows,note=item;docx_caption(d,caption);docx_table(d,headers,rows)
   if note:
    q=d.add_paragraph(note);q.paragraph_format.first_line_indent=Cm(0);q.runs[0].italic=True;q.runs[0].font.size=Pt(10)
  elif kind=='figure':
   _,filename,caption,note=item
   q=d.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.first_line_indent=Cm(0)
   q.add_run().add_picture(str(FIG/filename),width=Cm(15.5));docx_caption(d,caption)
   if note:
    q=d.add_paragraph(note);q.paragraph_format.first_line_indent=Cm(0);q.runs[0].italic=True;q.runs[0].font.size=Pt(10)
  elif kind=='pagebreak': d.add_page_break()
 d.core_properties.title='Phân loại URL phishing và đánh giá khả năng tổng quát hóa chéo bộ dữ liệu'
 d.core_properties.subject='Báo cáo thực nghiệm URL-only, PhiUSIIL và URL-Phish v2'
 d.core_properties.comments='Bản tổng hợp; thông tin hành chính và phân công cần nhóm xác nhận trước khi nộp.'
 d.save(DOCX)

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,
    Table,TableStyle,Image as RLImage,KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.utils import ImageReader

pdfmetrics.registerFont(TTFont('DVSerif','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('DVSerifBold','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))
pdfmetrics.registerFontFamily('DVSerif',normal='DVSerif',bold='DVSerifBold',italic='DVSerif',boldItalic='DVSerifBold')

ST={
 'body':ParagraphStyle('BodyVN',fontName='DVSerif',fontSize=10.1,leading=14.7,alignment=TA_JUSTIFY,spaceAfter=5,firstLineIndent=14,splitLongWords=True),
 'bullet':ParagraphStyle('BulletVN',fontName='DVSerif',fontSize=10.1,leading=15,alignment=TA_JUSTIFY,leftIndent=16,firstLineIndent=-10,spaceAfter=5,splitLongWords=True),
 'h1':ParagraphStyle('Section1',fontName='DVSerifBold',fontSize=14,leading=19,spaceBefore=2,spaceAfter=10,keepWithNext=True),
 'h2':ParagraphStyle('Section2',fontName='DVSerifBold',fontSize=11.6,leading=16,spaceBefore=8,spaceAfter=5,keepWithNext=True),
 'h3':ParagraphStyle('Section3',fontName='DVSerifBold',fontSize=10.6,leading=15,spaceBefore=7,spaceAfter=4,keepWithNext=True),
 'cover':ParagraphStyle('CoverVN',fontName='DVSerifBold',fontSize=11,leading=17,alignment=TA_CENTER,spaceAfter=5),
 'coverbig':ParagraphStyle('CoverBigVN',fontName='DVSerifBold',fontSize=17,leading=24,alignment=TA_CENTER,spaceAfter=12),
 'covertitle':ParagraphStyle('CoverTitleVN',fontName='DVSerifBold',fontSize=14.2,leading=21,alignment=TA_CENTER,spaceAfter=18),
 'front':ParagraphStyle('FrontVN',fontName='DVSerifBold',fontSize=14,leading=20,alignment=TA_CENTER,spaceAfter=13),
 'caption':ParagraphStyle('CaptionVN',fontName='DVSerif',fontSize=9.2,leading=12.5,alignment=TA_CENTER,spaceBefore=6,spaceAfter=5,keepWithNext=True),
 'note':ParagraphStyle('NoteVN',fontName='DVSerif',fontSize=8.3,leading=11.5,alignment=TA_LEFT,spaceAfter=7,textColor=colors.HexColor('#333333')),
 'cell':ParagraphStyle('CellVN',fontName='DVSerif',fontSize=7.5,leading=10,alignment=TA_CENTER,splitLongWords=True),
 'cellleft':ParagraphStyle('CellLeftVN',fontName='DVSerif',fontSize=8.4,leading=11.2,alignment=TA_LEFT,splitLongWords=True),
 'cellhead':ParagraphStyle('CellHeadVN',fontName='DVSerifBold',fontSize=7.6,leading=10,alignment=TA_CENTER,splitLongWords=True),
}


def pdftext(text): return html.escape(str(text),quote=False).replace('\n','<br/>')


def pdf_table(headers,rows,width):
 n=len(headers); weights=([1.7,1.2]+[1]*(n-2)) if n>3 else ([1]*n)
 if n==4:weights=[.65,1.45,2.9,1.0]
 if n==2:weights=[1,3.3]
 widths=[width*w/sum(weights) for w in weights]
 matrix=[[Paragraph(pdftext(x),ST['cellhead']) for x in headers]]
 for row in rows:
  cells=[]
  for i,x in enumerate(row):
   style=ST['cellleft'] if n<=4 and i in (1,2) else ST['cell']
   cells.append(Paragraph(pdftext(x),style))
  matrix.append(cells)
 t=Table(matrix,colWidths=widths,repeatRows=1,hAlign='CENTER',splitByRow=1)
 t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.35,colors.HexColor('#8998a1')),
  ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7eff4')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
  ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
  ('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3)]))
 return t


class ReportDoc(BaseDocTemplate):
 def afterFlowable(self,flowable):
  key=getattr(flowable,'_report_key',None)
  if key is None:return
  level=flowable._report_level;text=flowable.getPlainText()
  self.canv.bookmarkPage(key)
  self.canv.addOutlineEntry(text,key,level=level-1,closed=False)
  if level<=2:self.notify('TOCEntry',(level-1,text,self.page,key))


def make_pdf():
 page_w,page_h=A4;left=3*cm;right=2*cm;top=2.2*cm;bottom=2*cm
 width=page_w-left-right
 doc=ReportDoc(str(PDF),pagesize=A4,leftMargin=left,rightMargin=right,topMargin=top,bottomMargin=bottom,
  title='Phân loại URL phishing và đánh giá khả năng tổng quát hóa chéo bộ dữ liệu',author='Nhóm học máy — thông tin cần xác nhận')
 frame=Frame(left,bottom,width,page_h-top-bottom,id='normal',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
 def onpage(canvas,document):
  canvas.saveState()
  if document.page==1:
   canvas.setStrokeColor(colors.HexColor('#222222'));canvas.setLineWidth(.6);canvas.rect(1.4*cm,1.45*cm,page_w-2.8*cm,page_h-2.9*cm,stroke=1,fill=0)
  else:
   canvas.setFont('DVSerif',9);canvas.drawCentredString(page_w/2,1.2*cm,str(document.page))
  canvas.restoreState()
 doc.addPageTemplates(PageTemplate(id='main',frames=[frame],onPage=onpage))
 story=[]
 def add(text,style='body'):story.append(Paragraph(pdftext(text),ST[style]))
 story.append(Spacer(1,1.0*cm))
 add('HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG','cover');add('KHOA CÔNG NGHỆ THÔNG TIN I','cover');add('—————— o0o ——————','cover')
 logo=RLImage(str(FIG/'logo-ptit.png'),width=3.2*cm,height=3.2*cm*179/232);logo.hAlign='CENTER';story.append(logo)
 story.append(Spacer(1,.7*cm));add('BÁO CÁO BÀI TẬP LỚN','coverbig')
 add('PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ KHẢ NĂNG TỔNG QUÁT HÓA CHÉO BỘ DỮ LIỆU','covertitle')
 for text in ('Môn học: [Cần xác nhận]','Giảng viên hướng dẫn: [Cần bổ sung]','Nhóm / lớp: [Cần bổ sung]',
              'Nguyễn Tất Thắng · Phạm Thanh Tân · Nguyễn Danh Thái','Mã sinh viên: [Cần bổ sung và đối chiếu]'):add(text,'cover')
 story.append(Spacer(1,2.0*cm));add('Hà Nội, [tháng/năm]','cover');story.append(PageBreak())
 add('BẢNG PHÂN CHIA CÔNG VIỆC','front')
 add('Bảng ghi nhận nhân sự theo đối chiếu trước và phạm vi mô hình theo đề xuất; phân công, mức đóng góp và kết quả cá nhân cần nhóm xác nhận. Báo cáo tập trung kết quả URL-only đã chạy trong workspace của phạm vi TV3.')
 team=[['1','Nguyễn Tất Thắng','TV1: RF, Logistic Regression; EBM là mô hình phụ theo kế hoạch.','[Xác nhận]'],['2','Phạm Thanh Tân','TV2: Logistic Regression, SVM; XGBoost là mô hình phụ theo kế hoạch.','[Xác nhận]'],['3','Nguyễn Danh Thái','TV3: RF, SVM, CharCNN; phần thực nghiệm A/B của báo cáo.','[Xác nhận]']]
 story.append(pdf_table(['STT','Thành viên','Phạm vi phân công','Đóng góp'],team,width));story.append(Spacer(1,.25*cm))
 add('MSSV, vai trò thực tế, tỷ lệ đóng góp và giảng viên cần được nhóm xác nhận trước khi nộp. Không suy diễn kết quả của TV1/TV2 từ kết quả TV3.')
 add('TÓM TẮT','front')
 add('Báo cáo nghiên cứu phát hiện URL phishing theo hướng URL-only trên hai nguồn PhiUSIIL và URL-Phish v2, so sánh đánh giá cùng nguồn, chéo nguồn và GroupKFold theo domain. RF A→A có F1 0,9896 nhưng A→B chỉ 0,1668, với FPR 0,9328. Phân tích dữ liệu và đối chứng cú pháp cho thấy dấu / và tương quan HTTPS có liên quan mạnh tới shortcut; đây là kết quả thăm dò, cần cohort độc lập để xác nhận.')
 story.append(PageBreak());add('MỤC LỤC','front')
 toc=TableOfContents();toc.levelStyles=[
  ParagraphStyle('TOC1',fontName='DVSerifBold',fontSize=9.5,leading=15,leftIndent=0,firstLineIndent=0,spaceBefore=3),
  ParagraphStyle('TOC2',fontName='DVSerif',fontSize=9,leading=13,leftIndent=12,firstLineIndent=0),
  ParagraphStyle('TOC3',fontName='DVSerif',fontSize=8.5,leading=12,leftIndent=25,firstLineIndent=0)]
 toc.dotsMinLevel=0;story.append(toc);story.append(PageBreak());add('DANH MỤC CHỮ VIẾT TẮT','front')
 abbrev=[['AP','Average precision'],['CNN','Convolutional Neural Network'],['CV','Cross-validation'],['FPR','False positive rate'],['NLP','Natural Language Processing'],['RF','Random Forest'],['ROC-AUC','Diện tích dưới đường cong ROC'],['SVM','Support Vector Machine'],['TF-IDF','Term frequency – inverse document frequency'],['URL','Uniform Resource Locator']]
 story.append(pdf_table(['Ký hiệu','Giải thích'],abbrev,width))
 counter=0
 for item in content:
  kind=item[0]
  if kind=='heading':
   _,level,text=item
   if level==1:story.append(PageBreak())
   q=Paragraph(pdftext(text),ST['h'+str(level)]);counter+=1;q._report_key=f'section-{counter}';q._report_level=level;story.append(q)
  elif kind=='paragraph':add(item[1])
  elif kind=='bullet':add('• '+item[1],'bullet')
  elif kind=='table':
   _,caption,headers,rows,note=item;add(caption,'caption');story.append(pdf_table(headers,rows,width))
   if note:add(note,'note')
   story.append(Spacer(1,4))
  elif kind=='figure':
   _,filename,caption,note=item
   imgpath=FIG/filename;w,h=ImageReader(str(imgpath)).getSize();iw=min(width,15.7*cm);ih=iw*h/w
   image=RLImage(str(imgpath),width=iw,height=ih);image.hAlign='CENTER'
   block=[image,Spacer(1,3),Paragraph(pdftext(caption),ST['caption'])]
   if note:block.append(Paragraph(pdftext(note),ST['note']))
   if story and getattr(story[-1], '_report_level', None) is not None:
    block.insert(0,story.pop())
   story.append(KeepTogether(block))
  elif kind=='pagebreak':story.append(PageBreak())
 doc.multiBuild(story,maxPasses=5)


if __name__=='__main__':
 make_docx();print('DOCX:',DOCX)
 make_pdf();print('PDF:',PDF)
