"""Build descriptive EDA from existing aggregate JSON; never reads datasets.

Use --output-dir for new files. Inputs contain previously observed test results;
this script selects only train/validation lexical summaries and validation
subgroups, and does not export test summaries or any URL or domain identifier.
"""
import argparse
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'ghi-chu'


def js_divergence(p, q):
    """Jensen–Shannon divergence in bits, categorical inputs sum to one."""
    if len(p) != len(q) or not p or any(x < 0 or x > 1 for x in (*p, *q)):
        raise ValueError('Invalid categorical distribution')
    if not math.isclose(sum(p), 1, abs_tol=1e-10) or not math.isclose(sum(q), 1, abs_tol=1e-10):
        raise ValueError('Distribution must sum to one')
    m = [(a+b)/2 for a,b in zip(p,q)]
    return sum((a*math.log2(a/c) if a else 0) + (b*math.log2(b/c) if b else 0)
               for a,b,c in zip(p,q,m))/2


def feature_distribution(row, feature):
    if feature == 'path':
        return [1-row['has_any_path_rate'],row['root_slash_only_rate'],row['has_non_root_path_rate']]
    if feature == 'scheme':
        v=row['https_rate']
    elif feature == 'query':
        v=row['has_query_rate']
    else:
        raise ValueError('Unknown feature')
    return [1-v,v]


def build_summary(baseline, components):
    relevant=('rows','groups','has_any_path_rate','has_non_root_path_rate','root_slash_only_rate',
              'has_query_rate','https_rate','url_length_median','path_length_median')
    lexical = {}
    for r in baseline['lexical_summary']:
        if r['partition'] not in ('train','validation'):
            continue
        key=(r['source'],r['partition'],r['label'])
        if key in lexical or key[0] not in ('A','B') or key[2] not in (0,1):raise ValueError('Invalid lexical rows')
        lexical[key]={k:r[k] for k in relevant}
        if r['rows']<30 or r['groups']<5:raise ValueError('Insufficient subgroup support')
        for feature in ('path','scheme','query'):
            feature_distribution(lexical[key],feature)
    expected={(s,p,y) for s in ('A','B') for p in ('train','validation') for y in (0,1)}
    if set(lexical)!=expected:raise ValueError('Expected exactly eight development lexical groups')
    source_rows=[]
    for (s,p,y),r in sorted(lexical.items()):
        source_rows.append({'source':s,'partition':p,'label':y,**r})
    shifts=[]
    for source,target in (('A','A'),('A','B'),('B','A'),('B','B')):
        for label in (0,1):
            a=lexical[source,'train',label];b=lexical[target,'validation',label]
            shifts.append({'source':source,'target':target,'source_partition':'train',
                           'target_partition':'validation','label':label,
                           **{name:js_divergence(feature_distribution(a,name),feature_distribution(b,name))
                              for name in ('path','scheme','query')}})
    subgroups=[]
    for view in ('V0','V2','H+S','H+P','H+Q'):
        for model in ('RF','LinearSVC'):
            matches=[x for x in components['cells'] if (x['view'],x['model'],x['source'],x['target'],x['partition'])==(view,model,'A','B','validation')]
            if len(matches)!=1:raise ValueError('Expected one validation cell')
            chosen=[]
            for sub in matches[0]['subgroups']:
                if sub['label']!=0 or sub['attribute'] not in ('path','scheme'):continue
                chosen.append({k:sub[k] for k in ('attribute','value','status')})
                if sub['status']=='ok':chosen[-1].update({k:sub[k] for k in ('rows','groups','positive_prediction_rate')})
            subgroups.append({'view':view,'model':model,'source':'A','target':'B','partition':'validation',
                              'label':0,'subgroups':chosen})
    return {'scope':'derived from prior aggregates; development train and validation only; no raw input accessed',
            'input_sha256':baseline['source_files_sha256'], 'lexical':source_rows,
            'js_train_to_validation':shifts,'b_validation_benign_prediction_subgroups':subgroups,
            'privacy':'group suppression carries over from existing inputs; not anonymity or differential privacy',
            'warning':'A/B validation and old test already observed; descriptive post hoc, no independent confirmation'}


def esc(s):return html.escape(str(s),quote=True)


