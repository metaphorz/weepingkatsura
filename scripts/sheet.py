"""Four seasons, 2 x 2. Winter is the reference photograph; add --rendered to use the model's own winter instead.
python scripts/sheet.py [--rendered] [--src renders] [--out renders/four_seasons.png]"""
import sys,os,argparse; from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); a=argparse.ArgumentParser(); a.add_argument('--rendered',action='store_true'); a.add_argument('--src',default=os.path.join(R,'renders')); a.add_argument('--out'); a=a.parse_args()
P=[(n,os.path.join(a.src,'01_reference_view_%s.png'%n)) for n in('winter','spring','summer','autumn')]
if not a.rendered: P[0]=('winter',os.path.join(R,'reference','winter_photo.jpg'))
W=Image.open(P[1][1]).width; H=W*4//3; m=round(W*.045); cap=round(W*.085); f=lambda s:ImageFont.truetype(os.path.join(R,'data','LiberationSerif-Bold.ttf'),round(W*s))
S=Image.new('RGB',(2*W+3*m,2*(H+cap)+m),'#f6f4ee'); d=ImageDraw.Draw(S)
for i,(n,p) in enumerate(P):
    x=m+(i%2)*(W+m); y=m+(i//2)*(H+cap); S.paste(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),(x,y)); by=y+H+cap*.62
    d.text((x,by),n.capitalize(),font=f(.044),fill='#2d2a26',anchor='ls'); d.text((x+W,by),'photograph' if p.endswith('.jpg') else 'model',font=f(.026),fill='#8a8378',anchor='rs')
o=a.out or os.path.join(R,'renders','four_seasons%s.png'%('_all_rendered' if a.rendered else '')); S.save(o); S.save(o[:-4]+'.jpg',quality=93); print(o,S.size)
