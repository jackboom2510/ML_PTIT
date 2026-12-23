from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P.parents[3]
d=json.loads((R/'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
lex={(r['source'],r['partition'],r['label']):r for r in d['lexical_summary']}
im=Image.new('RGB',(1600,510),'white');draw=ImageDraw.Draw(im)
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=ImageFont.truetype(f,25);small=ImageFont.truetype(f,21);title=ImageFont.truetype(f,30)
draw.text((30,12),'Phân bố path trên train theo nguồn và nhãn',font=title,fill='black')
colors=['#8ecae6','#ffb703','#0072b2'];labels=['Rỗng','Chỉ /','Khác /']
for i,(s,l) in enumerate([('A',0),('A',1),('B',0),('B',1)]):
 r=lex[s,'train',l];v=[1-r['has_any_path_rate'],r['root_slash_only_rate'],r['has_non_root_path_rate']];y=80+i*85;draw.text((30,y+9),s+' — '+('benign' if l==0 else 'phishing'),font=font,fill='black');x=300
 for j,(v,c) in enumerate(zip(v,colors)):
  w=round(v*1160)
  if w>0:
   draw.rectangle((x,y,x+w,y+49),fill=c,outline='black',width=2)
   if w>95:draw.text((x+9,y+10),f'{100*v:.2f}%'.replace('.',','),font=small,fill='white' if j==2 else 'black')
  x+=w
for i,(label,c) in enumerate(zip(labels,colors)):
 x=320+i*310;draw.rectangle((x,448,x+35,478),fill=c,outline='black');draw.text((x+45,448),label,font=small,fill='black')
im.save(P/'hinh/path.png')