def svg_paths(data):
    rows=[x for x in data['lexical'] if x['partition']=='train']
    width,height=920,360; x0,y0=265,82; chart=570; barh=39
    colors=('#306b9a','#e59a36','#42a378'); names=('Rỗng','Chỉ /','Khác rỗng')
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
       '<rect width="100%" height="100%" fill="white"/>',
       '<g font-family="DejaVu Sans, Arial, sans-serif" fill="#172f45">',
       '<text x="32" y="35" font-size="21" font-weight="bold">Phân bố path trên train theo nguồn và nhãn</text>',
       '<text x="32" y="59" font-size="13">Tỷ lệ theo dòng, giữ duplicate; mỗi thanh cộng lại bằng 100%</text>']
    for i,r in enumerate(rows):
        y=y0+i*53; cumulative=0
        s.append(f'<text x="32" y="{y+25}" font-size="15">{esc(r["source"])} · {"benign" if r["label"]==0 else "phishing"}</text>')
        for share,color in zip(feature_distribution(r,'path'),colors):
            w=chart*share
            if w>0:s.append(f'<rect x="{x0+cumulative:.2f}" y="{y}" width="{w:.2f}" height="{barh}" fill="{color}"/>')
            if w>54:s.append(f'<text x="{x0+cumulative+w/2:.2f}" y="{y+25}" text-anchor="middle" font-size="13" fill="white">{share*100:.1f}%</text>')
            cumulative += w
    for i,(name,color) in enumerate(zip(names,colors)):
        x=265+i*175;s.append(f'<rect x="{x}" y="305" width="14" height="14" fill="{color}"/><text x="{x+21}" y="317" font-size="13">{esc(name)}</text>')
    s.append('</g></svg>');return '\n'.join(s)


def svg_flags(data):
    rows=[x for x in data['lexical'] if x['partition']=='train']
    width,height=920,390; x0=265; chart=570
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
       '<rect width="100%" height="100%" fill="white"/>',
       '<g font-family="DejaVu Sans, Arial, sans-serif" fill="#172f45">',
       '<text x="32" y="35" font-size="21" font-weight="bold">HTTPS và query theo lớp — train</text>',
       '<text x="32" y="59" font-size="13">Cùng mẫu nhưng khác nhóm đặc trưng; không suy ra quan hệ nhân quả</text>']
    for i,r in enumerate(rows):
        y=85+i*60
        s.append(f'<text x="32" y="{y+24}" font-size="15">{esc(r["source"])} · {"benign" if r["label"]==0 else "phishing"}</text>')
        for j,(name,color) in enumerate((('https_rate','#306b9a'),('has_query_rate','#dd8935'))):
            share=r[name];yy=y+j*21;w=chart*share
            if w:s.append(f'<rect x="{x0}" y="{yy}" width="{w:.2f}" height="16" fill="{color}"/>')
            s.append(f'<text x="{min(x0+w+8,850):.2f}" y="{yy+13}" font-size="12">{share*100:.1f}%</text>')
    s.append('<rect x="265" y="340" width="14" height="14" fill="#306b9a"/><text x="286" y="352" font-size="13">HTTPS</text>')
    s.append('<rect x="425" y="340" width="14" height="14" fill="#dd8935"/><text x="446" y="352" font-size="13">Query không rỗng</text>')
    s.append('</g></svg>');return '\n'.join(s)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    files=['EDA-THANH-PHAN-AGGREGATE.json','eda-path-train.svg','eda-https-query-train.svg']
    if any((args.output_dir/x).exists() for x in files):raise FileExistsError('Refusing to overwrite output')
    baseline=json.loads((INPUT/'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text(encoding='utf8'))
    components=json.loads((INPUT/'KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json').read_text(encoding='utf8'))
    if baseline['source_files_sha256']!=components['audit']['input_sha256']:
        raise ValueError('Inconsistent input data hashes')
    data=build_summary(baseline,components)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,text in zip(files,(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',svg_paths(data),svg_flags(data))):
        with (args.output_dir/name).open('x',encoding='utf8') as f:f.write(text)
    print('Created aggregate-only train/validation EDA; no raw CSV or test metrics used.')


if __name__=='__main__':main()
